"""
Directly-Follows Graph (DFG) 构建模块
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from collections import defaultdict


def build_dfg(event_log: pd.DataFrame) -> Dict[Tuple[str, str], Dict]:
    """
    从事件日志构建 Directly-Follows Graph (DFG)
    
    Args:
        event_log: 事件日志 DataFrame，必须包含 case_id, activity, timestamp
        
    Returns:
        dict: {(source_activity, target_activity): {'count': int, 'avg_time': float, 'cases': list}}
    """
    dfg = {}
    node_counts = defaultdict(int)
    
    # 按 case_id 分组处理
    for case_id, group in event_log.groupby('case_id'):
        # 确保按时间排序
        group = group.sort_values('timestamp')
        activities = group['activity'].tolist()
        timestamps = group['timestamp'].tolist()
        
        # 统计节点频次
        for activity in set(activities):
            node_counts[activity] += 1
        
        # 构建直接跟随对
        for i in range(len(activities) - 1):
            source = activities[i]
            target = activities[i + 1]
            pair = (source, target)
            
            # 计算时间间隔（分钟）
            time_diff = (timestamps[i + 1] - timestamps[i]).total_seconds() / 60
            
            if pair not in dfg:
                dfg[pair] = {
                    'count': 0,
                    'total_time': 0.0,
                    'cases': set()
                }
            
            dfg[pair]['count'] += 1
            dfg[pair]['total_time'] += time_diff
            dfg[pair]['cases'].add(case_id)
    
    # 计算平均时间并转换 cases 为列表
    for pair in dfg:
        dfg[pair]['avg_time'] = dfg[pair]['total_time'] / dfg[pair]['count']
        dfg[pair]['cases'] = list(dfg[pair]['cases'])
    
    return dfg, dict(node_counts)


def get_node_stats(dfg: Dict, node_counts: Dict, activity: str) -> Dict:
    """
    获取节点的统计信息
    
    Args:
        dfg: DFG 字典
        node_counts: 节点频次字典
        activity: 活动名称
        
    Returns:
        dict: 节点统计信息
    """
    # 统计作为源节点的边
    outgoing = [(pair, info) for pair, info in dfg.items() if pair[0] == activity]
    # 统计作为目标节点的边
    incoming = [(pair, info) for pair, info in dfg.items() if pair[1] == activity]
    
    total_outgoing_count = sum(info['count'] for _, info in outgoing)
    total_incoming_count = sum(info['count'] for _, info in incoming)
    avg_outgoing_time = np.mean([info['avg_time'] for _, info in outgoing]) if outgoing else 0
    avg_incoming_time = np.mean([info['avg_time'] for _, info in incoming]) if incoming else 0
    
    return {
        'activity': activity,
        'frequency': node_counts.get(activity, 0),
        'outgoing_edges': len(outgoing),
        'incoming_edges': len(incoming),
        'total_outgoing_count': total_outgoing_count,
        'total_incoming_count': total_incoming_count,
        'avg_outgoing_time': avg_outgoing_time,
        'avg_incoming_time': avg_incoming_time
    }


def get_edge_stats(dfg: Dict, source: str, target: str) -> Dict:
    """
    获取边的统计信息
    
    Args:
        dfg: DFG 字典
        source: 源活动
        target: 目标活动
        
    Returns:
        dict: 边统计信息
    """
    pair = (source, target)
    if pair not in dfg:
        return None
    
    info = dfg[pair]
    return {
        'source': source,
        'target': target,
        'count': info['count'],
        'avg_time': info['avg_time'],
        'cases': info['cases'],
        'num_cases': len(info['cases'])
    }
