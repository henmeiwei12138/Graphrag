"""
Pyvis可视化模块
基于Pyvis库生成交互式知识图谱可视化
"""

from typing import List, Dict, Any, Optional
from pyvis.network import Network
import json
import os

from .models import KnowledgeGraph, Entity, Relationship, ENTITY_TYPES
from .config import config


class KnowledgeGraphVisualizer:
    """知识图谱可视化器"""
    
    def __init__(self):
        self.width = config.get('visualization', 'width')
        self.height = config.get('visualization', 'height')
        self.directed = config.get_bool('visualization', 'directed')
        
        # 节点颜色配置
        self.node_colors = {
            ENTITY_TYPES['MINERAL_RESOURCE']: '#8B4513',    # 棕色 - 矿产
            ENTITY_TYPES['BASIC_CHEMICAL']: '#2E8B57',      # 海洋绿 - 化学品
            ENTITY_TYPES['CATHODE_MATERIAL']: '#FF4500',    # 橙红 - 正极
            ENTITY_TYPES['ANODE_MATERIAL']: '#1E90FF',      # 宝蓝 - 负极
            ENTITY_TYPES['ELECTROLYTE']: '#FFFF00',         # 黄色 - 电解液
            ENTITY_TYPES['SEPARATOR']: '#C0C0C0',           # 银色 - 隔膜
            ENTITY_TYPES['BATTERY_TYPE']: '#9932CC',        # 紫色 - 电池
            ENTITY_TYPES['APPLICATION']: '#FF69B4',         # 粉红 - 应用
            ENTITY_TYPES['COUNTRY']: '#4682B4',             # 钢蓝 - 国家
            ENTITY_TYPES['COMPANY']: '#DAA520',             # 金菊 - 企业
            ENTITY_TYPES['RECYCLED_RESOURCE']: '#32CD32'    # 酸橙 - 回收
        }
        
        # 节点形状配置
        self.node_shapes = {
            ENTITY_TYPES['MINERAL_RESOURCE']: 'diamond',
            ENTITY_TYPES['BASIC_CHEMICAL']: 'dot',
            ENTITY_TYPES['CATHODE_MATERIAL']: 'dot',
            ENTITY_TYPES['ANODE_MATERIAL']: 'dot',
            ENTITY_TYPES['ELECTROLYTE']: 'dot',
            ENTITY_TYPES['SEPARATOR']: 'dot',
            ENTITY_TYPES['BATTERY_TYPE']: 'box',
            ENTITY_TYPES['APPLICATION']: 'star',
            ENTITY_TYPES['COUNTRY']: 'ellipse',
            ENTITY_TYPES['COMPANY']: 'triangle',
            ENTITY_TYPES['RECYCLED_RESOURCE']: 'hexagon'
        }
        
        # 关系标签映射 - 在这个项目中，我们直接使用提取出来的 relation 字符串作为标签
        self.relation_labels = {}
    
    def create_network(self) -> Network:
        """创建网络图"""
        net = Network(
            height=self.height,
            width=self.width,
            directed=self.directed,
            notebook=False
        )
        
        # 使用简单的配置
        net.set_options("""
        {
          "physics": {
            "enabled": true,
            "stabilization": {"iterations": 100}
          },
          "interaction": {
            "hover": true,
            "tooltipDelay": 200
          }
        }
        """)
        
        return net
    
    def add_entities_to_network(self, net: Network, entities: List[Entity]):
        """向网络添加实体节点"""
        for entity in entities:
            # 获取节点颜色和形状
            color = self.node_colors.get(entity.type, '#95a5a6')
            shape = self.node_shapes.get(entity.type, 'dot')
            
            # 构建节点标签
            label = entity.name
            
            # 构建节点提示信息
            title = f"类型: {entity.type}\n"
            if entity.attributes:
                for key, value in entity.attributes.items():
                    if key != 'name':
                        title += f"{key}: {value}\n"
            
            if entity.aliases:
                title += f"别名: {', '.join(entity.aliases)}\n"
            
            # 添加节点
            net.add_node(
                entity.name,
                label=label,
                color=color,
                shape=shape,
                title=title,
                font={'size': 12, 'color': '#2c3e50'}
            )
    
    def add_relationships_to_network(self, net: Network, relationships: List[Relationship]):
        """向网络添加关系边"""
        for relationship in relationships:
            # 获取关系标签
            label = self.relation_labels.get(relationship.relation_type, relationship.relation_type)
            
            # 构建关系提示信息
            title = f"关系类型: {relationship.relation_type}\n"
            if relationship.properties:
                for key, value in relationship.properties.items():
                    title += f"{key}: {value}\n"
            
            # 添加边
            net.add_edge(
                relationship.start_entity,
                relationship.end_entity,
                label=label,
                title=title,
                arrows='to' if self.directed else '',
                color={'color': '#7f8c8d'},
                font={'size': 10, 'color': '#2c3e50'}
            )
    
    def visualize_knowledge_graph(self, kg: KnowledgeGraph, output_file: str = None) -> str:
        """可视化知识图谱"""
        # 创建网络
        net = self.create_network()
        
        # 添加节点和边
        self.add_entities_to_network(net, kg.entities)
        self.add_relationships_to_network(net, kg.relationships)
        
        # 保存文件
        if output_file is None:
            output_file = os.path.join(os.path.dirname(__file__), '..', 'output', 'knowledge_graph.html')
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 生成HTML文件 - 确保包含完整的pyvis功能
        net.save_graph(output_file)
        
        # 验证并增强生成的HTML文件
        self.enhance_html_file(output_file, kg)
        
        return output_file
    
    def enhance_html_file(self, html_file: str, kg: KnowledgeGraph):
        """增强生成的HTML文件，确保包含完整的交互式图谱"""
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否包含pyvis网络图谱
            if 'vis.Network' in content and 'network = new vis.Network' in content:
                # 文件已经包含pyvis图谱，无需修改
                return
            
            # 如果没有pyvis图谱，创建一个完整的HTML文件
            enhanced_html = self.create_complete_html(kg)
            
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(enhanced_html)
                
        except Exception as e:
            print(f"增强HTML文件时出错: {e}")
            # 如果增强失败，至少创建一个基本的pyvis文件
            self.create_fallback_html(kg, html_file)
    
    def create_complete_html(self, kg: KnowledgeGraph) -> str:
        """创建完整的交互式知识图谱HTML"""
        # 生成节点和边的JavaScript数据
        nodes_js = []
        edges_js = []
        
        # 生成节点数据
        for entity in kg.entities:
            color = self.node_colors.get(entity.type, '#95a5a6')
            shape = self.node_shapes.get(entity.type, 'dot')
            
            # 构建节点提示信息
            title = f"类型: {entity.type}\\n"
            if entity.attributes:
                for key, value in entity.attributes.items():
                    if key != 'name':
                        title += f"{key}: {value}\\n"
            if entity.aliases:
                title += f"别名: {', '.join(entity.aliases)}\\n"

            # 转义单引号，避免JavaScript错误
            escaped_name = entity.name.replace("'", "\\'")
            escaped_title = title.replace("'", "\\'")

            nodes_js.append(f"""
            {{
                id: '{escaped_name}',
                label: '{escaped_name}',
                color: '{color}',
                shape: '{shape}',
                title: '{escaped_title}',
                font: {{size: 12, color: '#2c3e50'}}
            }}""")
        
        # 生成边数据
        for relationship in kg.relationships:
            label = self.relation_labels.get(relationship.relation_type, relationship.relation_type)
            title = f"关系类型: {relationship.relation_type}\\n"
            if relationship.properties:
                for key, value in relationship.properties.items():
                    title += f"{key}: {value}\\n"

            # 转义单引号，避免JavaScript错误
            escaped_start = relationship.start_entity.replace("'", "\\'")
            escaped_end = relationship.end_entity.replace("'", "\\'")
            escaped_title = title.replace("'", "\\'")

            edges_js.append(f"""
            {{
                from: '{escaped_start}',
                to: '{escaped_end}',
                label: '{label}',
                title: '{escaped_title}',
                arrows: 'to',
                color: {{color: '#7f8c8d'}},
                font: {{size: 10, color: '#2c3e50'}}
            }}""")
        
        # 构建完整的HTML
        html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>工业故障知识图谱 - 交互式可视化</title>
    <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .header {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 20px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{
            margin: 0;
            color: #2c3e50;
            font-size: 2.5em;
            font-weight: 300;
        }}
        
        .header p {{
            margin: 10px 0 0 0;
            color: #7f8c8d;
            font-size: 1.1em;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 20px auto;
            padding: 0 20px;
        }}
        
        .stats-bar {{
            display: flex;
            justify-content: center;
            gap: 30px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}
        
        .stat-card {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
            text-align: center;
            min-width: 120px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            color: #7f8c8d;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .network-container {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }}
        
        #network {{
            width: 100%;
            height: 600px;
            border: 2px solid #ecf0f1;
            border-radius: 10px;
            background: #fafafa;
        }}
        
        .controls {{
            display: flex;
            justify-content: center;
            gap: 15px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}
        
        .control-btn {{
            background: linear-gradient(45deg, #3498db, #2980b9);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
        }}
        
        .control-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(52, 152, 219, 0.4);
        }}
        
        .legend {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .legend h3 {{
            margin-top: 0;
            color: #2c3e50;
            text-align: center;
        }}
        
        .legend-items {{
            display: flex;
            justify-content: center;
            gap: 30px;
            flex-wrap: wrap;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .legend-color {{
            width: 20px;
            height: 20px;
            border-radius: 50%;
            border: 2px solid #fff;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }}
        
        .info-panel {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .node-info {{
            display: none;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 4px solid #3498db;
        }}
        
        .node-info.active {{
            display: block;
        }}
        
        @media (max-width: 768px) {{
            .container {{
                padding: 0 10px;
            }}
            
            .stats-bar {{
                gap: 15px;
            }}
            
            .legend-items {{
                flex-direction: column;
                align-items: center;
                gap: 15px;
            }}
            
            #network {{
                height: 400px;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🔋 锂电池产业链知识图谱</h1>
        <p>基于LangExtract智能抽取的交互式产业链可视化</p>
    </div>
    
    <div class="container">
        <div class="stats-bar">
            <div class="stat-card" style="background: linear-gradient(45deg, #3498db, #2980b9); color: white;">
                <div class="stat-number">{len(kg.entities)}</div>
                <div class="stat-label">实体数量</div>
            </div>
            <div class="stat-card" style="background: linear-gradient(45deg, #e74c3c, #c0392b); color: white;">
                <div class="stat-number">{len(kg.relationships)}</div>
                <div class="stat-label">关系数量</div>
            </div>
            <div class="stat-card" style="background: linear-gradient(45deg, #f39c12, #e67e22); color: white;">
                <div class="stat-number">{len(set(e.type for e in kg.entities))}</div>
                <div class="stat-label">实体类型</div>
            </div>
        </div>
        
        <div class="controls">
            <button class="control-btn" onclick="fitNetwork()">🔍 适应视图</button>
            <button class="control-btn" onclick="resetPhysics()">⚡ 重新布局</button>
            <button class="control-btn" onclick="exportNetwork()">📷 导出图片</button>
            <button class="control-btn" onclick="togglePhysics()">⏸️ 暂停/继续</button>
        </div>
        
        <div class="network-container">
            <h2 style="text-align: center; color: #2c3e50; margin-bottom: 20px;">📊 交互式知识图谱</h2>
            <div id="network"></div>
        </div>
        
        <div class="legend">
            <h3>🎨 图例说明</h3>
            <div class="legend-items">
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #3498db;"></div>
                    <span>设备 (Equipment)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #f1c40f; border-radius: 0; transform: rotate(45deg);"></div>
                    <span>现象 (Phenomenon)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #e74c3c; border-radius: 3px;"></div>
                    <span>原因 (Cause)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #2ecc71; clip-path: polygon(50% 0%, 0% 100%, 100% 100%);"></div>
                    <span>措施 (Solution)</span>
                </div>
            </div>
        </div>
        
        <div class="info-panel">
            <h3 style="color: #2c3e50;">📋 节点详情</h3>
            <div id="node-info" class="node-info">
                <p>点击图谱中的节点查看详细信息</p>
            </div>
        </div>
    </div>
    
    <script>
        // 创建节点和边数据
        const nodes = new vis.DataSet([
            {', '.join(nodes_js)}
        ]);
        
        const edges = new vis.DataSet([
            {', '.join(edges_js)}
        ]);
        
        // 创建网络
        const container = document.getElementById('network');
        const data = {{ nodes: nodes, edges: edges }};
        const options = {{
            physics: {{
                enabled: true,
                stabilization: {{iterations: 100}},
                barnesHut: {{
                    gravitationalConstant: -8000,
                    centralGravity: 0.3,
                    springLength: 120,
                    springConstant: 0.04,
                    damping: 0.09
                }}
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 200,
                hideEdgesOnDrag: false,
                hideNodesOnDrag: false
            }},
            nodes: {{
                borderWidth: 2,
                borderWidthSelected: 3,
                shadow: true,
                shadowColor: 'rgba(0,0,0,0.3)',
                shadowSize: 5,
                shadowOffsetX: 2,
                shadowOffsetY: 2
            }},
            edges: {{
                shadow: true,
                shadowColor: 'rgba(0,0,0,0.2)',
                shadowSize: 3,
                shadowOffsetX: 1,
                shadowOffsetY: 1,
                smooth: {{
                    type: 'continuous',
                    roundness: 0.5
                }}
            }},
            layout: {{
                improvedLayout: true
            }}
        }};
        
        const network = new vis.Network(container, data, options);
        
        // 控制函数
        function fitNetwork() {{
            network.fit();
        }}
        
        function resetPhysics() {{
            network.setOptions({{physics: {{enabled: true}}}});
            setTimeout(() => network.fit(), 1000);
        }}
        
        function togglePhysics() {{
            const physics = network.options.physics.enabled;
            network.setOptions({{physics: {{enabled: !physics}}}});
        }}
        
        function exportNetwork() {{
            const canvas = container.querySelector('canvas');
            if (canvas) {{
                const link = document.createElement('a');
                link.download = 'knowledge-graph.png';
                link.href = canvas.toDataURL();
                link.click();
            }}
        }}
        
        // 节点点击事件
        network.on('click', function(params) {{
            if (params.nodes.length > 0) {{
                const nodeId = params.nodes[0];
                const node = nodes.get(nodeId);
                showNodeInfo(node);
            }} else {{
                hideNodeInfo();
            }}
        }});
        
        // 悬停事件
        network.on('hoverNode', function(params) {{
            container.style.cursor = 'pointer';
        }});
        
        network.on('blurNode', function(params) {{
            container.style.cursor = 'default';
        }});
        
        // 显示节点信息
        function showNodeInfo(node) {{
            const infoPanel = document.getElementById('node-info');
            infoPanel.innerHTML = `
                <h4 style="color: #3498db; margin-top: 0;">${{node.label}}</h4>
                <p><strong>类型:</strong> ${{node.title.split('\\n')[0].replace('类型: ', '')}}</p>
                <p><strong>描述:</strong> ${{node.title.split('\\n')[1] || '无'}}</p>
                ${{node.title.includes('别名:') ? `<p><strong>别名:</strong> ${{node.title.split('别名: ')[1]}}</p>` : ''}}
            `;
            infoPanel.classList.add('active');
        }}
        
        function hideNodeInfo() {{
            const infoPanel = document.getElementById('node-info');
            infoPanel.innerHTML = '<p>点击图谱中的节点查看详细信息</p>';
            infoPanel.classList.remove('active');
        }}
        
        // 初始化完成后的处理
        network.once('stabilizationIterationsDone', function() {{
            console.log('图谱布局完成');
        }});
    </script>
</body>
</html>"""
        
        return html_template
    
    def create_fallback_html(self, kg: KnowledgeGraph, output_file: str):
        """创建备用的基本HTML文件"""
        html_content = self.create_complete_html(kg)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def visualize_from_neo4j_data(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]], output_file: str = None) -> str:
        """从Neo4j查询结果可视化"""
        # 创建网络
        net = self.create_network()
        
        # 添加节点
        for node_data in nodes:
            name = node_data['name']
            node_type = node_data['type']
            properties = node_data.get('properties', {})
            
            # 获取节点颜色和形状
            color = self.node_colors.get(node_type, '#95a5a6')
            shape = self.node_shapes.get(node_type, 'dot')
            
            # 构建节点标签和提示
            label = name
            title = f"类型: {node_type}\n"
            for key, value in properties.items():
                if key != 'name':
                    title += f"{key}: {value}\n"
            
            # 添加节点
            net.add_node(
                name,
                label=label,
                color=color,
                shape=shape,
                title=title,
                font={'size': 12, 'color': '#2c3e50'}
            )
        
        # 添加边
        for rel_data in relationships:
            start_name = rel_data['start_name']
            end_name = rel_data['end_name']
            relation_type = rel_data['relation_type']
            properties = rel_data.get('properties', {})
            
            # 获取关系标签
            label = self.relation_labels.get(relation_type, relation_type)
            
            # 构建关系提示
            title = f"关系类型: {relation_type}\n"
            for key, value in properties.items():
                title += f"{key}: {value}\n"
            
            # 添加边
            net.add_edge(
                start_name,
                end_name,
                label=label,
                title=title,
                arrows='to' if self.directed else '',
                color={'color': '#7f8c8d'},
                font={'size': 10, 'color': '#2c3e50'}
            )
        

        
        # 保存文件
        if output_file is None:
            output_file = os.path.join(os.path.dirname(__file__), '..', 'output', 'knowledge_graph.html')
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        # 生成HTML文件
        net.save_graph(output_file)
        
        # 验证并增强生成的HTML文件
        self.enhance_neo4j_html_file(output_file, nodes, relationships)
        
        return output_file
    
    def enhance_neo4j_html_file(self, html_file: str, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]]):
        """增强从Neo4j数据生成的HTML文件"""
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否包含pyvis网络图谱
            if 'vis.Network' in content and 'network = new vis.Network' in content:
                # 文件已经包含pyvis图谱，无需修改
                return
            
            # 如果没有pyvis图谱，创建一个完整的HTML文件
            enhanced_html = self.create_neo4j_complete_html(nodes, relationships)
            
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(enhanced_html)
                
        except Exception as e:
            print(f"增强Neo4j HTML文件时出错: {e}")
            # 如果增强失败，至少创建一个基本的pyvis文件
            self.create_neo4j_fallback_html(nodes, relationships, html_file)
    
    def create_neo4j_complete_html(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]]) -> str:
        """创建完整的Neo4j数据交互式知识图谱HTML"""
        # 生成节点和边的JavaScript数据
        nodes_js = []
        edges_js = []
        
        # 生成节点数据
        for node_data in nodes:
            name = node_data['name']
            node_type = node_data['type']
            properties = node_data.get('properties', {})
            
            # 获取节点颜色和形状
            color = self.node_colors.get(node_type, '#95a5a6')
            shape = self.node_shapes.get(node_type, 'dot')
            
            # 构建节点提示信息
            title = f"类型: {node_type}\\n"
            for key, value in properties.items():
                if key != 'name':
                    title += f"{key}: {value}\\n"

            # 转义单引号，避免JavaScript错误
            escaped_name = name.replace("'", "\\'")
            escaped_title = title.replace("'", "\\'")

            nodes_js.append(f"""
            {{
                id: '{escaped_name}',
                label: '{escaped_name}',
                color: '{color}',
                shape: '{shape}',
                title: '{escaped_title}',
                font: {{size: 12, color: '#2c3e50'}}
            }}""")
        
        # 生成边数据
        for rel_data in relationships:
            start_name = rel_data['start_name']
            end_name = rel_data['end_name']
            relation_type = rel_data['relation_type']
            properties = rel_data.get('properties', {})
            
            # 获取关系标签
            label = self.relation_labels.get(relation_type, relation_type)

            # 构建关系提示
            title = f"关系类型: {relation_type}\\n"
            for key, value in properties.items():
                title += f"{key}: {value}\\n"

            # 转义单引号，避免JavaScript错误
            escaped_start = start_name.replace("'", "\\'")
            escaped_end = end_name.replace("'", "\\'")
            escaped_title = title.replace("'", "\\'")

            edges_js.append(f"""
            {{
                from: '{escaped_start}',
                to: '{escaped_end}',
                label: '{label}',
                title: '{escaped_title}',
                arrows: 'to',
                color: {{color: '#7f8c8d'}},
                font: {{size: 10, color: '#2c3e50'}}
            }}""")
        
        # 使用相同的HTML模板，但替换数据
        html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>工业故障知识图谱 - Neo4j数据可视化</title>
    <script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .header {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 20px;
            text-align: center;
            box-shadow: 0 2px 20px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{
            margin: 0;
            color: #2c3e50;
            font-size: 2.5em;
            font-weight: 300;
        }}
        
        .header p {{
            margin: 10px 0 0 0;
            color: #7f8c8d;
            font-size: 1.1em;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 20px auto;
            padding: 0 20px;
        }}
        
        .stats-bar {{
            display: flex;
            justify-content: center;
            gap: 30px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}
        
        .stat-card {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            padding: 20px;
            border-radius: 15px;
            text-align: center;
            min-width: 120px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            color: #7f8c8d;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .network-container {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        }}
        
        #network {{
            width: 100%;
            height: 600px;
            border: 2px solid #ecf0f1;
            border-radius: 10px;
            background: #fafafa;
        }}
        
        .controls {{
            display: flex;
            justify-content: center;
            gap: 15px;
            margin: 20px 0;
            flex-wrap: wrap;
        }}
        
        .control-btn {{
            background: linear-gradient(45deg, #3498db, #2980b9);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            font-weight: 500;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
        }}
        
        .control-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(52, 152, 219, 0.4);
        }}
        
        .legend {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .legend h3 {{
            margin-top: 0;
            color: #2c3e50;
            text-align: center;
        }}
        
        .legend-items {{
            display: flex;
            justify-content: center;
            gap: 30px;
            flex-wrap: wrap;
        }}
        
        .legend-item {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .legend-color {{
            width: 20px;
            height: 20px;
            border-radius: 50%;
            border: 2px solid #fff;
            box-shadow: 0 2px 5px rgba(0,0,0,0.2);
        }}
        
        .info-panel {{
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        
        .node-info {{
            display: none;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 4px solid #3498db;
        }}
        
        .node-info.active {{
            display: block;
        }}
        
        @media (max-width: 768px) {{
            .container {{
                padding: 0 10px;
            }}
            
            .stats-bar {{
                gap: 15px;
            }}
            
            .legend-items {{
                flex-direction: column;
                align-items: center;
                gap: 15px;
            }}
            
            #network {{
                height: 400px;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🏭 工业故障知识图谱</h1>
        <p>从Neo4j数据库加载的交互式知识图谱可视化</p>
    </div>
    
    <div class="container">
        <div class="stats-bar">
            <div class="stat-card" style="background: linear-gradient(45deg, #3498db, #2980b9); color: white;">
                <div class="stat-number">{len(nodes)}</div>
                <div class="stat-label">实体数量</div>
            </div>
            <div class="stat-card" style="background: linear-gradient(45deg, #e74c3c, #c0392b); color: white;">
                <div class="stat-number">{len(relationships)}</div>
                <div class="stat-label">关系数量</div>
            </div>
            <div class="stat-card" style="background: linear-gradient(45deg, #f39c12, #e67e22); color: white;">
                <div class="stat-number">{len(set(n.get('type') for n in nodes))}</div>
                <div class="stat-label">实体类型</div>
            </div>
        </div>
        
        <div class="controls">
            <button class="control-btn" onclick="fitNetwork()">🔍 适应视图</button>
            <button class="control-btn" onclick="resetPhysics()">⚡ 重新布局</button>
            <button class="control-btn" onclick="exportNetwork()">📷 导出图片</button>
            <button class="control-btn" onclick="togglePhysics()">⏸️ 暂停/继续</button>
        </div>
        
        <div class="network-container">
            <h2 style="text-align: center; color: #2c3e50; margin-bottom: 20px;">📊 Neo4j知识图谱</h2>
            <div id="network"></div>
        </div>
        
        <div class="legend">
            <h3>🎨 图例说明</h3>
            <div class="legend-items">
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #3498db;"></div>
                    <span>设备 (Equipment)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #f1c40f; border-radius: 0; transform: rotate(45deg);"></div>
                    <span>现象 (Phenomenon)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #e74c3c; border-radius: 3px;"></div>
                    <span>原因 (Cause)</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background-color: #2ecc71; clip-path: polygon(50% 0%, 0% 100%, 100% 100%);"></div>
                    <span>措施 (Solution)</span>
                </div>
            </div>
        </div>
        
        <div class="info-panel">
            <h3 style="color: #2c3e50;">📋 节点详情</h3>
            <div id="node-info" class="node-info">
                <p>点击图谱中的节点查看详细信息</p>
            </div>
        </div>
    </div>
    
    <script>
        // 创建节点和边数据
        const nodes = new vis.DataSet([
            {', '.join(nodes_js)}
        ]);
        
        const edges = new vis.DataSet([
            {', '.join(edges_js)}
        ]);
        
        // 创建网络
        const container = document.getElementById('network');
        const data = {{ nodes: nodes, edges: edges }};
        const options = {{
            physics: {{
                enabled: true,
                stabilization: {{iterations: 100}},
                barnesHut: {{
                    gravitationalConstant: -8000,
                    centralGravity: 0.3,
                    springLength: 120,
                    springConstant: 0.04,
                    damping: 0.09
                }}
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 200,
                hideEdgesOnDrag: false,
                hideNodesOnDrag: false
            }},
            nodes: {{
                borderWidth: 2,
                borderWidthSelected: 3,
                shadow: true,
                shadowColor: 'rgba(0,0,0,0.3)',
                shadowSize: 5,
                shadowOffsetX: 2,
                shadowOffsetY: 2
            }},
            edges: {{
                shadow: true,
                shadowColor: 'rgba(0,0,0,0.2)',
                shadowSize: 3,
                shadowOffsetX: 1,
                shadowOffsetY: 1,
                smooth: {{
                    type: 'continuous',
                    roundness: 0.5
                }}
            }},
            layout: {{
                improvedLayout: true
            }}
        }};
        
        const network = new vis.Network(container, data, options);
        
        // 控制函数
        function fitNetwork() {{
            network.fit();
        }}
        
        function resetPhysics() {{
            network.setOptions({{physics: {{enabled: true}}}});
            setTimeout(() => network.fit(), 1000);
        }}
        
        function togglePhysics() {{
            const physics = network.options.physics.enabled;
            network.setOptions({{physics: {{enabled: !physics}}}});
        }}
        
        function exportNetwork() {{
            const canvas = container.querySelector('canvas');
            if (canvas) {{
                const link = document.createElement('a');
                link.download = 'neo4j-knowledge-graph.png';
                link.href = canvas.toDataURL();
                link.click();
            }}
        }}
        
        // 节点点击事件
        network.on('click', function(params) {{
            if (params.nodes.length > 0) {{
                const nodeId = params.nodes[0];
                const node = nodes.get(nodeId);
                showNodeInfo(node);
            }} else {{
                hideNodeInfo();
            }}
        }});
        
        // 悬停事件
        network.on('hoverNode', function(params) {{
            container.style.cursor = 'pointer';
        }});
        
        network.on('blurNode', function(params) {{
            container.style.cursor = 'default';
        }});
        
        // 显示节点信息
        function showNodeInfo(node) {{
            const infoPanel = document.getElementById('node-info');
            infoPanel.innerHTML = `
                <h4 style="color: #3498db; margin-top: 0;">${{node.label}}</h4>
                <p><strong>类型:</strong> ${{node.title.split('\\n')[0].replace('类型: ', '')}}</p>
                <p><strong>描述:</strong> ${{node.title.split('\\n')[1] || '无'}}</p>
                ${{node.title.includes('别名:') ? `<p><strong>别名:</strong> ${{node.title.split('别名: ')[1]}}</p>` : ''}}
            `;
            infoPanel.classList.add('active');
        }}
        
        function hideNodeInfo() {{
            const infoPanel = document.getElementById('node-info');
            infoPanel.innerHTML = '<p>点击图谱中的节点查看详细信息</p>';
            infoPanel.classList.remove('active');
        }}
        
        // 初始化完成后的处理
        network.once('stabilizationIterationsDone', function() {{
            console.log('Neo4j图谱布局完成');
        }});
    </script>
</body>
</html>"""
        
        return html_template
    
    def create_neo4j_fallback_html(self, nodes: List[Dict[str, Any]], relationships: List[Dict[str, Any]], output_file: str):
        """创建Neo4j备用的基本HTML文件"""
        html_content = self.create_neo4j_complete_html(nodes, relationships)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def create_filtered_visualization(self, kg: KnowledgeGraph, entity_types: List[str] = None, output_file: str = None) -> str:
        """创建过滤后的可视化"""
        # 过滤实体
        if entity_types:
            filtered_entities = [e for e in kg.entities if e.type in entity_types]
        else:
            filtered_entities = kg.entities
        
        # 过滤关系（只保留涉及过滤后实体的关系）
        filtered_relationships = []
        entity_names = {e.name for e in filtered_entities}
        
        for rel in kg.relationships:
            if rel.start_entity in entity_names and rel.end_entity in entity_names:
                filtered_relationships.append(rel)
        
        # 创建新的知识图谱
        filtered_kg = KnowledgeGraph()
        filtered_kg.entities = filtered_entities
        filtered_kg.relationships = filtered_relationships
        
        # 可视化
        return self.visualize_knowledge_graph(filtered_kg, output_file)
    
    def create_comparison_visualization(self, kg1: KnowledgeGraph, kg2: KnowledgeGraph, output_file: str = None) -> str:
        """创建对比可视化"""
        # 创建网络
        net = self.create_network()
        
        # 添加第一个图谱的节点（蓝色系）
        for entity in kg1.entities:
            color = self.node_colors.get(entity.type, '#3498db')
            shape = self.node_shapes.get(entity.type, 'dot')
            
            net.add_node(
                f"{entity.name}_1",
                label=f"{entity.name}\n(图谱1)",
                color=color,
                shape=shape,
                font={'size': 10, 'color': '#2c3e50'}
            )
        
        # 添加第二个图谱的节点（绿色系）
        for entity in kg2.entities:
            color = self.node_colors.get(entity.type, '#27ae60')
            shape = self.node_shapes.get(entity.type, 'dot')
            
            net.add_node(
                f"{entity.name}_2",
                label=f"{entity.name}\n(图谱2)",
                color=color,
                shape=shape,
                font={'size': 10, 'color': '#2c3e50'}
            )
        
        # 添加关系
        for relationship in kg1.relationships:
            net.add_edge(
                f"{relationship.start_entity}_1",
                f"{relationship.end_entity}_1",
                color={'color': '#3498db'},
                width=2
            )
        
        for relationship in kg2.relationships:
            net.add_edge(
                f"{relationship.start_entity}_2",
                f"{relationship.end_entity}_2",
                color={'color': '#27ae60'},
                width=2
            )
        

        
        # 保存文件
        if output_file is None:
            output_file = os.path.join(os.path.dirname(__file__), '..', 'output', 'comparison_graph.html')
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        net.save_graph(output_file)
        
        return output_file
    
    def generate_statistics_html(self, kg: KnowledgeGraph, output_file: str = None) -> str:
        """生成统计信息HTML"""
        if output_file is None:
            output_file = os.path.join(os.path.dirname(__file__), '..', 'output', 'statistics.html')
        
        # 计算统计信息
        stats = {
            'total_entities': len(kg.entities),
            'total_relationships': len(kg.relationships),
            'entity_types': {},
            'relationship_types': {}
        }
        
        # 统计实体类型
        for entity in kg.entities:
            entity_type = entity.type
            stats['entity_types'][entity_type] = stats['entity_types'].get(entity_type, 0) + 1
        
        # 统计关系类型
        for relationship in kg.relationships:
            rel_type = relationship.relation_type
            stats['relationship_types'][rel_type] = stats['relationship_types'].get(rel_type, 0) + 1
        
        # 生成HTML
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>知识图谱统计信息</title>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .stat-card {{ background: #f8f9fa; padding: 20px; margin: 10px 0; border-radius: 8px; }}
                .stat-number {{ font-size: 2em; font-weight: bold; color: #3498db; }}
                .stat-label {{ color: #7f8c8d; }}
                .chart-container {{ margin: 20px 0; }}
            </style>
        </head>
        <body>
            <h1>工业故障知识图谱统计</h1>
            
            <div class="stat-card">
                <div class="stat-number">{total_entities}</div>
                <div class="stat-label">总实体数量</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-number">{total_relationships}</div>
                <div class="stat-label">总关系数量</div>
            </div>
            
            <h2>实体类型分布</h2>
            <div class="chart-container">
        """
        
        html_content = html_template.format(
            total_entities=stats['total_entities'],
            total_relationships=stats['total_relationships']
        )
        
        for entity_type, count in stats['entity_types'].items():
            html_content += f"""
                <div class="stat-card">
                    <strong>{entity_type}:</strong> {count} 个
                </div>
            """
        
        html_content += """
            </div>
            
            <h2>关系类型分布</h2>
            <div class="chart-container">
        """
        
        for rel_type, count in stats['relationship_types'].items():
            html_content += f"""
                <div class="stat-card">
                    <strong>{rel_type}:</strong> {count} 个
                </div>
            """
        
        html_content += """
            </div>
        </body>
        </html>
        """
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_file


def create_visualizer() -> KnowledgeGraphVisualizer:
    """创建可视化器"""
    return KnowledgeGraphVisualizer()