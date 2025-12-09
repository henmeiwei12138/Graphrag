"""
Neo4j数据库操作模块
负责知识图谱数据的存储、查询和管理
"""

from typing import List, Dict, Any, Optional, Tuple
from neo4j import GraphDatabase
import json

from .models import KnowledgeGraph, Entity, Relationship, ENTITY_TYPES, RELATIONSHIP_TYPES
from .config import config


class Neo4jManager:
    """Neo4j数据库管理器"""
    
    def __init__(self, uri: str = None, user: str = None, password: str = None):
        self.uri = uri or config.get('neo4j', 'uri')
        self.user = user or config.get('neo4j', 'user')
        self.password = password or config.get('neo4j', 'password')
        self.driver = None
    
    def connect(self):
        """连接到Neo4j数据库"""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.user, self.password))
            # 测试连接
            with self.driver.session() as session:
                session.run("RETURN 1")
            print(f"成功连接到Neo4j数据库: {self.uri}")
        except Exception as e:
            print(f"连接Neo4j数据库失败: {e}")
            raise
    
    def close(self):
        """关闭数据库连接"""
        if self.driver:
            self.driver.close()
    
    def create_indexes(self):
        """创建索引以提高查询性能"""
        with self.driver.session() as session:
            # 为实体名称创建唯一索引
            for entity_type in ENTITY_TYPES.values():
                session.run(f"""
                    CREATE CONSTRAINT {entity_type.lower()}_name_unique 
                    IF NOT EXISTS FOR (n:{entity_type}) 
                    REQUIRE n.name IS UNIQUE
                """)
            
            print("索引创建完成")
    
    def clear_database(self):
        """清空数据库"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("数据库已清空")
    
    def create_entity(self, tx, entity: Entity):
        """创建实体节点"""
        # 构建属性字符串
        props = []
        for key, value in entity.attributes.items():
            props.append(f"n.{key} = ${key}")
        
        # 添加name属性
        props.append("n.name = $name")
        
        # 添加别名属性
        if entity.aliases:
            props.append("n.aliases = $aliases")
        
        query = f"""
        MERGE (n:{entity.type} {{name: $name}})
        SET {', '.join(props)}
        RETURN n
        """
        
        params = {
            'name': entity.name,
            **{key: value for key, value in entity.attributes.items()},
            'aliases': entity.aliases
        }
        
        result = tx.run(query, **params)
        return result.single()
    
    def create_relationship(self, tx, relationship: Relationship):
        """创建关系"""
        # 根据关系类型确定起始和结束节点类型
        start_type, end_type = self._get_entity_types_from_relation(relationship.relation_type)
        
        query = f"""
        MATCH (a:{start_type} {{name: $start_name}})
        MATCH (b:{end_type} {{name: $end_name}})
        MERGE (a)-[r:{relationship.relation_type}]->(b)
        SET r += $properties
        RETURN r
        """
        
        params = {
            'start_name': relationship.start_entity,
            'end_name': relationship.end_entity,
            'properties': relationship.properties
        }
        
        result = tx.run(query, **params)
        return result.single()
    
    def _get_entity_types_from_relation(self, relation_type: str) -> Tuple[str, str]:
        """根据关系类型确定起始和结束节点类型"""
        relation_mapping = {
            RELATIONSHIP_TYPES['HAS_PHENOMENON']: (ENTITY_TYPES['EQUIPMENT'], ENTITY_TYPES['PHENOMENON']),
            RELATIONSHIP_TYPES['CAUSED_BY']: (ENTITY_TYPES['PHENOMENON'], ENTITY_TYPES['CAUSE']),
            RELATIONSHIP_TYPES['SOLVED_BY']: (ENTITY_TYPES['CAUSE'], ENTITY_TYPES['SOLUTION']),
            RELATIONSHIP_TYPES['OCCURS_AT']: (ENTITY_TYPES['EQUIPMENT'], ENTITY_TYPES['PHENOMENON']),
            RELATIONSHIP_TYPES['AFFECTS']: (ENTITY_TYPES['EQUIPMENT'], ENTITY_TYPES['EQUIPMENT'])
        }
        
        return relation_mapping.get(relation_type, (ENTITY_TYPES['EQUIPMENT'], ENTITY_TYPES['EQUIPMENT']))
    
    def import_knowledge_graph(self, kg: KnowledgeGraph):
        """导入知识图谱到Neo4j"""
        with self.driver.session() as session:
            # 在事务中导入所有实体和关系
            tx = session.begin_transaction()
            
            try:
                # 创建所有实体
                for entity in kg.entities:
                    self.create_entity(tx, entity)
                
                # 创建所有关系
                for relationship in kg.relationships:
                    self.create_relationship(tx, relationship)
                
                # 提交事务
                tx.commit()
                print(f"成功导入知识图谱: {len(kg.entities)}个实体, {len(kg.relationships)}个关系")
                
            except Exception as e:
                tx.rollback()
                print(f"导入知识图谱失败: {e}")
                raise
    
    def query_entities_by_type(self, entity_type: str) -> List[Dict[str, Any]]:
        """根据类型查询实体"""
        with self.driver.session() as session:
            query = f"""
            MATCH (n:{entity_type})
            RETURN n.name as name, labels(n) as labels, properties(n) as properties
            ORDER BY n.name
            """
            
            result = session.run(query)
            entities = []
            for record in result:
                entities.append({
                    'name': record['name'],
                    'type': record['labels'][0] if record['labels'] else entity_type,
                    'properties': record['properties']
                })
            
            return entities
    
    def query_relationships(self, limit: int = 100) -> List[Dict[str, Any]]:
        """查询关系"""
        with self.driver.session() as session:
            query = f"""
            MATCH (a)-[r]->(b)
            RETURN a.name as start_name, type(r) as relation_type, b.name as end_name, properties(r) as properties
            LIMIT $limit
            """
            
            result = session.run(query, limit=limit)
            relationships = []
            for record in result:
                relationships.append({
                    'start_name': record['start_name'],
                    'relation_type': record['relation_type'],
                    'end_name': record['end_name'],
                    'properties': record['properties']
                })
            
            return relationships
    
    def query_knowledge_subgraph(self, center_entity: str = None, depth: int = 2) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """查询知识子图"""
        with self.driver.session() as session:
            if center_entity:
                # 查询以特定实体为中心的子图
                query = f"""
                MATCH path = (n)-[*1..{depth}]-(m)
                WHERE n.name = $center_entity OR m.name = $center_entity
                RETURN DISTINCT nodes(path) as nodes, relationships(path) as relationships
                """
                result = session.run(query, center_entity=center_entity)
            else:
                # 查询整个图谱的主要部分
                query = f"""
                MATCH (e:Equipment)-[r1:HAS_PHENOMENON]->(p:Phenomenon)
                MATCH (p)-[r2:CAUSED_BY]->(c:Cause)
                MATCH (c)-[r3:SOLVED_BY]->(s:Solution)
                RETURN e, p, c, s, r1, r2, r3
                LIMIT 50
                """
                result = session.run(query)
            
            nodes = []
            relationships = []
            
            if center_entity:
                # 处理路径查询结果
                for record in result:
                    path_nodes = record['nodes']
                    path_relationships = record['relationships']
                    
                    for node in path_nodes:
                        node_data = {
                            'name': node['name'],
                            'type': list(node.labels)[0] if node.labels else 'Unknown',
                            'properties': dict(node)
                        }
                        if node_data not in nodes:
                            nodes.append(node_data)
                    
                    for rel in path_relationships:
                        start_node = rel.start_node
                        end_node = rel.end_node
                        rel_data = {
                            'start_name': start_node['name'],
                            'relation_type': rel.type,
                            'end_name': end_node['name'],
                            'properties': dict(rel)
                        }
                        if rel_data not in relationships:
                            relationships.append(rel_data)
            else:
                # 处理设备-现象-原因-措施路径
                for record in result:
                    # 添加节点
                    equipment = record['e']
                    phenomenon = record['p']
                    cause = record['c']
                    solution = record['s']
                    
                    equipment_data = {
                        'name': equipment['name'],
                        'type': 'Equipment',
                        'properties': dict(equipment)
                    }
                    if equipment_data not in nodes:
                        nodes.append(equipment_data)
                    
                    phenomenon_data = {
                        'name': phenomenon['name'],
                        'type': 'Phenomenon',
                        'properties': dict(phenomenon)
                    }
                    if phenomenon_data not in nodes:
                        nodes.append(phenomenon_data)
                    
                    cause_data = {
                        'name': cause['name'],
                        'type': 'Cause',
                        'properties': dict(cause)
                    }
                    if cause_data not in nodes:
                        nodes.append(cause_data)
                    
                    solution_data = {
                        'name': solution['name'],
                        'type': 'Solution',
                        'properties': dict(solution)
                    }
                    if solution_data not in nodes:
                        nodes.append(solution_data)
                    
                    # 添加关系
                    relationships.append({
                        'start_name': equipment['name'],
                        'relation_type': 'HAS_PHENOMENON',
                        'end_name': phenomenon['name'],
                        'properties': dict(record['r1'])
                    })
                    
                    relationships.append({
                        'start_name': phenomenon['name'],
                        'relation_type': 'CAUSED_BY',
                        'end_name': cause['name'],
                        'properties': dict(record['r2'])
                    })
                    
                    relationships.append({
                        'start_name': cause['name'],
                        'relation_type': 'SOLVED_BY',
                        'end_name': solution['name'],
                        'properties': dict(record['r3'])
                    })
            
            return nodes, relationships
    
    def get_statistics(self) -> Dict[str, int]:
        """获取数据库统计信息"""
        with self.driver.session() as session:
            stats = {}
            
            # 统计各类型实体数量
            for entity_type in ENTITY_TYPES.values():
                query = f"MATCH (n:{entity_type}) RETURN count(n) as count"
                result = session.run(query)
                count = result.single()['count']
                stats[f'{entity_type}_count'] = count
            
            # 统计关系数量
            query = "MATCH ()-[r]->() RETURN count(r) as count"
            result = session.run(query)
            stats['relationship_count'] = result.single()['count']
            
            # 统计总节点数
            query = "MATCH (n) RETURN count(n) as count"
            result = session.run(query)
            stats['total_nodes'] = result.single()['count']
            
            return stats
    
    def export_to_dict(self) -> Dict[str, Any]:
        """导出数据库内容为字典"""
        with self.driver.session() as session:
            # 导出所有节点
            query = "MATCH (n) RETURN n, labels(n) as labels"
            result = session.run(query)
            
            entities = []
            for record in result:
                node = record['n']
                labels = record['labels']
                entity_data = {
                    'name': node['name'],
                    'type': labels[0] if labels else 'Unknown',
                    'properties': dict(node)
                }
                entities.append(entity_data)
            
            # 导出所有关系
            query = "MATCH (a)-[r]->(b) RETURN a.name as start_name, type(r) as relation_type, b.name as end_name, properties(r) as properties"
            result = session.run(query)
            
            relationships = []
            for record in result:
                relationship_data = {
                    'start_name': record['start_name'],
                    'relation_type': record['relation_type'],
                    'end_name': record['end_name'],
                    'properties': record['properties']
                }
                relationships.append(relationship_data)
            
            return {
                'entities': entities,
                'relationships': relationships
            }


def create_neo4j_manager() -> Neo4jManager:
    """创建Neo4j管理器"""
    return Neo4jManager()