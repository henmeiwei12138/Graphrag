"""
锂电池产业链知识图谱数据模型
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import json


@dataclass
class ChainRelationship:
    """描述产业链中的关系"""
    source_entity: str = field(metadata={"description": "源实体名称"})
    source_type: str = field(metadata={"description": "源实体类型"})
    relation: str = field(metadata={"description": "关系描述"})
    target_entity: str = field(metadata={"description": "目标实体名称"})
    target_type: str = field(metadata={"description": "目标实体类型"})
    description: Optional[str] = field(default=None, metadata={"description": "完整的关系描述文本"})
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'source_entity': self.source_entity,
            'source_type': self.source_type,
            'relation': self.relation,
            'target_entity': self.target_entity,
            'target_type': self.target_type,
            'description': self.description
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChainRelationship':
        """从字典创建实例"""
        return cls(**data)


@dataclass
class ChainReport:
    """从一份报告中抽取的产业链信息列表"""
    relationships: List[ChainRelationship] = field(default_factory=list)
    report_id: Optional[str] = field(default=None)
    source_file: Optional[str] = field(default=None)
    
    def add_relationship(self, rel: ChainRelationship):
        """添加关系信息"""
        self.relationships.append(rel)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'report_id': self.report_id,
            'source_file': self.source_file,
            'relationships': [rel.to_dict() for rel in self.relationships]
        }


class Entity(BaseModel):
    """实体模型"""
    name: str
    type: str
    attributes: Dict[str, Any] = {}
    aliases: List[str] = []
    
    def __hash__(self):
        return hash((self.name, self.type))
    
    def __eq__(self, other):
        if not isinstance(other, Entity):
            return False
        return self.name == other.name and self.type == other.type


class Relationship(BaseModel):
    """关系模型"""
    start_entity: str
    end_entity: str
    relation_type: str
    properties: Dict[str, Any] = {}
    
    def __hash__(self):
        return hash((self.start_entity, self.relation_type, self.end_entity))
    
    def __eq__(self, other):
        if not isinstance(other, Relationship):
            return False
        return (self.start_entity == other.start_entity and 
                self.relation_type == other.relation_type and 
                self.end_entity == other.end_entity)


class KnowledgeGraph:
    """知识图谱模型"""

    def __init__(self):
        self.entities: List[Entity] = []
        self.relationships: List[Relationship] = []

    def add_entity(self, entity: Entity):
        """添加实体"""
        if entity not in self.entities:
            self.entities.append(entity)

    def add_relationship(self, relationship: Relationship):
        """添加关系"""
        if relationship not in self.relationships:
            self.relationships.append(relationship)
    
    def get_entities_by_type(self, entity_type: str) -> List[Entity]:
        """根据类型获取实体"""
        return [e for e in self.entities if e.type == entity_type]
    
    def get_relationships_by_type(self, relation_type: str) -> List[Relationship]:
        """根据类型获取关系"""
        return [r for r in self.relationships if r.relation_type == relation_type]
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'entities': [entity.dict() for entity in self.entities],
            'relationships': [rel.dict() for rel in self.relationships]
        }


# 实体类型常量
ENTITY_TYPES = {
    'MINERAL_RESOURCE': '矿产资源',
    'BASIC_CHEMICAL': '基础化学品',
    'CATHODE_MATERIAL': '正极材料',
    'ANODE_MATERIAL': '负极材料',
    'ELECTROLYTE': '电解液',
    'SEPARATOR': '隔膜',
    'BATTERY_TYPE': '电池类型',
    'APPLICATION': '应用场景',
    'COUNTRY': '国家',
    'COMPANY': '企业',
    'RECYCLED_RESOURCE': '回收资源'
}

# 关系类型常量 (从数据中推断出的动词)
RELATIONSHIP_TYPES = {
    'EXTRACTS': '提炼出',
    'PROCESSED_TO': '加工为',
    'USED_FOR_PRODUCTION': '用于生产',
    'USED_FOR_MANUFACTURING': '用于制造',
    'MATCHED_WITH': '配套用于',
    'APPLIED_TO': '应用于',
    'SUPPLIES': '供应',
    'PRODUCES': '生产',
    'DEPENDENCE': '对外依存度',
    'CONTAINS': '含有',
    'NOT_CONTAINS': '不含有',
    'RECOVERS': '可回收',
    'OCCUPIES': '占据',
    'IS_MAIN': '是...的主流',
    'IMPROVES': '用于提升',
    'IS_CORE': '是...的核心原料'
}