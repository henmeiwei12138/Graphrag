"""
工业故障知识图谱构建主程序
整合LangExtract、实体对齐、Neo4j存储和Pyvis可视化的完整流程
"""

import os
import sys
import json
import argparse
from typing import List, Dict, Any

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.models import ChainRelationship, KnowledgeGraph
from src.extractor import create_extractor
from src.alignment import create_knowledge_fusion
from src.visualizer import create_visualizer
from src.config import config

# 尝试导入neo4j模块，如果失败则设置为None
try:
    from src.neo4j_manager import create_neo4j_manager
    NEO4J_AVAILABLE = True
except ImportError:
    create_neo4j_manager = None
    NEO4J_AVAILABLE = False


class IndustrialKnowledgeGraphBuilder:
    """工业知识图谱构建器"""
    
    def __init__(self, use_mock: bool = False, clear_db: bool = False):
        self.use_mock = use_mock
        self.clear_db = clear_db
        
        # 初始化各个组件
        self.extractor = create_extractor(use_mock)
        self.fusion = create_knowledge_fusion()
        self.neo4j_manager = create_neo4j_manager() if NEO4J_AVAILABLE else None
        self.visualizer = create_visualizer()
    
    def load_sample_data(self) -> List[str]:
        """加载示例数据"""
        # 如果 lithium_chain.txt 存在，优先读取它
        data_path = os.path.join(os.path.dirname(__file__), 'data', 'lithium_chain.txt')
        if os.path.exists(data_path):
            with open(data_path, 'r', encoding='utf-8') as f:
                return [f.read()]
        
        # 否则使用内置简单示例
        return ["""
            锂矿（矿产资源）提炼出碳酸锂（基础化学品）
            宁德时代（企业）生产动力电池（电池类型）
        """]
    
    def load_text_files(self, data_dir: str) -> List[str]:
        """从目录加载文本文件"""
        texts = []
        
        if not os.path.exists(data_dir):
            print(f"数据目录不存在: {data_dir}")
            return texts
        
        for filename in os.listdir(data_dir):
            if filename.endswith('.txt'):
                filepath = os.path.join(data_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            texts.append(content)
                            print(f"已加载文件: {filename}")
                except Exception as e:
                    print(f"加载文件失败 {filename}: {e}")
        
        return texts
    
    def extract_knowledge(self, texts: List[str]) -> List[ChainRelationship]:
        """从文本中提取知识"""
        print(f"开始从 {len(texts)} 个文档中提取知识...")
        
        all_relationships = []
        for i, text in enumerate(texts):
            print(f"处理文档 {i+1}/{len(texts)}...")
            try:
                rels = self.extractor.extract_chain_info(text)
                all_relationships.extend(rels)
                print(f"提取到 {len(rels)} 条关系")
            except Exception as e:
                print(f"提取文档 {i+1} 失败: {e}")
        
        print(f"总共提取到 {len(all_relationships)} 条关系")
        return all_relationships
    
    def fuse_knowledge(self, relationships: List[ChainRelationship]) -> KnowledgeGraph:
        """融合知识"""
        print("开始知识融合和实体对齐...")
        
        try:
            kg = self.fusion.fuse_knowledge(relationships)
            print(f"知识融合完成: {len(kg.entities)} 个实体, {len(kg.relationships)} 个关系")
            return kg
        except Exception as e:
            print(f"知识融合失败: {e}")
            raise
    
    def store_to_neo4j(self, kg: KnowledgeGraph):
        """存储到Neo4j"""
        if not NEO4J_AVAILABLE or self.neo4j_manager is None:
            print("Neo4j模块不可用，跳过数据库存储步骤")
            return
            
        print("连接到Neo4j数据库...")
        
        try:
            self.neo4j_manager.connect()
            
            if self.clear_db:
                print("清空数据库...")
                self.neo4j_manager.clear_database()
            
            print("创建索引...")
            self.neo4j_manager.create_indexes()
            
            print("导入知识图谱...")
            self.neo4j_manager.import_knowledge_graph(kg)
            
            print("获取数据库统计信息...")
            stats = self.neo4j_manager.get_statistics()
            print("数据库统计:", stats)
            
        except Exception as e:
            print(f"Neo4j操作失败: {e}")
            print("注意: 请确保Neo4j服务正在运行，并且配置正确")
            raise
        finally:
            self.neo4j_manager.close()
    
    def visualize_knowledge(self, kg: KnowledgeGraph = None):
        """可视化知识图谱"""
        print("开始可视化...")
        
        try:
            if kg:
                # 直接可视化知识图谱
                output_file = self.visualizer.visualize_knowledge_graph(kg)
                print(f"知识图谱可视化完成: {output_file}")
                
                # 生成统计信息
                stats_file = self.visualizer.generate_statistics_html(kg)
                print(f"统计信息已生成: {stats_file}")
                
            elif NEO4J_AVAILABLE and self.neo4j_manager:
                # 从Neo4j查询数据并可视化
                self.neo4j_manager.connect()
                try:
                    nodes, relationships = self.neo4j_manager.query_knowledge_subgraph()
                    output_file = self.visualizer.visualize_from_neo4j_data(nodes, relationships)
                    print(f"从数据库查询并可视化完成: {output_file}")
                finally:
                    self.neo4j_manager.close()
            else:
                print("没有可用的知识图谱数据用于可视化")
                
        except Exception as e:
            print(f"可视化失败: {e}")
            raise
    
    def run_full_pipeline(self, texts: List[str] = None, data_dir: str = None):
        """运行完整流程"""
        print("=" * 60)
        print("工业故障知识图谱构建系统")
        print("=" * 60)
        
        # 1. 加载数据
        if texts is None:
            if data_dir:
                texts = self.load_text_files(data_dir)
            else:
                texts = self.load_sample_data()
                print("使用内置示例数据")
        
        if not texts:
            print("错误: 没有可处理的文本数据")
            return
        
        # 2. 信息抽取
        relationships = self.extract_knowledge(texts)
        
        if not relationships:
            print("警告: 没有提取到任何关系信息")
            return
        
        # 3. 知识融合
        kg = self.fuse_knowledge(relationships)
        
        # 4. 存储到数据库
        try:
            self.store_to_neo4j(kg)
        except Exception as e:
            print(f"数据库操作失败，跳过存储步骤: {e}")
        
        # 5. 可视化
        try:
            self.visualize_knowledge(kg)
        except Exception as e:
            print(f"可视化失败: {e}")
        
        print("=" * 60)
        print("知识图谱构建完成!")
        print("=" * 60)
        
        return kg
    
    def export_results(self, kg: KnowledgeGraph, output_dir: str = None):
        """导出结果"""
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(__file__), 'output')
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 导出为JSON
        json_file = os.path.join(output_dir, 'knowledge_graph.json')
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(kg.to_dict(), f, ensure_ascii=False, indent=2)
        
        print(f"知识图谱已导出到: {json_file}")
        
        # 导出统计信息
        stats_file = os.path.join(output_dir, 'statistics.json')
        stats = {
            'total_entities': len(kg.entities),
            'total_relationships': len(kg.relationships),
            'entity_types': {},
            'relationship_types': {}
        }
        
        for entity in kg.entities:
            entity_type = entity.type
            stats['entity_types'][entity_type] = stats['entity_types'].get(entity_type, 0) + 1
        
        for relationship in kg.relationships:
            rel_type = relationship.relation_type
            stats['relationship_types'][rel_type] = stats['relationship_types'].get(rel_type, 0) + 1
        
        with open(stats_file, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        
        print(f"统计信息已导出到: {stats_file}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='锂电池产业链知识图谱构建系统')
    parser.add_argument('--data-dir', type=str, help='文本数据目录')
    parser.add_argument('--output-dir', type=str, help='输出目录')
    parser.add_argument('--use-mock', action='store_true', help='使用模拟抽取器')
    parser.add_argument('--clear-db', action='store_true', help='清空数据库')
    parser.add_argument('--export-only', action='store_true', help='仅导出结果，不运行完整流程')
    
    args = parser.parse_args()
    
    # 创建构建器
    builder = IndustrialKnowledgeGraphBuilder(
        use_mock=args.use_mock,
        clear_db=args.clear_db
    )
    
    if args.export_only:
        # 仅导出示例结果
        print("生成产业链知识图谱...")
        texts = builder.load_sample_data()
        relationships = builder.extract_knowledge(texts)
        kg = builder.fuse_knowledge(relationships)
        builder.export_results(kg, args.output_dir)
        builder.visualize_knowledge(kg)
    else:
        # 运行完整流程
        builder.run_full_pipeline(data_dir=args.data_dir)


if __name__ == "__main__":
    main()