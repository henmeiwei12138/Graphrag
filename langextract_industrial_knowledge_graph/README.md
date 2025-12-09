# 工业故障知识图谱系统

基于AI信息抽取和交互式可视化的工业故障知识图谱构建系统，实现从非结构化故障文本到交互式知识图谱的完整自动化流程。

## 项目简介

本项目是一个完整的工业故障知识图谱解决方案，包含两个核心组件：

1. **industrial_knowledge_graph** - 工业故障知识图谱构建系统
   - 基于LangExtract和Ollama的AI信息抽取
   - 实体对齐和知识融合
   - Neo4j图数据库存储
   - Pyvis可视化生成

2. **interactive-knowledge-graph** - 交互式知识图谱可视化系统
   - 基于React + TypeScript + Cytoscape.js
   - 动态数据加载和交互式图谱展示
   - 搜索、缩放、拖拽等丰富交互功能
   - 响应式Web应用

## 核心功能

### 🔍 智能信息抽取
- 基于LangExtract框架的Schema驱动抽取
- 支持多种大语言模型（Ollama、本地模型）
- 精确溯源，保留原文引用
- 批量处理和并行抽取

### 🧠 知识融合
- 基于字符串相似度的智能实体对齐
- 设备编号规则匹配
- 同义词识别和映射
- 去重和实体合并

### 💾 图数据库存储
- Neo4j原生图数据库
- 自动索引优化
- 支持复杂图查询
- 事务一致性保证

### 📊 双重可视化方案

#### Pyvis可视化（独立HTML）
- 轻量级独立HTML文件
- 基于vis.js的交互式网络图
- 适合快速预览和分享
- 包含完整示例

#### React可视化（Web应用）
- 完整的Web应用界面
- 基于Cytoscape.js的专业图谱可视化
- 丰富的交互功能：
  - 节点搜索和高亮
  - 缩放和平移
  - 节点拖拽
  - 悬停详情显示
  - 图例和统计信息
- 响应式设计，支持多设备访问

## 技术架构

```
工业故障文本 → AI信息抽取 → 实体对齐 → 图数据库 → 可视化展示
      ↓            ↓         ↓        ↓         ↓
   故障报告    结构化知识   知识图谱   Neo4j    交互图谱
```

### 核心技术栈

**后端系统 (industrial_knowledge_graph)**
- **Python 3.8+** - 主要开发语言
- **LangExtract** - Google开源信息抽取框架
- **Ollama** - 本地大语言模型服务
- **Neo4j** - 图数据库，用于存储知识图谱
- **Pyvis** - Python可视化库，生成交互式HTML
- **FuzzyWuzzy** - 字符串相似度计算，用于实体对齐
- **Pydantic** - 数据验证和设置管理

**前端系统 (interactive-knowledge-graph)**
- **React 18** - 用户界面框架
- **TypeScript** - 类型安全的JavaScript
- **Vite** - 快速构建工具
- **Cytoscape.js** - 专业图谱可视化库
- **Tailwind CSS** - 实用程序优先的CSS框架
- **React Hooks** - 状态管理和副作用处理

## 项目结构

```
工业故障知识图谱系统/
├── README.md                           # 项目总体说明文档
├── industrial_knowledge_graph/         # 知识图谱构建系统
│   ├── README.md                       # 系统详细文档
│   ├── main.py                         # 主程序入口
│   ├── requirements.txt                # Python依赖列表
│   ├── config/
│   │   └── config.ini                  # 配置文件
│   ├── src/                            # 源代码目录
│   │   ├── models.py                   # 数据模型定义
│   │   ├── config.py                   # 配置管理
│   │   ├── extractor.py                # LangExtract信息抽取
│   │   ├── alignment.py                # 实体对齐和去重
│   │   ├── neo4j_manager.py            # Neo4j数据库操作
│   │   └── visualizer.py               # Pyvis可视化
│   ├── data/                           # 示例数据目录
│   │   ├── fault_report_1.txt          # 故障报告示例1
│   │   ├── fault_report_2.txt          # 故障报告示例2
│   │   └── ...                         # 更多示例数据
│   └── output/                         # 输出目录
│       ├── knowledge_graph.html        # Pyvis生成的交互式图谱
│       ├── knowledge_graph.json        # 知识图谱JSON数据
│       ├── statistics.html             # 统计信息页面
│       └── statistics.json             # 统计信息JSON
└── interactive-knowledge-graph/        # 交互式可视化系统
    ├── README.md                       # React项目文档
    ├── package.json                    # Node.js依赖配置
    ├── vite.config.ts                  # Vite构建配置
    ├── src/                            # React源代码
    │   ├── App.tsx                     # 主应用组件
    │   ├── App.css                     # 主应用样式
    │   ├── main.tsx                    # 应用入口
    │   └── index.css                   # 全局样式
    ├── public/                         # 静态资源目录
    │   └── knowledge_graph.json        # 知识图谱数据源
    └── dist/                           # 构建输出目录
        ├── index.html                  # 构建后的HTML
        └── knowledge_graph.json        # 构建后的数据文件
```

## 快速开始

### 环境要求

- **Python 3.8+** - 用于后端系统
- **Node.js 16+** - 用于前端系统
- **Neo4j 4.0+** - 图数据库（可选）
- **Ollama** - 本地LLM服务（可选）

### 1. 克隆项目

```bash
# 假设项目已在本地，直接进入项目目录
cd /path/to/industrial-knowledge-graph-system
```

### 2. 安装后端依赖

```bash
# 进入后端系统目录
cd industrial_knowledge_graph

# 创建虚拟环境

python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装Python依赖
pip install -r requirements.txt
```

### 3. 配置Neo4j（可选）

如果需要使用图数据库功能：

```bash
# 使用Docker启动Neo4j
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

# 访问 http://localhost:7474 登录（用户名: neo4j, 密码: password）
```

### 4. 配置Ollama

如果需要真实AI抽取功能：

```bash
# 安装Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 启动服务
ollama serve

# 下载模型（可选）
ollama pull QWen3:8B
```

### 5. 运行后端系统

```bash
# 使用模拟抽取器运行（推荐初次体验）
python main.py --use-mock

# 处理真实数据目录
python main.py --data-dir data/ --clear-db

# 仅导出结果
python main.py --export-only --output-dir output/
```
在output目录下会生成knowledge_graph.json、knowledge_graph.html、statistics.json、statistics.html文档。打开knowledge_graph.html，就可以看到知识图谱的可视化界面（基于PyVis）。


### 6. 启动前端系统

首先将industrial_knowledge_graph/output目录下生成的knowledge_graph.json知识图谱文件拷贝到interactive-knowledge-graph/public目录下。

```bash
# 进入前端系统目录
cd ../interactive-knowledge-graph

# 安装依赖
npm install
# 或使用pnpm
pnpm install

# 启动开发服务器
npm run dev
# 或
pnpm dev

# 构建生产版本
npm run build
# 或
pnpm build
```

## 使用说明

### 数据格式

系统支持处理包含以下信息的工业故障文本：

```
设备信息 + 故障现象 + 原因分析 + 处理措施
```

**示例：**
```
P-101离心泵出口压力下降20%，伴随异常振动。初步判断为叶轮堵塞。
处理措施：停机并清理叶轮异物。
```

### 配置说明

#### 后端配置 (config/config.ini)

```ini
[neo4j]
uri = bolt://localhost:7687
user = neo4j
password = password

[ollama]
base_url = http://localhost:11434
model_name = QWen3:8B

[langextract]
max_workers = 4
extraction_passes = 2

[similarity]
threshold = 80
algorithm = fuzz_ratio
```

### API使用示例

#### 完整流程示例

```python
from industrial_knowledge_graph.main import IndustrialKnowledgeGraphBuilder

# 创建构建器（使用模拟抽取器）
builder = IndustrialKnowledgeGraphBuilder(use_mock=True)

# 准备文本数据
texts = [
    "P-101离心泵出口压力下降20%，伴随异常振动。初步判断为叶轮堵塞。处理措施：停机并清理叶轮异物。",
    "V-201反应釜的机械密封出现泄漏，泄漏量约为每小时2升。检查发现密封件老化。"
]

# 运行完整流程
knowledge_graph = builder.run_full_pipeline(texts)

print(f"提取了 {len(knowledge_graph.entities)} 个实体")
print(f"发现了 {len(knowledge_graph.relationships)} 条关系")
```

#### 单独使用各组件

```python
from src.extractor import create_extractor
from src.alignment import create_knowledge_fusion
from src.neo4j_manager import create_neo4j_manager
from src.visualizer import create_visualizer

# 1. 信息抽取
extractor = create_extractor(use_mock=True)
faults = extractor.extract_fault_info("P-101离心泵出口压力下降20%，伴随异常振动...")

# 2. 知识融合
fusion = create_knowledge_fusion()
kg = fusion.fuse_knowledge(faults)

# 3. 数据库操作（可选）
neo4j_manager = create_neo4j_manager()
neo4j_manager.connect()
neo4j_manager.import_knowledge_graph(kg)

# 4. 可视化
visualizer = create_visualizer()
visualizer.visualize_knowledge_graph(kg, "output/my_graph.html")
```

### 前端交互功能

访问React应用（本地开发或部署版本），可以使用以下功能：

#### 🔍 搜索功能
- 在搜索框输入关键词
- 匹配的节点会高亮显示
- 支持设备名称、故障现象、原因等搜索

#### 🖱️ 图谱交互
- **缩放**: 鼠标滚轮或触摸手势
- **拖拽**: 拖拽空白区域平移图谱
- **节点拖拽**: 拖拽节点调整位置
- **悬停**: 鼠标悬停显示节点详情

#### 📊 统计信息
- 实时显示节点和边数量
- 按类型分组的统计信息
- 图例显示不同颜色代表的实体类型

#### 🎨 视觉设计
- 不同颜色区分实体类型
- 设备（蓝色）、现象（红色）、原因（橙色）、措施（绿色）
- 箭头表示关系方向
- 响应式设计，支持移动设备

## 部署说明

### 前端部署

#### 直接部署构建文件

```bash
# 构建生产版本
cd interactive-knowledge-graph
npm run build

# 将dist目录部署到Web服务器
# dist/目录包含所有静态文件
```

### 后端部署

后端系统为Python应用，可以：

1. **本地运行**: 直接执行 `python main.py`
2. **Docker容器化**: 打包为Docker镜像
3. **云服务部署**: 部署到AWS、阿里云等平台

## 扩展开发

### 添加新的实体类型

1. **更新数据模型** (`src/models.py`)
```python
class EntityType(Enum):
    EQUIPMENT = "Equipment"
    PHENOMENON = "Phenomenon" 
    CAUSE = "Cause"
    SOLUTION = "Solution"
    NEW_TYPE = "NewType"  # 添加新类型
```

2. **更新可视化配置** (`src/visualizer.py`)
```python
ENTITY_COLORS = {
    EntityType.EQUIPMENT: "#3498db",
    EntityType.PHENOMENON: "#e74c3c",
    EntityType.CAUSE: "#f39c12",
    EntityType.SOLUTION: "#2ecc71",
    EntityType.NEW_TYPE: "#9b59b6",  # 新颜色
}
```

3. **更新抽取提示词** (`src/extractor.py`)
在提示词中添加新实体的提取规则

### 自定义抽取规则

1. **修改提示词模板**
2. **调整示例数据**
3. **更新数据模型**
4. **相应修改对齐和可视化逻辑**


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

# 重新安装依赖
pip install -r requirements.txt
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

# 验证配置文件
cat config/config.ini
```

#### 3. Ollama服务不可用

**问题**: `ConnectionError` 或模型加载失败

**解决方案**:
```bash
# 检查Ollama服务状态
ollama list

# 启动服务
ollama serve

# 重新下载模型
ollama pull QWen3:8B

# 检查端口
netstat -tulpn | grep 11434
```

#### 4. 前端构建失败

**问题**: `npm install` 或 `npm run build` 失败

**解决方案**:
```bash
# 清理缓存
rm -rf node_modules package-lock.json
npm cache clean --force

# 重新安装
npm install

# 检查Node.js版本
node --version  # 需要16+
npm --version

# 使用yarn替代
yarn install
yarn build
```

#### 5. 数据加载问题

**问题**: React应用无法加载知识图谱数据

**解决方案**:
1. 检查 `public/knowledge_graph.json` 文件是否存在
2. 验证JSON格式是否正确
3. 检查浏览器控制台错误信息
4. 确认数据文件路径正确

#### 6. Pyvis可视化显示异常

**问题**: HTML文件打开后图谱不显示或显示异常

**解决方案**:
1. 检查HTML文件完整性
2. 验证浏览器兼容性（建议Chrome/Firefox）
3. 检查网络连接（需要加载CDN资源）
4. 查看浏览器控制台JavaScript错误

### 调试模式

#### 启用详细日志

```python
# 在main.py中添加
import logging
logging.basicConfig(level=logging.DEBUG)

# 或设置环境变量
export PYTHONLOGLEVEL=DEBUG
python main.py --use-mock
```

#### 前端调试

```bash
# 启动开发服务器（包含详细日志）
npm run dev

# 在浏览器中打开开发者工具
# 查看Console、Network、Elements等标签页
```

### 性能监控

#### 后端性能
```python
# 添加性能监控
import time
import psutil

start_time = time.time()
# ... 执行代码 ...
end_time = time.time()

print(f"处理时间: {end_time - start_time:.2f}秒")
print(f"内存使用: {psutil.virtual_memory().percent}%")
```

#### 前端性能
```javascript
// 在React组件中添加性能监控
useEffect(() => {
  const start = performance.now();
  
  // 执行操作
  
  const end = performance.now();
  console.log(`操作耗时: ${end - start}毫秒`);
}, []);
```

## 数据说明

### 知识图谱数据结构

系统生成的知识图谱JSON数据包含以下结构：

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

### 实体类型说明

- **Equipment (设备)**: 工业设备、机器、组件
- **Phenomenon (现象)**: 故障现象、异常表现
- **Cause (原因)**: 故障原因、根因分析
- **Solution (措施)**: 解决方案、处理措施

### 关系类型说明

- **causes**: 设备 → 现象（设备出现某种现象）
- **leads_to**: 现象 → 原因（现象导致的原因）
- **requires**: 原因 → 措施（原因需要采取的措施）
- **affects**: 设备 ↔ 设备（设备间的相互影响）


---

**注意**: 本项目为学习和演示目的，在生产环境中使用时请根据实际需求进行相应的安全性和性能优化。
