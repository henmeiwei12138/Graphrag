# 工业故障知识图谱构建系统

基于LangExtract和Neo4j的工业智能知识图谱构建项目，能够从工业设备故障文本中自动提取知识，构建交互式知识图谱。

## 项目概述

本系统是工业故障知识图谱系统的核心组件，实现了从非结构化工业故障文本到结构化知识图谱的完整自动化流程：

- **🔍 智能信息抽取**: 使用LangExtract和本地LLM模型从文本中提取结构化故障信息
- **🧠 知识融合**: 实体对齐、去重和关系构建
- **💾 知识存储**: 将知识存储到Neo4j图数据库
- **📊 可视化生成**: 使用Pyvis生成交互式知识图谱HTML文件

## 技术架构

```
工业故障文本 → AI信息抽取 → 实体对齐 → 图数据库 → 可视化展示
      ↓            ↓         ↓        ↓         ↓
   故障报告    结构化知识   知识图谱   Neo4j    Pyvis HTML
```

### 核心技术栈

- **Python 3.8+** - 主要开发语言
- **LangExtract** - Google开源的信息抽取框架
- **Ollama** - 本地大语言模型服务
- **Neo4j** - 图数据库，用于存储知识图谱
- **Pyvis** - Python可视化库，生成交互式HTML
- **FuzzyWuzzy** - 字符串相似度计算，用于实体对齐
- **Pydantic** - 数据验证和设置管理

## 项目结构

```
industrial_knowledge_graph/
├── README.md                       # 项目文档
├── main.py                         # 主程序入口
├── requirements.txt                # Python依赖列表
├── test.py                         # 测试脚本
├── run.py                          # 运行脚本
├── config/
│   └── config.ini                  # 配置文件
├── src/                            # 源代码目录
│   ├── models.py                   # 数据模型定义
│   ├── config.py                   # 配置管理
│   ├── extractor.py                # LangExtract信息抽取
│   ├── alignment.py                # 实体对齐和去重
│   ├── neo4j_manager.py            # Neo4j数据库操作
│   └── visualizer.py               # Pyvis可视化
├── data/                           # 示例数据目录
│   ├── fault_report_1.txt          # 故障报告示例1
│   ├── fault_report_2.txt          # 故障报告示例2
│   ├── fault_report_3.txt          # 故障报告示例3
│   ├── fault_report_4.txt          # 故障报告示例4
│   └── fault_report_5.txt          # 故障报告示例5
├── lib/                            # 第三方库目录
│   ├── bindings/                   # 库绑定文件
│   ├── tom-select/                 # UI组件库
│   └── vis-9.1.2/                 # Vis.js网络图库
└── output/                         # 输出目录
    ├── knowledge_graph.html        # Pyvis生成的交互式图谱
    ├── knowledge_graph.json        # 知识图谱JSON数据
    ├── statistics.html             # 统计信息页面
    └── statistics.json             # 统计信息JSON
```

## 快速开始

### 1. 环境准备


#### 安装Python依赖

```bash
# 确保Python版本 >= 3.8
python --version
```

#### 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

#### 安装依赖包
pip install -r requirements.txt
```

#### 安装和配置Neo4j（可选）

如果需要使用图数据库功能：

```bash
# 使用Docker安装Neo4j
docker run \
    --name neo4j \
    -p7474:7474 -p7687:7687 \
    -d \
    -v $PWD/neo4j/data:/data \
    -v $PWD/neo4j/logs:/logs \
    -v $PWD/neo4j/import:/var/lib/neo4j/import \
    -v $PWD/neo4j/plugins:/plugins \
    --env NEO4J_AUTH=neo4j/password \
    neo4j:latest

# 访问 http://localhost:7474 登录Neo4j Browser
# 用户名: neo4j, 密码: password
```

#### 安装和配置Ollama（可选）

如果需要真实AI抽取功能：

```bash
# 安装Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 启动服务
ollama serve

# 下载模型（推荐用于更好的抽取效果）
ollama pull qwen3:8b
# 或使用更小的模型
ollama pull llama2:7b
```

### 2. 运行示例

#### 方式1：使用模拟抽取器（推荐初次体验）

```bash
# 使用内置的模拟数据，无需外部依赖
python main.py --use-mock
```

#### 方式2：处理真实数据目录

```bash
# 处理data目录下的所有故障报告
python main.py --data-dir data/ --clear-db

# 仅导出结果，不存储到数据库
python main.py --data-dir data/ --export-only --output-dir output/
```

#### 方式3：使用演示脚本

```bash
# 运行测试
python test.py
```

#### 方式4：使用运行脚本

```bash
# 交互式运行
python run.py

# 命令行参数运行
python run.py --use-mock --output-dir output/
```

### 3. 查看结果

运行完成后，在浏览器中打开以下文件：

- **`output/knowledge_graph.html`** - 交互式知识图谱（基于Pyvis）
- **`output/knowledge_graph.json`** - 知识图谱JSON数据
- **`output/statistics.html`** - 统计信息页面
- **`output/statistics.json`** - 统计信息JSON

## 使用说明

### 数据格式

系统支持处理包含以下信息的工业故障文本：

```
设备信息 + 故障现象 + 原因分析 + 处理措施
```

**示例故障报告：**

```text
P-101离心泵出口压力下降20%，伴随异常振动。
初步判断为叶轮堵塞。
处理措施：停机并清理叶轮异物。
```

```text
V-201反应釜的机械密封出现泄漏，泄漏量约为每小时2升。
检查发现密封件老化，需要更换密封圈。
处理措施：停机更换机械密封圈，并检查轴封润滑情况。
```

### 配置说明

编辑 `config/config.ini` 文件来自定义配置：

```ini
[neo4j]
uri = bolt://localhost:7687
user = neo4j
password = password

[ollama]
base_url = http://localhost:11434
model_name = Qwen3:8B

[langextract]
max_workers = 4
extraction_passes = 2

[similarity]
threshold = 80
algorithm = fuzz_ratio

[visualization]
width = 100%
height = 800px
directed = true
```

### API使用

#### 基本使用

```python
from main import IndustrialKnowledgeGraphBuilder

# 创建构建器（使用模拟抽取器）
builder = IndustrialKnowledgeGraphBuilder(use_mock=True)

# 准备文本数据
texts = [
    "P-101离心泵出口压力下降20%，伴随异常振动。初步判断为叶轮堵塞。处理措施：停机并清理叶轮异物。",
    "V-201反应釜的机械密封出现泄漏，泄漏量约为每小时2升。检查发现密封件老化。",
    "C-301压缩机运行噪音增大，轴承温度升高。检查发现润滑油不足。处理措施：补充润滑油并更换滤芯。"
]

# 运行完整流程
knowledge_graph = builder.run_full_pipeline(texts)

print(f"提取了 {len(knowledge_graph.entities)} 个实体")
print(f"发现了 {len(knowledge_graph.relationships)} 条关系")

# 查看实体类型分布
from collections import Counter
entity_types = [entity.type for entity in knowledge_graph.entities]
print("实体类型分布:", Counter(entity_types))
```

#### 单独使用各个组件

```python
from src.extractor import create_extractor
from src.alignment import create_knowledge_fusion
from src.neo4j_manager import create_neo4j_manager
from src.visualizer import create_visualizer

# 1. 信息抽取
extractor = create_extractor(use_mock=True)
fault_text = "P-101离心泵出口压力下降20%，伴随异常振动。初步判断为叶轮堵塞。"
faults = extractor.extract_fault_info(fault_text)

print(f"抽取到 {len(faults)} 个故障信息")

# 2. 知识融合
fusion = create_knowledge_fusion()
knowledge_graph = fusion.fuse_knowledge(faults)

print(f"融合后有 {len(knowledge_graph.entities)} 个实体")
print(f"发现了 {len(knowledge_graph.relationships)} 条关系")

# 3. 数据库操作（可选）
neo4j_manager = create_neo4j_manager()
try:
    neo4j_manager.connect()
    neo4j_manager.import_knowledge_graph(knowledge_graph)
    print("成功导入Neo4j数据库")
except Exception as e:
    print(f"数据库操作失败: {e}")

# 4. 可视化
visualizer = create_visualizer()
output_file = "output/my_knowledge_graph.html"
visualizer.visualize_knowledge_graph(knowledge_graph, output_file)
print(f"可视化文件已生成: {output_file}")
```

### 输出数据格式

系统生成的JSON数据包含以下结构：

```json
{
  "entities": [
    {
      "name": "实体名称",
      "type": "Equipment|Phenomenon|Cause|Solution",
      "attributes": {
        "description": "详细描述",
        "source_text": "原文引用"
      },
      "aliases": ["别名1", "别名2"]
    }
  ],
  "relationships": [
    {
      "start_entity": "起始实体",
      "end_entity": "结束实体", 
      "relation_type": "关系类型",
      "confidence": 0.95,
      "source_text": "原文引用"
    }
  ]
}
```

## 功能特性

### 🔍 智能信息抽取

- **基于LangExtract框架**: Schema驱动的信息抽取，确保输出格式一致性
- **多模型支持**: 支持Ollama、本地模型等多种LLM
- **批量处理**: 支持批量文本处理和并行抽取
- **精确溯源**: 保留原文引用，便于结果验证
- **模拟抽取器**: 内置模拟数据，无需外部依赖即可体验功能

### 🧠 知识融合

- **智能实体对齐**: 基于字符串相似度的智能匹配
- **设备编号规则**: 专门针对工业设备编号的匹配规则
- **同义词识别**: 自动识别和处理同义词
- **去重合并**: 智能去重和实体合并
- **置信度评估**: 为每个抽取结果提供置信度评分

### 💾 图数据库存储

- **Neo4j集成**: 原生图数据库存储，支持复杂图查询
- **自动索引**: 自动创建索引优化查询性能
- **事务一致性**: 保证数据一致性
- **Cypher查询**: 支持Cypher图查询语言
- **批量导入**: 高效的批量数据导入

### 📊 可视化生成

- **Pyvis网络图**: 基于vis.js的交互式网络图
- **多种布局**: 支持力导向、层次等多种布局算法
- **交互功能**: 节点拖拽、缩放、搜索等
- **样式定制**: 支持节点颜色、形状、标签定制
- **独立HTML**: 生成独立HTML文件，便于分享和部署

### 🏢 企业级特性

- **配置化管理**: 通过配置文件灵活配置各项参数
- **错误处理**: 完善的错误处理和异常恢复
- **日志记录**: 详细的运行日志和调试信息
- **性能优化**: 批量处理和并行计算优化
- **统计分析**: 自动生成统计报告和分析结果

## 扩展开发

### 添加新的实体类型

1. **更新数据模型** (`src/models.py`)

```python
from enum import Enum

class EntityType(Enum):
    EQUIPMENT = "Equipment"
    PHENOMENON = "Phenomenon" 
    CAUSE = "Cause"
    SOLUTION = "Solution"
    NEW_TYPE = "NewType"  # 添加新类型

# 更新实体类型常量
ENTITY_TYPES = [et.value for et in EntityType]
```

2. **更新可视化配置** (`src/visualizer.py`)

```python
# 添加新实体的颜色和样式配置
ENTITY_COLORS = {
    EntityType.EQUIPMENT: "#3498db",
    EntityType.PHENOMENON: "#e74c3c", 
    EntityType.CAUSE: "#f39c12",
    EntityType.SOLUTION: "#2ecc71",
    EntityType.NEW_TYPE: "#9b59b6",  # 新颜色
}

ENTITY_SHAPES = {
    EntityType.EQUIPMENT: "dot",
    EntityType.PHENOMENON: "diamond",
    EntityType.CAUSE: "square", 
    EntityType.SOLUTION: "triangle",
    EntityType.NEW_TYPE: "star",  # 新形状
}
```

3. **更新抽取提示词** (`src/extractor.py`)

在提示词模板中添加新实体的提取规则：

```python
EXTRACTION_TEMPLATE = """
请从以下工业故障文本中提取信息，识别以下类型的实体：
- Equipment (设备): 工业设备、机器、组件
- Phenomenon (现象): 故障现象、异常表现  
- Cause (原因): 故障原因、根因分析
- Solution (措施): 解决方案、处理措施
- NewType (新类型): {新类型的描述}

文本: {text}

请以JSON格式输出结果...
"""
```

### 自定义抽取规则

1. **修改提示词模板**
   - 调整 `src/extractor.py` 中的 `EXTRACTION_TEMPLATE`
   - 添加领域特定的抽取规则
   - 优化示例数据

2. **调整数据模型**
   - 更新 `src/models.py` 中的 `FaultInfo` 类
   - 添加新的字段和验证规则

3. **更新处理逻辑**
   - 修改 `src/alignment.py` 中的对齐规则
   - 调整 `src/visualizer.py` 中的可视化配置


## 故障排除

### 常见问题及解决方案

#### 1. Python依赖安装失败

**问题**: `ModuleNotFoundError` 或 `pip install` 失败

**解决方案**:

```bash
# 升级pip
python -m pip install --upgrade pip

# 使用虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 清理并重新安装
pip uninstall -r requirements.txt -y
pip install -r requirements.txt

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

#### 2. Neo4j连接失败

**问题**: `ConnectionError` 或无法连接到Neo4j

**解决方案**:

```bash
# 检查Neo4j服务状态
docker ps | grep neo4j

# 重启Neo4j容器
docker restart neo4j

# 检查端口占用
netstat -tulpn | grep 7474
netstat -tulpn | grep 7687

# 查看Neo4j日志
docker logs neo4j

# 验证配置文件
cat config/config.ini

# 测试连接
python -c "
from src.neo4j_manager import create_neo4j_manager
manager = create_neo4j_manager()
manager.connect()
print('Neo4j连接成功')
"
```

#### 3. Ollama服务不可用

**问题**: `ConnectionError` 或模型加载失败

**解决方案**:

```bash
# 检查Ollama服务状态
ollama list

# 启动服务
ollama serve

# 检查端口
netstat -tulpn | grep 11434

# 重新下载模型
ollama pull llama2
# 或使用更小的模型
ollama pull llama2:7b

# 测试API
curl http://localhost:11434/api/tags

# 检查模型状态
ollama ps
```

#### 4. 信息抽取效果不佳

**问题**: 抽取结果不准确或不完整

**解决方案**:

```python
# 1. 调整提示词
# 编辑 src/extractor.py 中的 EXTRACTION_TEMPLATE

# 2. 尝试不同的模型
# 在 config.ini 中修改 model_name

# 3. 优化文本预处理
# 添加文本清洗和格式化

# 4. 使用模拟抽取器进行对比
builder = IndustrialKnowledgeGraphBuilder(use_mock=True)
# 对比模拟结果和真实抽取结果
```

#### 5. 实体对齐错误

**问题**: 相似实体没有被正确合并

**解决方案**:

```python
# 1. 调整相似度阈值
# 在 config.ini 中修改 [similarity] threshold

# 2. 添加领域特定规则
# 编辑 src/alignment.py 中的对齐规则

# 3. 完善同义词库
# 添加更多同义词映射

# 4. 调试对齐过程
from src.alignment import create_knowledge_fusion
fusion = create_knowledge_fusion()
# 添加调试日志查看对齐过程
```

#### 6. 可视化显示异常

**问题**: HTML文件打开后图谱不显示或显示异常

**解决方案**:

1. **检查HTML文件完整性**
   ```bash
   # 检查文件大小
   ls -la output/knowledge_graph.html
   
   # 查看文件内容
   head -50 output/knowledge_graph.html
   ```

2. **验证浏览器兼容性**
   - 建议使用Chrome或Firefox
   - 检查浏览器控制台错误信息

3. **检查网络连接**
   - Pyvis需要加载CDN资源
   - 确保网络连接正常

4. **调整可视化参数**
   ```python
   # 编辑 src/visualizer.py
   visualizer = create_visualizer(
       width="100%",
       height="600px", 
       directed=True
   )
   ```

### 调试模式

#### 启用详细日志

```python
# 在main.py中添加
import logging

# 设置日志级别
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('debug.log'),
        logging.StreamHandler()
    ]
)

# 运行程序
python main.py --use-mock
```

#### 组件级调试

```python
# 单独测试各个组件
from src.extractor import create_extractor
from src.alignment import create_knowledge_fusion

# 测试抽取器
extractor = create_extractor(use_mock=True)
test_text = "P-101离心泵出口压力下降20%，伴随异常振动。"
result = extractor.extract_fault_info(test_text)
print("抽取结果:", result)

# 测试融合器
fusion = create_knowledge_fusion()
kg = fusion.fuse_knowledge(result)
print("融合结果:", len(kg.entities), "个实体")
```

## 数据说明

### 实体类型说明

- **Equipment (设备)**: 工业设备、机器、组件、仪表等
  - 示例: "P-101离心泵", "V-201反应釜", "T-301换热器"

- **Phenomenon (现象)**: 故障现象、异常表现、检测到的症状
  - 示例: "压力下降", "异常振动", "泄漏", "温度升高"

- **Cause (原因)**: 故障原因、根因分析、导致问题的因素
  - 示例: "叶轮堵塞", "密封件老化", "润滑油不足"

- **Solution (措施)**: 解决方案、处理措施、预防措施
  - 示例: "清理叶轮异物", "更换密封圈", "补充润滑油"

### 关系类型说明

- **causes**: 设备 → 现象（设备出现某种现象）
  - 示例: "P-101离心泵" causes "压力下降"

- **leads_to**: 现象 → 原因（现象导致的原因）
  - 示例: "压力下降" leads_to "叶轮堵塞"

- **requires**: 原因 → 措施（原因需要采取的措施）
  - 示例: "叶轮堵塞" requires "清理叶轮异物"

- **affects**: 设备 ↔ 设备（设备间的相互影响）
  - 示例: "P-101离心泵" affects "V-201反应釜"

### 示例数据

系统包含5个示例故障报告：

1. **fault_report_1.txt**: P-101离心泵压力下降故障
2. **fault_report_2.txt**: V-201反应釜机械密封泄漏
3. **fault_report_3.txt**: C-301压缩机噪音增大
4. **fault_report_4.txt**: H-401换热器效率下降
5. **fault_report_5.txt**: F-501过滤器堵塞

每个报告都包含完整的设备信息、故障现象、原因分析和处理措施。

---

**注意**: 本项目为学习和演示目的，在生产环境中使用时请根据实际需求进行相应的安全性和性能优化。
