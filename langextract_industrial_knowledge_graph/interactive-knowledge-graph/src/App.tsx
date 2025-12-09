import React, { useEffect, useRef, useState } from 'react';
import cytoscape, { Core, ElementDefinition, NodeSingular, EdgeSingular } from 'cytoscape';
import './App.css';

interface Entity {
  name: string;
  type: string;
  attributes: {
    description: string;
    location?: string;
  };
  aliases: string[];
}

interface Relationship {
  start_entity: string;
  end_entity: string;
  relation_type: string;
  properties: Record<string, any>;
}

interface KnowledgeGraphData {
  entities: Entity[];
  relationships: Relationship[];
}

function App() {
  const cyRef = useRef<HTMLDivElement>(null);
  const cyInstance = useRef<Core | null>(null);
  const [graphData, setGraphData] = useState<KnowledgeGraphData | null>(null);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // 加载知识图谱数据
  useEffect(() => {
    const loadData = async () => {
      try {
        const response = await fetch('/knowledge_graph.json');
        if (!response.ok) {
          throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data: KnowledgeGraphData = await response.json();
        setGraphData(data);
        setLoading(false);
      } catch (err) {
        console.error('加载知识图谱数据失败:', err);
        setError('加载数据失败，请检查knowledge_graph.json文件是否存在');
        setLoading(false);
      }
    };

    loadData();
  }, []);

  // 初始化Cytoscape图谱
  useEffect(() => {
    if (!cyRef.current || !graphData) return;

    // 转换数据为Cytoscape格式
    const elements: ElementDefinition[] = [];

    // 添加节点
    graphData.entities.forEach(entity => {
      const nodeStyle = getNodeStyle(entity.type);
      elements.push({
        data: {
          id: entity.name,
          label: entity.name,
          type: entity.type,
          description: entity.attributes.description,
          location: entity.attributes.location || '',
          aliases: entity.aliases.join(', ')
        },
        classes: nodeStyle.class
      });
    });

    // 添加边
    graphData.relationships.forEach(rel => {
      elements.push({
        data: {
          id: `${rel.start_entity}-${rel.end_entity}`,
          source: rel.start_entity,
          target: rel.end_entity,
          label: rel.relation_type
        }
      });
    });

    // 初始化Cytoscape
    cyInstance.current = cytoscape({
      container: cyRef.current,
      elements,
      style: [
        {
          selector: 'node',
          style: {
            'background-color': 'data(color)',
            'label': 'data(label)',
            'text-valign': 'center',
            'text-halign': 'center',
            'color': '#fff',
            'text-outline-width': 2,
            'text-outline-color': '#555',
            'width': '60px',
            'height': '60px',
            'font-size': '12px',
            'font-weight': 'bold'
          }
        },
        {
          selector: 'node[type="Equipment"]',
          style: {
            'background-color': '#3b82f6',
            'shape': 'ellipse'
          }
        },
        {
          selector: 'node[type="Phenomenon"]',
          style: {
            'background-color': '#f59e0b',
            'shape': 'diamond'
          }
        },
        {
          selector: 'node[type="Cause"]',
          style: {
            'background-color': '#ef4444',
            'shape': 'rectangle'
          }
        },
        {
          selector: 'node[type="Solution"]',
          style: {
            'background-color': '#10b981',
            'shape': 'triangle'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 3,
            'line-color': '#9ca3af',
            'target-arrow-color': '#9ca3af',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'label': 'data(label)',
            'font-size': '10px',
            'text-rotation': 'autorotate',
            'text-margin-y': -10
          }
        },
        {
          selector: '.highlighted',
          style: {
            'background-color': '#fbbf24',
            'line-color': '#fbbf24',
            'target-arrow-color': '#fbbf24'
          }
        },
        {
          selector: '.faded',
          style: {
            'opacity': 0.3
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
      },
      wheelSensitivity: 0.2,
      minZoom: 0.1,
      maxZoom: 3
    });

    // 添加事件监听器
    cyInstance.current.on('tap', 'node', (evt) => {
      const node = evt.target as NodeSingular;
      showNodeDetails(node);
    });

    cyInstance.current.on('tap', (evt) => {
      if (evt.target === cyInstance.current) {
        clearSelection();
      }
    });

  }, [graphData]);

  // 获取节点样式
  const getNodeStyle = (type: string) => {
    switch (type) {
      case 'Equipment':
        return { color: '#3b82f6', class: 'equipment' };
      case 'Phenomenon':
        return { color: '#f59e0b', class: 'phenomenon' };
      case 'Cause':
        return { color: '#ef4444', class: 'cause' };
      case 'Solution':
        return { color: '#10b981', class: 'solution' };
      default:
        return { color: '#6b7280', class: 'default' };
    }
  };

  // 显示节点详情
  const showNodeDetails = (node: NodeSingular) => {
    const data = node.data();
    setSelectedNode({
      name: data.label,
      type: data.type,
      description: data.description,
      location: data.location,
      aliases: data.aliases
    });

    // 高亮相关节点
    if (cyInstance.current) {
      cyInstance.current.elements().removeClass('highlighted faded');
      const connected = node.closedNeighborhood();
      cyInstance.current.elements().addClass('faded');
      connected.removeClass('faded').addClass('highlighted');
    }
  };

  // 清除选择
  const clearSelection = () => {
    setSelectedNode(null);
    if (cyInstance.current) {
      cyInstance.current.elements().removeClass('highlighted faded');
    }
  };

  // 搜索节点
  const searchNode = () => {
    if (!cyInstance.current || !searchTerm) return;

    const nodes = cyInstance.current.nodes();
    const matchingNodes = nodes.filter(node => 
      node.data('label').toLowerCase().includes(searchTerm.toLowerCase()) ||
      node.data('description').toLowerCase().includes(searchTerm.toLowerCase())
    );

    if (matchingNodes.length > 0) {
      cyInstance.current.elements().removeClass('highlighted faded');
      matchingNodes.removeClass('faded').addClass('highlighted');
      
      // 聚焦到第一个匹配节点
      cyInstance.current.animate({
        center: { eles: matchingNodes[0] },
        zoom: 1.5
      }, {
        duration: 1000
      });

      // 显示第一个匹配节点的详情
      showNodeDetails(matchingNodes[0] as NodeSingular);
    } else {
      alert('未找到匹配的节点');
    }
  };

  // 重置视图
  const resetView = () => {
    if (cyInstance.current) {
      cyInstance.current.fit();
      cyInstance.current.elements().removeClass('highlighted faded');
      setSelectedNode(null);
      setSearchTerm('');
    }
  };

  // 加载状态
  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">正在加载知识图谱数据...</p>
        </div>
      </div>
    );
  }

  // 错误状态
  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-red-50 to-pink-100 flex items-center justify-center">
        <div className="text-center">
          <div className="text-red-600 text-xl mb-4">❌</div>
          <p className="text-red-600">{error}</p>
          <p className="text-gray-500 mt-2">请确保knowledge_graph.json文件存在于public目录中</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* 头部 */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">工业故障知识图谱</h1>
              <p className="text-sm text-gray-500">基于LangExtract智能抽取的可视化展示</p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-sm text-gray-600">
                数据来源: <span className="font-medium">industrial_knowledge_graph/output/knowledge_graph.json</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="flex h-[calc(100vh-80px)]">
        {/* 控制面板 */}
        <div className="w-80 bg-white shadow-lg border-r p-4 overflow-y-auto">
          <div className="space-y-6">
            {/* 搜索 */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                搜索节点
              </label>
              <div className="flex space-x-2">
                <input
                  type="text"
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && searchNode()}
                  placeholder="输入节点名称或描述..."
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                  onClick={searchNode}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  搜索
                </button>
              </div>
            </div>

            {/* 控制按钮 */}
            <div className="space-y-2">
              <button
                onClick={resetView}
                className="w-full px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-500"
              >
                重置视图
              </button>
            </div>

            {/* 图例 */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-3">图例</h3>
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-blue-500 rounded-full"></div>
                  <span className="text-sm text-gray-600">设备 (Equipment)</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-yellow-500 transform rotate-45"></div>
                  <span className="text-sm text-gray-600">现象 (Phenomenon)</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-4 h-4 bg-red-500"></div>
                  <span className="text-sm text-gray-600">原因 (Cause)</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-0 h-0 border-l-2 border-r-2 border-b-4 border-transparent border-b-green-500"></div>
                  <span className="text-sm text-gray-600">措施 (Solution)</span>
                </div>
              </div>
            </div>

            {/* 统计信息 */}
            {graphData && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-3">统计信息</h3>
                <div className="bg-gray-50 p-3 rounded-md space-y-1 text-sm">
                  <div>实体总数: <span className="font-medium">{graphData.entities.length}</span></div>
                  <div>关系总数: <span className="font-medium">{graphData.relationships.length}</span></div>
                  <div className="pt-2 border-t">
                    <div className="text-xs text-gray-500">实体类型分布:</div>
                    {Object.entries(
                      graphData.entities.reduce((acc, entity) => {
                        acc[entity.type] = (acc[entity.type] || 0) + 1;
                        return acc;
                      }, {} as Record<string, number>)
                    ).map(([type, count]) => (
                      <div key={type} className="text-xs text-gray-600">
                        {type}: {count}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* 节点详情 */}
            {selectedNode && (
              <div>
                <h3 className="text-sm font-medium text-gray-700 mb-3">节点详情</h3>
                <div className="bg-blue-50 p-3 rounded-md space-y-2">
                  <div>
                    <span className="text-xs text-gray-500">名称:</span>
                    <div className="font-medium text-sm">{selectedNode.name}</div>
                  </div>
                  <div>
                    <span className="text-xs text-gray-500">类型:</span>
                    <div className="text-sm">{selectedNode.type}</div>
                  </div>
                  <div>
                    <span className="text-xs text-gray-500">描述:</span>
                    <div className="text-sm">{selectedNode.description}</div>
                  </div>
                  {selectedNode.location && (
                    <div>
                      <span className="text-xs text-gray-500">位置:</span>
                      <div className="text-sm">{selectedNode.location}</div>
                    </div>
                  )}
                  {selectedNode.aliases && (
                    <div>
                      <span className="text-xs text-gray-500">别名:</span>
                      <div className="text-sm">{selectedNode.aliases}</div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* 图谱容器 */}
        <div className="flex-1 relative">
          <div ref={cyRef} className="w-full h-full" />
          
          {/* 操作提示 */}
          <div className="absolute top-4 right-4 bg-white bg-opacity-90 p-3 rounded-md shadow-sm">
            <div className="text-xs text-gray-600 space-y-1">
              <div>🖱️ 点击节点查看详情</div>
              <div>🔍 使用搜索框定位节点</div>
              <div>🖱️ 滚轮缩放，拖拽移动</div>
              <div>📊 数据来源: 智能抽取系统</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;