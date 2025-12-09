"""
实体对齐和去重模块
处理从不同来源抽取的知识，进行实体匹配和去重
"""

from typing import List, Dict, Set, Tuple, Any
from fuzzywuzzy import fuzz
import re
from collections import defaultdict

from .models import Entity, Relationship, KnowledgeGraph, ChainRelationship, ENTITY_TYPES, RELATIONSHIP_TYPES


class EntityMatcher:
    """实体匹配器"""
    
    def __init__(self, threshold: int = 80):
        self.threshold = threshold
        
        # 同义词映射 (针对产业链)
        self.synonyms = {
            '刚果金': '刚果（金）',
            '刚果民主共和国': '刚果（金）',
            'CATL': '宁德时代',
            'BYD': '比亚迪',
            '锂离子电池': '锂电池',
        }
    
    def normalize_text(self, text: str) -> str:
        """文本规范化"""
        if not text:
            return ""
        
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 同义词替换
        for old, new in self.synonyms.items():
            if old == text: # 精确匹配替换
                text = new
        
        return text
        
    def calculate_similarity(self, text1: str, text2: str) -> int:
        """计算两个文本的相似度"""
        normalized_text1 = self.normalize_text(text1)
        normalized_text2 = self.normalize_text(text2)
        
        if normalized_text1 == normalized_text2:
            return 100
        
        # 使用模糊匹配
        ratio = fuzz.ratio(normalized_text1, normalized_text2)
        partial_ratio = fuzz.partial_ratio(normalized_text1, normalized_text2)
        
        return max(ratio, partial_ratio)
    
    def match_entities(self, entities: List[Entity]) -> Dict[str, str]:
        """匹配实体，返回映射关系"""
        name_mapping = {}

        # 按类型分组
        entities_by_type = defaultdict(list)
        for entity in entities:
            entities_by_type[entity.type].append(entity)

        # 对每种类型进行匹配
        for entity_type, type_entities in entities_by_type.items():
            # 使用并查集算法处理传递性匹配
            parent = {entity.name: entity.name for entity in type_entities}

            def find(x):
                """查找根节点"""
                if parent[x] != x:
                    parent[x] = find(parent[x])
                return parent[x]

            def union(x, y):
                """合并两个集合"""
                root_x = find(x)
                root_y = find(y)
                if root_x != root_y:
                    # 将较短名称作为标准名称 (或者根据规则)
                    # 在这里我们倾向于保留含有中文括号的名称，因为它们可能更具体，例如"刚果（金）"
                    if "（" in x and "（" not in y:
                        parent[root_y] = root_x
                    elif "（" in y and "（" not in x:
                        parent[root_x] = root_y
                    elif len(x) <= len(y):
                        parent[root_y] = root_x
                    else:
                        parent[root_x] = root_y

            # 构建相似度矩阵
            for i, entity1 in enumerate(type_entities):
                for entity2 in type_entities[i+1:]:
                    score = self.calculate_similarity(entity1.name, entity2.name)

                    if score >= self.threshold:
                        # 合并相似实体
                        union(entity1.name, entity2.name)

            # 将所有实体映射到其集合的代表元素
            for entity in type_entities:
                root = find(entity.name)
                if entity.name != root:
                    name_mapping[entity.name] = root

        return name_mapping


class EntityAlignment:
    """实体对齐器"""
    
    def __init__(self, threshold: int = 80):
        self.matcher = EntityMatcher(threshold)
    
    def align_chain_relationships(self, relationships: List[ChainRelationship]) -> List[ChainRelationship]:
        """对齐产业链关系中的实体"""
        # 提取所有实体
        all_entities = self._extract_entities_from_relationships(relationships)
        
        # 进行实体匹配
        name_mapping = self.matcher.match_entities(all_entities)
        
        # 应用映射，更新关系信息
        aligned_relationships = []
        for rel in relationships:
            aligned_rel = ChainRelationship(
                source_entity=name_mapping.get(rel.source_entity, rel.source_entity),
                source_type=rel.source_type,
                relation=rel.relation,
                target_entity=name_mapping.get(rel.target_entity, rel.target_entity),
                target_type=rel.target_type,
                description=rel.description
            )
            aligned_relationships.append(aligned_rel)
        
        return aligned_relationships
    
    def _extract_entities_from_relationships(self, relationships: List[ChainRelationship]) -> List[Entity]:
        """从关系中提取实体"""
        entities = []
        
        for rel in relationships:
            # 添加源实体
            if rel.source_entity and rel.source_type:
                entities.append(Entity(
                    name=rel.source_entity,
                    type=rel.source_type
                ))
            
            # 添加目标实体
            if rel.target_entity and rel.target_type:
                entities.append(Entity(
                    name=rel.target_entity,
                    type=rel.target_type
                ))
        
        return entities
    
    def remove_duplicates(self, entities: List[Entity]) -> List[Entity]:
        """去除重复实体"""
        seen = set()
        unique_entities = []
        
        for entity in entities:
            # 创建唯一标识
            entity_key = (entity.name, entity.type)
            
            if entity_key not in seen:
                seen.add(entity_key)
                unique_entities.append(entity)
        
        return unique_entities


class KnowledgeFusion:
    """知识融合器"""
    
    def __init__(self):
        self.entity_alignment = EntityAlignment()
    
    def fuse_knowledge(self, relationships: List[ChainRelationship]) -> KnowledgeGraph:
        """融合知识，构建知识图谱"""
        # 对齐实体
        aligned_relationships = self.entity_alignment.align_chain_relationships(relationships)
        
        # 构建知识图谱
        kg = KnowledgeGraph()
        
        # 存储已添加的实体名称，避免重复
        added_entities = set()
        
        for rel in aligned_relationships:
            # 添加源实体
            if rel.source_entity and rel.source_entity not in added_entities:
                source_entity = Entity(
                    name=rel.source_entity,
                    type=rel.source_type,
                    attributes={'description': f'{rel.source_type}: {rel.source_entity}'}
                )
                kg.add_entity(source_entity)
                added_entities.add(rel.source_entity)
            
            # 添加目标实体
            if rel.target_entity and rel.target_entity not in added_entities:
                target_entity = Entity(
                    name=rel.target_entity,
                    type=rel.target_type,
                    attributes={'description': f'{rel.target_type}: {rel.target_entity}'}
                )
                kg.add_entity(target_entity)
                added_entities.add(rel.target_entity)
            
            # 添加关系
            if rel.source_entity and rel.target_entity and rel.relation:
                relationship = Relationship(
                    start_entity=rel.source_entity,
                    end_entity=rel.target_entity,
                    relation_type=rel.relation,
                    properties={'description': rel.description} if rel.description else {}
                )
                kg.add_relationship(relationship)
        
        return kg
    
    def merge_similar_entities(self, entities: List[Entity], threshold: int = 90) -> List[Entity]:
        """合并相似实体"""
        matcher = EntityMatcher(threshold)
        name_mapping = matcher.match_entities(entities)
        
        # 应用映射
        merged_entities = []
        for entity in entities:
            standard_name = name_mapping.get(entity.name, entity.name)
            
            # 检查是否已存在标准名称的实体
            existing = next((e for e in merged_entities if e.name == standard_name and e.type == entity.type), None)
            
            if existing:
                # 合并属性
                existing.attributes.update(entity.attributes)
                existing.aliases.extend(entity.aliases)
            else:
                # 创建新的合并实体
                merged_entity = Entity(
                    name=standard_name,
                    type=entity.type,
                    attributes=entity.attributes.copy(),
                    aliases=entity.aliases + [entity.name] if entity.name != standard_name else entity.aliases
                )
                merged_entities.append(merged_entity)
        
        return merged_entities


def create_knowledge_fusion() -> KnowledgeFusion:
    """创建知识融合器"""
    return KnowledgeFusion()