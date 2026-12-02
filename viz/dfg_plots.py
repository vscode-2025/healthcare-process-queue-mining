"""
DFG 可视化模块
"""
import plotly.graph_objects as go
import networkx as nx
from typing import Dict, Tuple


def create_dfg_plotly(dfg: Dict[Tuple[str, str], Dict], node_counts: Dict[str, int]) -> go.Figure:
    """
    使用 Plotly 创建 DFG 可视化
    
    Args:
        dfg: DFG 字典
        node_counts: 节点频次字典
        
    Returns:
        plotly.graph_objects.Figure: DFG 图
    """
    # 创建 NetworkX 图
    G = nx.DiGraph()
    
    # 添加节点
    all_nodes = set()
    for (source, target), info in dfg.items():
        all_nodes.add(source)
        all_nodes.add(target)
        G.add_edge(source, target, weight=info['count'], time=info['avg_time'])
    
    # 使用 spring layout
    pos = nx.spring_layout(G, k=2, iterations=50)
    
    # 提取边的坐标
    edge_x = []
    edge_y = []
    edge_info = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
        edge_info.append({
            'source': edge[0],
            'target': edge[1],
            'count': G[edge[0]][edge[1]]['weight'],
            'time': G[edge[0]][edge[1]]['time']
        })
    
    # 创建边的 trace
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=2, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    # 提取节点的坐标和大小
    node_x = []
    node_y = []
    node_text = []
    node_size = []
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        freq = node_counts.get(node, 0)
        node_text.append(f"{node}<br>Frequency: {freq}")
        node_size.append(max(10, min(50, freq / 5)))  # 节点大小基于频次
    
    # 创建节点的 trace
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        text=[node for node in G.nodes()],
        textposition="middle center",
        hovertext=node_text,
        marker=dict(
            showscale=True,
            colorscale='YlGnBu',
            reversescale=True,
            color=node_size,
            size=node_size,
            colorbar=dict(
                thickness=15,
                title="Node Frequency",
                xanchor="left"
            ),
            line=dict(width=2)
        )
    )
    
    # 创建图形
    fig = go.Figure(data=[edge_trace, node_trace],
                   layout=go.Layout(
                       title=dict(
                           text='Directly-Follows Graph (DFG)',
                           font=dict(size=16)
                       ),
                       showlegend=False,
                       hovermode='closest',
                       margin=dict(b=20, l=5, r=5, t=40),
                       annotations=[dict(
                           text="Click nodes to view details",
                           showarrow=False,
                           xref="paper", yref="paper",
                           x=0.005, y=-0.002,
                           xanchor="left", yanchor="bottom",
                           font=dict(color="#888", size=12)
                       )],
                       xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                       yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
                   ))
    
    return fig
