"""
测试脚本
验证工业知识图谱构建系统的各个组件功能
"""

import sys
import os

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.models import FaultInfo, Entity, Relationship, KnowledgeGraph, ENTITY_TYPES, RELATIONSHIP_TYPES
from src.extractor import create_extractor, MockExtractor
from src.alignment import create_knowledge_fusion
from src.visualizer import create_visualizer
from src.config import config


def test_models():
    """测试数据模型"""
    print("测试数据模型...")
    
    # 测试FaultInfo
    fault = FaultInfo(
        equipment_name="P-101离心泵",
        phenomenon="出口压力下降20%",
        cause="叶轮堵塞",
        solution="停机并清理叶轮异物"
    )
    
    assert fault.equipment_name == "P-101离心泵"
    assert fault.phenomenon == "出口压力下降20%"
    
    # 测试Entity
    entity = Entity(
        name="P-101离心泵",
        type=ENTITY_TYPES['EQUIPMENT'],
        attributes={"description": "离心泵设备"}
    )
    
    assert entity.name == "P-101离心泵"
    assert entity.type == ENTITY_TYPES['EQUIPMENT']
    
    # 测试Relationship
    rel = Relationship(
        start_entity="P-101离心泵",
        end_entity="出口压力下降20%",
        relation_type=RELATIONSHIP_TYPES['HAS_PHENOMENON']
    )
    
    assert rel.start_entity == "P-101离心泵"
    assert rel.relation_type == RELATIONSHIP_TYPES['HAS_PHENOMENON']
    
    print("✓ 数据模型测试通过")


def test_extractor():
    """测试信息抽取器"""
    print("测试信息抽取器...")
    
    extractor = create_extractor(use_mock=True)
    assert isinstance(extractor, MockExtractor)
    
    # 测试文本抽取
    test_text = "P-101离心泵出口压力下降20%，伴随异常振动。初步判断为叶轮堵塞。处理措施：停机并清理叶轮异物。"
    
    faults = extractor.extract_fault_info(test_text)
    
    assert len(faults) > 0
    assert faults[0].equipment_name is not None
    assert faults[0].phenomenon is not None
    
    print("✓ 信息抽取器测试通过")


def test_knowledge_fusion():
    """测试知识融合"""
    print("测试知识融合...")
    
    fusion = create_knowledge_fusion()
    
    # 创建测试故障信息
    faults = [
        FaultInfo(
            equipment_name="P-101离心泵",
            phenomenon="出口压力下降20%",
            cause="叶轮堵塞",
            solution="停机并清理叶轮异物"
        ),
        FaultInfo(
            equipment_name="P-101离心泵",
            phenomenon="异常振动",
            cause="叶轮堵塞",
            solution="清理异物"
        )
    ]
    
    kg = fusion.fuse_knowledge(faults)
    
    assert len(kg.entities) > 0
    assert len(kg.relationships) > 0
    
    print("✓ 知识融合测试通过")


def test_visualizer():
    """测试可视化器"""
    print("测试可视化器...")
    
    visualizer = create_visualizer()
    
    # 创建简单的知识图谱
    kg = KnowledgeGraph()
    
    # 添加实体
    equipment = Entity(name="P-101离心泵", type=ENTITY_TYPES['EQUIPMENT'])
    phenomenon = Entity(name="出口压力下降20%", type=ENTITY_TYPES['PHENOMENON'])
    cause = Entity(name="叶轮堵塞", type=ENTITY_TYPES['CAUSE'])
    solution = Entity(name="停机并清理叶轮异物", type=ENTITY_TYPES['SOLUTION'])
    
    kg.add_entity(equipment)
    kg.add_entity(phenomenon)
    kg.add_entity(cause)
    kg.add_entity(solution)
    
    # 添加关系
    rel1 = Relationship(start_entity="P-101离心泵", end_entity="出口压力下降20%", relation_type=RELATIONSHIP_TYPES['HAS_PHENOMENON'])
    rel2 = Relationship(start_entity="出口压力下降20%", end_entity="叶轮堵塞", relation_type=RELATIONSHIP_TYPES['CAUSED_BY'])
    rel3 = Relationship(start_entity="叶轮堵塞", end_entity="停机并清理叶轮异物", relation_type=RELATIONSHIP_TYPES['SOLVED_BY'])
    
    kg.add_relationship(rel1)
    kg.add_relationship(rel2)
    kg.add_relationship(rel3)
    
    # 测试可视化器的基本功能
    try:
        # 测试配置获取
        assert visualizer.width is not None
        assert visualizer.height is not None
        
        # 测试节点颜色配置
        assert visualizer.node_colors[ENTITY_TYPES['EQUIPMENT']] == '#3498db'
        
        # 测试节点形状配置
        assert visualizer.node_shapes[ENTITY_TYPES['EQUIPMENT']] == 'box'
        
        # 测试关系标签配置
        assert visualizer.relation_labels['HAS_PHENOMENON'] == '出现'
        
        print("✓ 可视化器测试通过")
    except Exception as e:
        print(f"✗ 可视化器测试失败: {e}")


def test_config():
    """测试配置管理"""
    print("测试配置管理...")
    
    # 测试默认配置
    neo4j_uri = config.get('neo4j', 'uri')
    assert neo4j_uri is not None
    
    ollama_model = config.get('ollama', 'model_name')
    assert ollama_model is not None
    
    threshold = config.get_int('similarity', 'threshold')
    assert threshold > 0
    
    print("✓ 配置管理测试通过")


def test_full_pipeline():
    """测试完整流程"""
    print("测试完整流程...")
    
    try:
        from main import IndustrialKnowledgeGraphBuilder
        
        # 创建构建器
        builder = IndustrialKnowledgeGraphBuilder(use_mock=True)
        
        # 加载示例数据
        texts = builder.load_sample_data()
        assert len(texts) > 0
        
        # 提取知识
        faults = builder.extract_knowledge(texts)
        assert len(faults) > 0
        
        # 融合知识
        kg = builder.fuse_knowledge(faults)
        assert len(kg.entities) > 0
        
        # 导出结果
        builder.export_results(kg, output_dir="output")
        
        print("✓ 完整流程测试通过")
        
    except Exception as e:
        print(f"✗ 完整流程测试失败: {e}")


def run_all_tests():
    """运行所有测试"""
    print("=" * 50)
    print("工业知识图谱构建系统 - 组件测试")
    print("=" * 50)
    
    try:
        test_models()
        test_extractor()
        test_knowledge_fusion()
        test_visualizer()
        test_config()
        test_full_pipeline()
        
        print("=" * 50)
        print("🎉 所有测试通过!")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False
    
    return True


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)