"""
LangExtract信息抽取模块
基于Google LangExtract和Ollama本地模型的信息抽取
"""

import textwrap
from typing import List, Dict, Any, Optional
import requests
import json
import time
from dataclasses import asdict

from .models import ChainRelationship, ChainReport, Entity, ENTITY_TYPES, RELATIONSHIP_TYPES
from .config import config


class OllamaLanguageModel:
    """Ollama本地语言模型适配器"""

    def __init__(self, base_url: str = None, model_name: str = None):
        self.base_url = base_url or config.get('ollama', 'base_url')
        self.model_name = model_name or config.get('ollama', 'model_name')
        # 从配置读取超时时间（默认120秒）
        try:
            self.timeout = int(config.get('ollama', 'timeout', fallback=120))
        except (ValueError, TypeError):
            self.timeout = 120

    def generate(self, prompt: str, max_tokens: int = 1000, retries: int = 3) -> str:
        """生成文本"""
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "top_p": 0.9,
                "max_tokens": max_tokens
            }
        }

        # 分离连接超时和读取超时
        connect_timeout = min(30, self.timeout // 4)  # 连接超时不超过30秒
        read_timeout = self.timeout  # 读取超时使用完整超时时间

        for attempt in range(retries):
            try:
                response = requests.post(
                    url,
                    json=payload,
                    timeout=(connect_timeout, read_timeout)
                )
                response.raise_for_status()

                result = response.json()
                return result.get('response', '')

            except requests.exceptions.Timeout as e:
                if attempt < retries - 1:
                    wait_time = 2 ** attempt  # 指数退避：2, 4, 8秒
                    print(f"Ollama调用超时 (尝试 {attempt + 1}/{retries})，{wait_time}秒后重试...")
                    time.sleep(wait_time)
                else:
                    print(f"Ollama调用超时 (已重试{retries}次): {e}")
                    return ""
            except requests.exceptions.ConnectionError as e:
                print(f"Ollama连接错误: {e}")
                print("请确保Ollama服务正在运行 (执行 'ollama serve')")
                return ""
            except Exception as e:
                print(f"Ollama调用失败: {e}")
                return ""


class LangExtractExtractor:
    """基于LangExtract的信息抽取器"""
    
    def __init__(self):
        self.ollama_model = OllamaLanguageModel()
        self.prompt_template = self._create_prompt_template()
        self.example = self._create_example()
    
    def _create_prompt_template(self) -> str:
        """创建提示词模板"""
        return textwrap.dedent("""
            从给定的文本中抽取产业链关系信息。
            请精确使用原文中的文本进行抽取。
            识别实体及其类型（如矿产资源、基础化学品、正极材料、电池类型、应用场景、国家、企业等）。
            识别实体之间的关系（如提炼出、用于生产、用于制造、供应、生产、含有、不含有等）。
            
            输出格式必须是JSON数组，每个元素包含以下字段：
            - source_entity: 源实体名称
            - source_type: 源实体类型
            - relation: 关系描述
            - target_entity: 目标实体名称
            - target_type: 目标实体类型
            - description: 完整的关系描述文本
        """).strip()
    
    def _create_example(self) -> Dict[str, Any]:
        """创建示例"""
        return {
            "input_text": "锂矿（矿产资源）提炼出碳酸锂（基础化学品）。宁德时代（企业）生产动力电池（电池类型）。",
            "expected_output": [
                {
                    "source_entity": "锂矿",
                    "source_type": "矿产资源",
                    "relation": "提炼出",
                    "target_entity": "碳酸锂",
                    "target_type": "基础化学品",
                    "description": "锂矿（矿产资源）提炼出碳酸锂（基础化学品）"
                },
                {
                    "source_entity": "宁德时代",
                    "source_type": "企业",
                    "relation": "生产",
                    "target_entity": "动力电池",
                    "target_type": "电池类型",
                    "description": "宁德时代（企业）生产动力电池（电池类型）"
                }
            ]
        }
    
    def extract_chain_info(self, text: str) -> List[ChainRelationship]:
        """从文本中提取产业链信息"""
        # 构建完整提示词
        full_prompt = f"""
        {self.prompt_template}

        示例：
        输入：{self.example['input_text']}
        输出：{json.dumps(self.example['expected_output'], ensure_ascii=False, indent=2)}

        现在请处理以下文本：
        输入：{text}
        输出：
        """

        # 调用Ollama模型
        response = self.ollama_model.generate(full_prompt)

        # 解析JSON响应
        relationships = []
        try:
            data = self._extract_json_from_response(response)

            if data:
                # 转换为ChainRelationship对象
                for item in data:
                    if isinstance(item, dict):
                        rel = ChainRelationship(
                            source_entity=item.get('source_entity'),
                            source_type=item.get('source_type'),
                            relation=item.get('relation'),
                            target_entity=item.get('target_entity'),
                            target_type=item.get('target_type'),
                            description=item.get('description', text)
                        )
                        relationships.append(rel)

        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            print(f"原始响应前200字符: {response[:200]}")
        except Exception as e:
            print(f"处理响应时出错: {e}")

        return relationships

    # _extract_json_from_response 方法保持不变

    def extract_from_documents(self, documents: List[str]) -> List[ChainReport]:
        """从多个文档中提取产业链信息"""
        reports = []
        
        for i, doc_text in enumerate(documents):
            rels = self.extract_chain_info(doc_text)
            
            report = ChainReport(
                relationships=rels,
                report_id=f"report_{i+1}",
                source_file=f"document_{i+1}.txt"
            )
            reports.append(report)
        
        return reports
    
    def extract_and_save(self, text: str, output_file: str = None) -> List[ChainRelationship]:
        """提取产业链信息并保存到文件"""
        relationships = self.extract_chain_info(text)
        
        if output_file:
            # 保存为JSON格式
            data = [rel.to_dict() for rel in relationships]
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        return relationships


class MockExtractor:
    """模拟抽取器（用于演示和测试）"""
    
    def extract_chain_info(self, text: str) -> List[ChainRelationship]:
        """模拟从文本中提取产业链信息"""
        relationships = []
        import re
        
        # 定义简单的模式匹配规则 (针对用户提供的结构化文本)
        patterns = [
            (r'(.*)（(.*)）提炼出(.*)（(.*)）', '提炼出'),
            (r'(.*)（(.*)）加工为(.*)（(.*)）', '加工为'),
            (r'(.*)（(.*)）用于生产(.*)（(.*)）', '用于生产'),
            (r'(.*)（(.*)）用于制造(.*)（(.*)）', '用于制造'),
            (r'(.*)（(.*)）与(.*)（(.*)）配套用于(.*)（(.*)）', '配套用于'),  # 特殊处理
            (r'(.*)（(.*)）应用于(.*)（(.*)）', '应用于'),
            (r'(.*)（(.*)）供应(.*)（(.*)）', '供应'),
            (r'(.*)（(.*)）生产(.*)（(.*)）', '生产'),
            (r'(.*)（(.*)）对(.*)（(.*)）的(.*)', '对外依存度'), # 特殊
            (r'(.*)（(.*)）(.*)含有(.*)（(.*)）', '含有'),
            (r'(.*)（(.*)）(.*)不含有(.*)（(.*)）', '不含有'),
            (r'(.*)（(.*)）可回收(.*)（(.*)）', '可回收'),
            (r'(.*)（(.*)）占据(.*)', '占据'),
            (r'(.*)（(.*)）是(.*)（(.*)）的(.*)', '是...的'),
            (r'(.*)（(.*)）用于提升(.*)（(.*)）', '用于提升'),
        ]
        
        lines = text.strip().split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            matched = False
            
            # 特殊处理：配套用于 (涉及到三个实体，这里为了简化，提取主要关系)
            if "配套用于" in line:
                # 电解液（电解液）与隔膜（隔膜）配套用于动力电池（电池类型）
                # 简化为：电解液 -> 动力电池，隔膜 -> 动力电池
                try:
                    parts = re.split(r'[与|配套用于]', line)
                    if len(parts) >= 3:
                        target_part = parts[-1]
                        target_match = re.match(r'(.*)（(.*)）', target_part)
                        if target_match:
                            target_name = target_match.group(1)
                            target_type = target_match.group(2)
                            
                            # 处理前两个实体
                            for part in [parts[0], parts[1]]:
                                source_match = re.match(r'(.*)（(.*)）', part.strip())
                                if source_match:
                                    relationships.append(ChainRelationship(
                                        source_entity=source_match.group(1),
                                        source_type=source_match.group(2),
                                        relation='配套用于',
                                        target_entity=target_name,
                                        target_type=target_type,
                                        description=line
                                    ))
                            matched = True
                except:
                    pass
            
            if matched:
                continue

            # 一般模式匹配
            for pattern, relation_type in patterns:
                match = re.search(pattern, line)
                if match:
                    groups = match.groups()
                    if len(groups) >= 4:
                        source_entity = groups[0]
                        source_type = groups[1]
                        target_entity = groups[2]
                        target_type = groups[3]
                        
                        # 清理可能残留的括号
                        if '（' in target_entity and '）' not in target_entity:
                             # 提取真正的实体名称，处理像 "钴矿（矿产资源）" 在正则中被误切的情况
                             # 这里为了简单，我们假设格式都是 Entity（Type）
                             pass

                        relationships.append(ChainRelationship(
                            source_entity=source_entity.strip(),
                            source_type=source_type.strip(),
                            relation=relation_type,
                            target_entity=target_entity.strip(),
                            target_type=target_type.strip(),
                            description=line
                        ))
                        matched = True
                        break
            
            if not matched:
                # 尝试更宽泛的解析或忽略
                pass
            
        return relationships
    
    def extract_from_documents(self, documents: List[str]) -> List[ChainReport]:
        """模拟从多个文档中提取产业链信息"""
        reports = []
        
        for i, doc_text in enumerate(documents):
            rels = self.extract_chain_info(doc_text)
            
            report = ChainReport(
                relationships=rels,
                report_id=f"report_{i+1}",
                source_file=f"document_{i+1}.txt"
            )
            reports.append(report)
        
        return reports


def create_extractor(use_mock: bool = False) -> LangExtractExtractor:
    """创建抽取器"""
    if use_mock:
        return MockExtractor()
    else:
        return LangExtractExtractor()