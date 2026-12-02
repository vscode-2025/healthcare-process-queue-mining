"""
一致性检查模块
"""
import pandas as pd
import numpy as np
from typing import List, Dict


def detect_deviations(event_log: pd.DataFrame, standard_flow: List[str]) -> List[Dict]:
    """
    检测事件日志相对于标准流程的偏差
    
    Args:
        event_log: 事件日志 DataFrame
        standard_flow: 标准流程列表，如 ['Triage', 'Registration', 'Assessment']
        
    Returns:
        list: 偏差列表，每个元素是 {'type': str, 'case_id': str, 'details': dict}
    """
    deviations = []
    
    for case_id, group in event_log.groupby('case_id'):
        actual_flow = group.sort_values('timestamp')['activity'].tolist()
        
        # 检测跳步
        for std_activity in standard_flow:
            if std_activity not in actual_flow:
                deviations.append({
                    'type': 'Skip',
                    'case_id': case_id,
                    'skipped_activity': std_activity,
                    'actual_flow': actual_flow,
                    'standard_flow': standard_flow
                })
        
        # 检测顺序错误（检查标准流程中相邻活动的顺序）
        for i in range(len(standard_flow) - 1):
            std_prev = standard_flow[i]
            std_next = standard_flow[i + 1]
            
            if std_prev in actual_flow and std_next in actual_flow:
                idx_prev = actual_flow.index(std_prev)
                idx_next = actual_flow.index(std_next)
                
                if idx_next < idx_prev:  # 顺序颠倒
                    deviations.append({
                        'type': 'Order',
                        'case_id': case_id,
                        'expected': f"{std_prev} → {std_next}",
                        'actual': f"{std_next} → {std_prev}",
                        'actual_flow': actual_flow,
                        'standard_flow': standard_flow
                    })
        
        # 检测额外活动（标准流程中没有的活动）
        extra_activities = [act for act in actual_flow if act not in standard_flow]
        if extra_activities:
            deviations.append({
                'type': 'Extra',
                'case_id': case_id,
                'extra_activities': extra_activities,
                'actual_flow': actual_flow,
                'standard_flow': standard_flow
            })
    
    return deviations


def analyze_deviation_impact(deviations: List[Dict], event_log: pd.DataFrame) -> pd.DataFrame:
    """
    分析偏差的影响（如等待时间增加）
    
    Args:
        deviations: 偏差列表
        event_log: 事件日志 DataFrame
        
    Returns:
        DataFrame: 偏差影响统计
    """
    if len(deviations) == 0:
        return pd.DataFrame()
    
    # 获取偏差 case 的等待时间
    deviation_cases = set(d['case_id'] for d in deviations)
    
    # 计算偏差 case 的平均等待时间
    deviation_waiting_times = []
    for case_id in deviation_cases:
        case_events = event_log[event_log['case_id'] == case_id]
        if 'waiting_time' in case_events.columns:
            max_waiting = case_events['waiting_time'].max()
            if pd.notna(max_waiting):
                deviation_waiting_times.append(max_waiting)
    
    # 计算正常 case 的平均等待时间
    normal_cases = set(event_log['case_id'].unique()) - deviation_cases
    normal_waiting_times = []
    for case_id in normal_cases:
        case_events = event_log[event_log['case_id'] == case_id]
        if 'waiting_time' in case_events.columns:
            max_waiting = case_events['waiting_time'].max()
            if pd.notna(max_waiting):
                normal_waiting_times.append(max_waiting)
    
    # 统计偏差类型
    deviation_stats = {}
    for dev in deviations:
        dev_type = dev['type']
        if dev_type not in deviation_stats:
            deviation_stats[dev_type] = {
                'count': 0,
                'cases': set()
            }
        deviation_stats[dev_type]['count'] += 1
        deviation_stats[dev_type]['cases'].add(dev['case_id'])
    
    # 构建结果 DataFrame
    results = []
    for dev_type, stats in deviation_stats.items():
        results.append({
            'deviation_type': dev_type,
            'count': stats['count'],
            'num_cases': len(stats['cases']),
            'avg_waiting_time_deviation': np.mean(deviation_waiting_times) if deviation_waiting_times else 0,
            'avg_waiting_time_normal': np.mean(normal_waiting_times) if normal_waiting_times else 0
        })
    
    if results:
        df_results = pd.DataFrame(results)
        df_results['waiting_time_increase'] = (
            df_results['avg_waiting_time_deviation'] - 
            df_results['avg_waiting_time_normal']
        )
        return df_results
    
    return pd.DataFrame()
