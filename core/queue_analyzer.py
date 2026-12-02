"""
排队论分析模块
"""
import pandas as pd
import numpy as np
from typing import Optional, Tuple


def compute_queue_length(event_log: pd.DataFrame, zone: str, 
                        time_window: Optional[Tuple[pd.Timestamp, pd.Timestamp]] = None) -> pd.DataFrame:
    """
    计算队列长度随时间变化
    
    Args:
        event_log: 事件日志 DataFrame
        zone: 目标 zone
        time_window: 时间窗口 (start, end)，可选
        
    Returns:
        DataFrame: 列包括 timestamp, queue_length
    """
    # 筛选该 zone 的事件
    zone_events = event_log[event_log['zone'] == zone].copy()
    
    if time_window:
        zone_events = zone_events[
            (zone_events['timestamp'] >= time_window[0]) &
            (zone_events['timestamp'] <= time_window[1])
        ]
    
    if len(zone_events) == 0:
        return pd.DataFrame(columns=['timestamp', 'queue_length'])
    
    # 对每个 case，找到进入和离开 zone 的时间
    case_times = {}
    for case_id, group in zone_events.groupby('case_id'):
        first_time = group['timestamp'].min()
        last_time = group['timestamp'].max()
        case_times[case_id] = (first_time, last_time)
    
    # 对每个时间点，计算队列长度
    all_times = sorted(set(zone_events['timestamp']))
    queue_lengths = []
    
    for t in all_times:
        count = sum(1 for case_id, (start, end) in case_times.items() 
                   if start <= t <= end)
        queue_lengths.append({'timestamp': t, 'queue_length': count})
    
    return pd.DataFrame(queue_lengths)


def estimate_arrival_rate(event_log: pd.DataFrame, zone: str) -> float:
    """
    估计到达率 λ（每小时到达数）
    
    Args:
        event_log: 事件日志 DataFrame
        zone: 目标 zone
        
    Returns:
        float: 到达率 λ（每小时）
    """
    zone_events = event_log[event_log['zone'] == zone].copy()
    
    if len(zone_events) == 0:
        return 0.0
    
    # 找到每个 case 的首次到达时间
    first_arrivals = zone_events.groupby('case_id')['timestamp'].min()
    
    if len(first_arrivals) == 0:
        return 0.0
    
    # 按小时分组
    first_arrivals = pd.Series(first_arrivals.values, index=first_arrivals.index)
    first_arrivals_df = pd.DataFrame({'case_id': first_arrivals.index, 'timestamp': first_arrivals.values})
    first_arrivals_df['hour'] = first_arrivals_df['timestamp'].dt.floor('H')
    arrivals_per_hour = first_arrivals_df.groupby('hour').size()
    
    # 估计 lambda（Poisson 过程的参数）
    lambda_est = arrivals_per_hour.mean() if len(arrivals_per_hour) > 0 else 0.0
    
    return lambda_est


def estimate_service_rate(event_log: pd.DataFrame, zone: str) -> float:
    """
    估计服务率 μ（每小时服务数）
    
    Args:
        event_log: 事件日志 DataFrame
        zone: 目标 zone
        
    Returns:
        float: 服务率 μ（每小时）
    """
    zone_events = event_log[event_log['zone'] == zone].copy()
    
    if len(zone_events) == 0:
        return 0.0
    
    # 计算每个 case 在该 zone 的服务时间
    case_service_times = []
    for case_id, group in zone_events.groupby('case_id'):
        service_time_min = (group['timestamp'].max() - group['timestamp'].min()).total_seconds() / 60
        if service_time_min > 0:
            case_service_times.append(service_time_min)
    
    if len(case_service_times) == 0:
        return 0.0
    
    # 平均服务时间（分钟）
    avg_service_time_min = np.mean(case_service_times)
    
    # 转换为服务率（每小时服务数）
    mu = 60 / avg_service_time_min if avg_service_time_min > 0 else 0.0
    
    return mu


def compute_utilization(lambda_: float, mu: float, num_servers: int = 1) -> float:
    """
    计算利用率 ρ = λ / (c × μ)
    
    Args:
        lambda_: 到达率
        mu: 服务率
        num_servers: 服务器数量（医生数）
        
    Returns:
        float: 利用率 ρ
    """
    if mu == 0 or num_servers == 0:
        return 0.0
    return lambda_ / (num_servers * mu)
