"""
队列可视化模块
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from typing import List, Optional


def plot_queue_length_timeseries(queue_df: pd.DataFrame, zones: Optional[List[str]] = None) -> go.Figure:
    """
    绘制队列长度时间序列图
    
    Args:
        queue_df: DataFrame，列包括 timestamp, queue_length, zone
        zones: 要显示的 zone 列表，None 表示全部
        
    Returns:
        plotly.graph_objects.Figure
    """
    if zones:
        queue_df = queue_df[queue_df['zone'].isin(zones)]
    
    fig = px.line(queue_df, x='timestamp', y='queue_length', color='zone',
                  title='Queue Length Over Time',
                  labels={'queue_length': 'Queue Length', 'timestamp': 'Time'})
    
    fig.update_layout(
        hovermode='x unified',
        xaxis_title='Time',
        yaxis_title='Queue Length (Number of Cases)'
    )
    
    return fig


def plot_waiting_time_distribution(event_log: pd.DataFrame, zones: Optional[List[str]] = None) -> go.Figure:
    """
    绘制等待时间分布箱线图
    
    Args:
        event_log: 事件日志 DataFrame
        zones: 要显示的 zone 列表
        
    Returns:
        plotly.graph_objects.Figure
    """
    if 'waiting_time' not in event_log.columns or 'zone' not in event_log.columns:
        return go.Figure()
    
    df = event_log[event_log['waiting_time'] > 0].copy()
    
    if zones:
        df = df[df['zone'].isin(zones)]
    
    fig = px.box(df, x='zone', y='waiting_time',
                 title='Waiting Time Distribution (by Zone)',
                 labels={'waiting_time': 'Waiting Time (minutes)', 'zone': 'Zone'})
    
    return fig


def plot_queue_heatmap(queue_data: pd.DataFrame) -> go.Figure:
    """
    绘制队列热力图
    
    Args:
        queue_data: DataFrame，列包括 timestamp, zone, queue_length
        
    Returns:
        plotly.graph_objects.Figure
    """
    # 准备数据：按小时和 zone 聚合
    queue_data['hour'] = queue_data['timestamp'].dt.floor('H')
    heatmap_data = queue_data.groupby(['hour', 'zone'])['queue_length'].mean().reset_index()
    heatmap_pivot = heatmap_data.pivot(index='zone', columns='hour', values='queue_length')
    
    fig = px.imshow(heatmap_pivot,
                    labels=dict(x='Time (hours)', y='Zone', color='Queue Length'),
                    title='Queue Length Heatmap',
                    color_continuous_scale='RdYlGn_r',
                    aspect='auto')
    
    return fig
