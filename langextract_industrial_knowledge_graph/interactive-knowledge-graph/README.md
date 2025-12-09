# 交互式知识图谱可视化系统

基于React + TypeScript + Cytoscape.js的交互式知识图谱可视化Web应用，提供丰富的图谱交互功能和现代化的用户界面。

## 项目概述

本系统是工业故障知识图谱系统的可视化组件，专门用于展示和交互知识图谱数据：

- **📊 动态数据加载**: 从JSON文件异步加载知识图谱数据
- **🔍 智能搜索**: 支持节点搜索和高亮显示
- **🖱️ 丰富交互**: 缩放、拖拽、节点选择等交互功能
- **📱 响应式设计**: 支持桌面和移动设备
- **🎨 现代化界面**: 基于React和Tailwind CSS的现代UI设计

## 技术架构

```
知识图谱数据 → React应用 → Cytoscape.js → 交互式图谱展示
      ↓           ↓           ↓              ↓
   JSON文件    组件化界面    图谱引擎        用户交互
```

### 核心技术栈

- **React 18** - 用户界面框架
- **TypeScript** - 类型安全的JavaScript
- **Vite** - 快速构建工具和开发服务器
- **Cytoscape.js** - 专业图谱可视化库
- **Tailwind CSS** - 实用程序优先的CSS框架
- **React Hooks** - 状态管理和副作用处理

## 项目结构

```
interactive-knowledge-graph/
├── README.md                       # 项目文档
├── package.json                    # Node.js依赖配置
├── vite.config.ts                  # Vite构建配置
├── tsconfig.json                   # TypeScript配置
├── tsconfig.app.json               # 应用TypeScript配置
├── tsconfig.node.json              # Node.js TypeScript配置
├── tailwind.config.js              # Tailwind CSS配置
├── postcss.config.js               # PostCSS配置
├── eslint.config.js                # ESLint配置
├── components.json                 # UI组件配置
├── index.html                      # HTML模板
├── public/                         # 静态资源目录
│   └── knowledge_graph.json        # 知识图谱数据源
└── src/                            # React源代码
    ├── main.tsx                    # 应用入口
    ├── App.tsx                     # 主应用组件
    ├── App.css                     # 主应用样式
    ├── index.css                   # 全局样式
    ├── vite-env.d.ts               # Vite类型定义
    ├── components/                 # React组件目录
    │   └── ui/                     # UI组件库
    ├── hooks/                      # 自定义Hooks
    └── lib/                        # 工具库
```

## 快速开始

### 环境要求

- **Node.js 16+** - JavaScript运行时
- **npm 7+** 或 **pnpm** - 包管理器

### 1. 安装依赖

```bash
# 进入项目目录
cd interactive-knowledge-graph

# 使用npm安装依赖
npm install

# 或使用pnpm（推荐，更快）
pnpm install
```

### 2. 启动开发服务器

```bash
# 使用npm启动
npm run dev

# 或使用pnpm启动
pnpm dev
```

开发服务器将在 `http://localhost:5173` 启动，支持热重载。

### 3. 构建生产版本

```bash
# 使用npm构建
npm run build

# 或使用pnpm构建
pnpm build
```

构建完成后，`dist/` 目录包含所有静态文件，可以部署到任何Web服务器。

### 4. 预览生产版本

```bash
# 预览构建结果
npm run preview

# 或使用pnpm预览
pnpm preview
```

## 功能特性

### 🔍 智能搜索功能

- **实时搜索**: 输入关键词实时过滤节点
- **高亮显示**: 匹配的节点和关联边高亮显示
- **搜索范围**: 支持设备名称、故障现象、原因、措施等搜索
- **搜索历史**: 记住最近的搜索关键词


### 🖱️ 丰富的交互功能

#### 图谱操作
- **缩放**: 鼠标滚轮或触摸手势缩放图谱
- **平移**: 拖拽空白区域平移视图
- **节点拖拽**: 拖拽节点调整位置
- **框选**: 鼠标拖拽框选多个节点

#### 节点交互
- **点击选择**: 点击节点选中并显示详情
- **悬停显示**: 鼠标悬停显示节点基本信息
- **多选**: Ctrl/Cmd + 点击多选节点
- **邻接高亮**: 选中节点时高亮相邻节点

#### 布局控制
- **自动布局**: 力导向布局自动排列节点
- **手动调整**: 支持手动调整节点位置
- **布局重置**: 一键重置为初始布局

### 📊 统计信息显示

- **实时统计**: 显示节点和边的数量统计
- **类型分布**: 按实体类型分组的统计信息
- **图例显示**: 不同颜色代表的实体类型说明


### 🎨 现代化UI设计

#### 视觉设计
- **渐变背景**: 美观的渐变色背景
- **毛玻璃效果**: 现代化的毛玻璃UI组件
- **响应式布局**: 适配不同屏幕尺寸
- **深色主题**: 护眼的深色界面

#### 实体类型颜色编码
- **设备 (Equipment)**: 蓝色 `#3498db`
- **现象 (Phenomenon)**: 红色 `#e74c3c`
- **原因 (Cause)**: 橙色 `#f39c12`
- **措施 (Solution)**: 绿色 `#2ecc71`

#### 交互反馈
- **悬停效果**: 鼠标悬停时的视觉反馈
- **选中状态**: 清晰的选中状态指示
- **加载状态**: 数据加载时的进度指示
- **错误处理**: 友好的错误提示信息

### 📱 响应式设计

- **桌面端**: 完整的图谱展示和所有交互功能
- **平板端**: 适配中等屏幕尺寸
- **移动端**: 触摸友好的交互界面
- **自适应布局**: 根据屏幕尺寸自动调整布局

## 使用说明

### 数据格式

系统从 `public/knowledge_graph.json` 加载知识图谱数据，数据格式如下：

```json
{
  "entities": [
    {
      "name": "P-101离心泵出口压力下降20%",
      "type": "Equipment",
      "attributes": {
        "description": "设备: P-101离心泵出口压力下降20%"
      },
      "aliases": []
    },
    {
      "name": "压力下降",
      "type": "Phenomenon",
      "attributes": {
        "description": "故障现象: 压力下降"
      },
      "aliases": []
    }
  ],
  "relationships": [
    {
      "start_entity": "P-101离心泵出口压力下降20%",
      "end_entity": "压力下降",
      "relation_type": "causes"
    }
  ]
}
```

### 实体类型说明

- **Equipment (设备)**: 工业设备、机器、组件
- **Phenomenon (现象)**: 故障现象、异常表现
- **Cause (原因)**: 故障原因、根因分析
- **Solution (措施)**: 解决方案、处理措施

## 开发指南

### 项目配置

#### Vite配置 (`vite.config.ts`)

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 5173,
    open: true,
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
  },
})
```

#### TypeScript配置 (`tsconfig.json`)

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

### 组件开发

#### 主应用组件 (`src/App.tsx`)

```typescript
import React, { useEffect, useRef, useState } from 'react';
import cytoscape, { Core } from 'cytoscape';
import './App.css';

interface GraphData {
  entities: Array<{
    name: string;
    type: string;
    attributes: Record<string, any>;
    aliases: string[];
  }>;
  relationships: Array<{
    start_entity: string;
    end_entity: string;
    relation_type: string;
    confidence?: number;
    source_text?: string;
  }>;
}

const App: React.FC = () => {
  const cyRef = useRef<Core | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  // 加载知识图谱数据
  useEffect(() => {
    const loadData = async () => {
      try {
        const response = await fetch('/knowledge_graph.json');
        const data = await response.json();
        setGraphData(data);
      } catch (error) {
        console.error('加载数据失败:', error);
      }
    };
    loadData();
  }, []);

  // 初始化Cytoscape
  useEffect(() => {
    if (!containerRef.current || !graphData) return;

    // 转换为Cytoscape格式
    const elements = [
      ...graphData.entities.map(entity => ({
        data: {
          id: entity.name,
          label: entity.name,
          type: entity.type,
          ...entity.attributes
        }
      })),
      ...graphData.relationships.map(rel => ({
        data: {
          source: rel.start_entity,
          target: rel.end_entity,
          label: rel.relation_type
        }
      }))
    ];

    // 初始化图谱
    cyRef.current = cytoscape({
      container: containerRef.current,
      elements,
      style: [
        {
          selector: 'node',
          style: {
            'background-color': '#3498db',
            'label': 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            'color': '#fff',
            'font-size': '12px',
            'width': '60px',
            'height': '60px'
          }
        },
        {
          selector: 'node[type="Equipment"]',
          style: {
            'background-color': '#3498db'
          }
        },
        {
          selector: 'node[type="Phenomenon"]',
          style: {
            'background-color': '#e74c3c'
          }
        },
        {
          selector: 'node[type="Cause"]',
          style: {
            'background-color': '#f39c12'
          }
        },
        {
          selector: 'node[type="Solution"]',
          style: {
            'background-color': '#2ecc71'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 2,
            'line-color': '#ccc',
            'target-arrow-color': '#ccc',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '10px',
            'text-rotation': 'autorotate'
          }
        },
        {
          selector: '.highlighted',
          style: {
            'background-color': '#e74c3c',
            'line-color': '#e74c3c',
            'target-arrow-color': '#e74c3c'
          }
        }
      ],
      layout: {
        name: 'cose',
        idealEdgeLength: 100,
        nodeOverlap: 20,
        refresh: 20,
        fit: true,
        padding: 30,
        randomize: false,
        componentSpacing: 100,
        nodeRepulsion: 400000,
        edgeElasticity: 100,
        nestingFactor: 5,
        gravity: 80,
        numIter: 1000,
        initialTemp: 200,
        coolingFactor: 0.95,
        minTemp: 1.0
      }
    });

    return () => {
      if (cyRef.current) {
        cyRef.current.destroy();
      }
    };
  }, [graphData]);

  // 搜索功能
  const handleSearch = (query: string) => {
    setSearchQuery(query);
    if (!cyRef.current) return;

    if (!query.trim()) {
      cyRef.current.elements().removeClass('highlighted');
      return;
    }

    const matchedNodes = cyRef.current.nodes().filter(node =>
      node.data('label').toLowerCase().includes(query.toLowerCase()) ||
      node.data('type').toLowerCase().includes(query.toLowerCase())
    );

    cyRef.current.elements().removeClass('highlighted');
    matchedNodes.addClass('highlighted');
    matchedNodes.connectedEdges().addClass('highlighted');
  };

  return (
    <div className="app">
      <header className="header">
        <h1>工业故障知识图谱可视化系统</h1>
        <div className="search-container">
          <input
            type="text"
            placeholder="搜索节点..."
            value={searchQuery}
            onChange={(e) => handleSearch(e.target.value)}
            className="search-input"
          />
        </div>
      </header>
      
      <div className="main-content">
        <div className="graph-container" ref={containerRef} />
        
        <aside className="sidebar">
          <div className="stats">
            <h3>图谱统计</h3>
            {graphData && (
              <div>
                <p>节点数: {graphData.entities.length}</p>
                <p>关系数: {graphData.relationships.length}</p>
              </div>
            )}
          </div>
          
          <div className="legend">
            <h3>图例</h3>
            <div className="legend-item">
              <span className="color-box equipment"></span>
              <span>设备</span>
            </div>
            <div className="legend-item">
              <span className="color-box phenomenon"></span>
              <span>现象</span>
            </div>
            <div className="legend-item">
              <span className="color-box cause"></span>
              <span>原因</span>
            </div>
            <div className="legend-item">
              <span className="color-box solution"></span>
              <span>措施</span>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
};

export default App;
```

#### 自定义Hooks (`src/hooks/`)

```typescript
// useCytoscape.ts
import { useEffect, useRef } from 'react';
import cytoscape, { Core } from 'cytoscape';

export const useCytoscape = (containerRef: React.RefObject<HTMLDivElement>) => {
  const cyRef = useRef<Core | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    cyRef.current = cytoscape({
      container: containerRef.current,
      // 配置选项
    });

    return () => {
      if (cyRef.current) {
        cyRef.current.destroy();
      }
    };
  }, [containerRef]);

  return cyRef;
};
```

### 样式开发

#### 主样式 (`src/App.css`)

```css
.app {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.header {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
}

.header h1 {
  color: white;
  margin: 0;
  font-size: 1.5rem;
}

.search-container {
  flex: 0 0 300px;
}

.search-input {
  width: 100%;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.2);
  color: white;
  font-size: 1rem;
}

.search-input::placeholder {
  color: rgba(255, 255, 255, 0.7);
}

.main-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.graph-container {
  flex: 1;
  position: relative;
}

.sidebar {
  width: 250px;
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 1rem;
  border-left: 1px solid rgba(255, 255, 255, 0.2);
  overflow-y: auto;
}

.stats, .legend {
  margin-bottom: 2rem;
}

.stats h3, .legend h3 {
  color: white;
  margin-bottom: 1rem;
  font-size: 1.1rem;
}

.stats p {
  color: rgba(255, 255, 255, 0.9);
  margin: 0.5rem 0;
}

.legend-item {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
  color: rgba(255, 255, 255, 0.9);
}

.color-box {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  margin-right: 0.5rem;
}

.color-box.equipment {
  background-color: #3498db;
}

.color-box.phenomenon {
  background-color: #e74c3c;
}

.color-box.cause {
  background-color: #f39c12;
}

.color-box.solution {
  background-color: #2ecc71;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header {
    flex-direction: column;
    gap: 1rem;
  }
  
  .search-container {
    flex: none;
    width: 100%;
  }
  
  .main-content {
    flex-direction: column;
  }
  
  .sidebar {
    width: 100%;
    height: 200px;
    border-left: none;
    border-top: 1px solid rgba(255, 255, 255, 0.2);
  }
}
```

## 部署说明

### 构建生产版本

```bash
# 构建项目
npm run build
# 或
pnpm build
```

构建完成后，`dist/` 目录包含所有静态文件。

### 部署选项

#### 1. 静态文件服务器

将 `dist/` 目录部署到任何静态文件服务器：

```bash
# 使用serve包
npm install -g serve
serve dist

# 或使用Python内置服务器
cd dist
python -m http.server 8000
```

#### 2. Docker部署

```dockerfile
# Dockerfile
FROM nginx:alpine

COPY dist/ /usr/share/nginx/html/

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

```bash
# 构建和运行
docker build -t knowledge-graph .
docker run -p 80:80 knowledge-graph
```

### 数据源配置

#### 本地数据文件

将知识图谱JSON文件放置在 `public/` 目录：

```bash
# 复制数据文件
cp ../industrial_knowledge_graph/output/knowledge_graph.json public/
```

#### 远程API数据

修改 `App.tsx` 中的数据加载逻辑：

```typescript
// 从远程API加载数据
const loadData = async () => {
  try {
    const response = await fetch('https://your-api.com/knowledge-graph');
    const data = await response.json();
    setGraphData(data);
  } catch (error) {
    console.error('加载数据失败:', error);
  }
};
```

## 故障排除

### 常见问题及解决方案

#### 1. 数据加载失败

**问题**: 控制台显示网络错误或数据解析失败

**解决方案**:

```typescript
// 添加错误处理和重试机制
const loadData = async (retryCount = 0) => {
  try {
    const response = await fetch('/knowledge_graph.json');
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    const data = await response.json();
    setGraphData(data);
  } catch (error) {
    console.error('加载数据失败:', error);
    
    if (retryCount < 3) {
      // 3秒后重试
      setTimeout(() => loadData(retryCount + 1), 3000);
    } else {
      // 显示错误信息给用户
      setError('数据加载失败，请检查网络连接或联系管理员');
    }
  }
};
```

#### 2. 图谱显示异常

**问题**: 图谱容器为空或显示异常

**解决方案**:

```typescript
// 确保容器尺寸正确
useEffect(() => {
  if (containerRef.current) {
    // 设置容器尺寸
    containerRef.current.style.width = '100%';
    containerRef.current.style.height = '100%';
    
    // 强制重新渲染
    if (cyRef.current) {
      cyRef.current.resize();
      cyRef.current.fit();
    }
  }
}, [containerRef.current]);
```

#### 3. 性能问题

**问题**: 大图谱渲染缓慢或卡顿

**解决方案**:

```typescript
// 优化Cytoscape配置
const cyConfig = {
  // 禁用不必要的功能
  boxSelectionEnabled: false,
  autounselectify: true,
  
  // 优化渲染性能
  textureOnViewport: true,
  pixelRatio: 1,
  
  // 限制交互
  minZoom: 0.1,
  maxZoom: 3,
  
  // 优化布局
  layout: {
    name: 'cose',
    fit: true,
    padding: 30,
    randomize: false,
    componentSpacing: 100,
    nodeRepulsion: 400000,
    edgeElasticity: 100,
    nestingFactor: 5,
    gravity: 80,
    numIter: 1000,
    initialTemp: 200,
    coolingFactor: 0.95,
    minTemp: 1.0
  }
};
```

#### 4. 移动端适配问题

**问题**: 在移动设备上图谱无法正常交互

**解决方案**:

```typescript
// 添加触摸事件支持
const initTouchEvents = () => {
  if (!cyRef.current) return;

  // 启用触摸事件
  cyRef.current.boxSelectionEnabled(false);
  cyRef.current.autoungrabify(false);
  cyRef.current.autolock(false);
  
  // 自定义触摸交互
  cyRef.current.on('tap', 'node', (evt) => {
    const node = evt.target;
    // 处理节点点击
    handleNodeClick(node);
  });
};
```

#### 5. 搜索功能异常

**问题**: 搜索无法找到匹配的节点

**解决方案**:

```typescript
// 改进搜索算法
const handleSearch = (query: string) => {
  if (!cyRef.current || !query.trim()) {
    cyRef.current?.elements().removeClass('highlighted');
    return;
  }

  const searchTerms = query.toLowerCase().split(' ');
  
  const matchedNodes = cyRef.current.nodes().filter(node => {
    const label = node.data('label').toLowerCase();
    const type = node.data('type').toLowerCase();
    const description = node.data('description')?.toLowerCase() || '';
    
    // 检查是否包含所有搜索词
    return searchTerms.every(term => 
      label.includes(term) || 
      type.includes(term) || 
      description.includes(term)
    );
  });

  cyRef.current.elements().removeClass('highlighted');
  matchedNodes.addClass('highlighted');
  matchedNodes.connectedEdges().addClass('highlighted');
  
  // 自动居中显示匹配结果
  if (matchedNodes.length > 0) {
    cyRef.current.fit(matchedNodes, 50);
  }
};
```


---

**注意**: 本项目为学习和演示目的，在生产环境中使用时请根据实际需求进行相应的安全性和性能优化。
