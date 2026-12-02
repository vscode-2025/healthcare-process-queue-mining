"""
数据加载和预处理模块
"""
import pandas as pd
import numpy as np
from typing import Optional


def load_event_log(file_path: str) -> pd.DataFrame:
    """
    加载事件日志 CSV 文件
    
    Args:
        file_path: CSV 文件路径或文件对象
        
    Returns:
        DataFrame: 事件日志
    """
    try:
        df = pd.read_csv(file_path)
        return df
    except Exception as e:
        raise ValueError(f"Failed to load file {file_path}: {str(e)}")


def map_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    自动映射列名到标准格式
    
    Args:
        df: 原始 DataFrame
        
    Returns:
        DataFrame: 列名已映射的 DataFrame
    """
    df = df.copy()
    column_mapping = {}
    
    # 定义列名映射规则
    case_id_variants = ['visit_id', 'case_id', 'caseId', 'Case_ID', 'Visit_ID', 'visitId']
    activity_variants = ['event', 'activity', 'Activity', 'Event', 'action', 'Action']
    timestamp_variants = ['timestamp', 'Timestamp', 'time', 'Time', 'datetime', 'DateTime', 'event_time']
    zone_variants = ['initial_zone', 'zone', 'Zone', 'ZONE', 'location', 'Location']
    
    # 查找并映射 case_id
    for col in df.columns:
        if col.lower() in [v.lower() for v in case_id_variants]:
            if col != 'case_id':
                column_mapping[col] = 'case_id'
            break
    
    # 查找并映射 activity
    for col in df.columns:
        if col.lower() in [v.lower() for v in activity_variants]:
            if col != 'activity':
                column_mapping[col] = 'activity'
            break
    
    # 查找并映射 timestamp
    for col in df.columns:
        if col.lower() in [v.lower() for v in timestamp_variants]:
            if col != 'timestamp':
                column_mapping[col] = 'timestamp'
            break
    
    # 查找并映射 zone
    for col in df.columns:
        if col.lower() in [v.lower() for v in zone_variants]:
            if col != 'zone':
                column_mapping[col] = 'zone'
            break
    
    # 应用映射
    if column_mapping:
        df = df.rename(columns=column_mapping)
    
    return df


def preprocess_event_log(df: pd.DataFrame) -> pd.DataFrame:
    """
    预处理事件日志：列名映射、排序、去重、时间格式转换
    
    Args:
        df: 原始事件日志 DataFrame
        
    Returns:
        DataFrame: 预处理后的事件日志
    """
    df = df.copy()
    
    # 自动映射列名
    df = map_column_names(df)
    
    # 确保必需的列存在
    required_cols = ['case_id', 'activity', 'timestamp']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        available_cols = list(df.columns)
        raise ValueError(
            f"Missing required columns: {missing_cols}\n"
            f"Available columns: {available_cols}\n"
            f"Please ensure your CSV has columns that can be mapped to: case_id (e.g., visit_id), activity (e.g., event), timestamp"
        )
    
    # 转换时间格式
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    
    # 删除时间戳为空的记录
    df = df.dropna(subset=['timestamp'])
    
    # 按 case_id 分组，按 timestamp 排序
    df = df.groupby('case_id').apply(
        lambda x: x.sort_values('timestamp')
    ).reset_index(drop=True)
    
    # 处理同 timestamp 的重复：保留第一个
    df = df.groupby(['case_id', 'timestamp']).first().reset_index()
    
    # 去重：相同 case_id + activity + timestamp 的记录
    df = df.drop_duplicates(subset=['case_id', 'activity', 'timestamp'])
    
    return df


def generate_synthetic_event_log(n_cases: int = 100, start_date: str = '2025-01-26') -> pd.DataFrame:
    """
    生成合成事件日志用于测试
    
    Args:
        n_cases: 病例数量
        start_date: 开始日期
        
    Returns:
        DataFrame: 合成事件日志
    """
    np.random.seed(42)
    cases = []
    base_time = pd.Timestamp(start_date)
    
    zones = ['Zone_A', 'Zone_B']
    activities_standard = ['Triage', 'Registration', 'Assessment', 'Discharge']
    resources = [f'Dr_{i}' for i in range(1, 6)] + [f'Nurse_{i}' for i in range(1, 4)]
    
    for i in range(n_cases):
        case_id = f"CASE_{i:03d}"
        zone = np.random.choice(zones)
        severity = np.random.randint(1, 6)
        
        # 到达时间（24小时内随机）
        arrival = base_time + pd.Timedelta(hours=np.random.uniform(0, 24))
        current_time = arrival
        
        # 标准流程（80%概率）或异常流程（20%概率）
        if np.random.random() < 0.8:
            activities = activities_standard.copy()
        else:
            # 异常流程：可能跳步或改变顺序
            activities = ['Triage', 'Assessment']  # 跳过 Registration
        
        for activity in activities:
            cases.append({
                'case_id': case_id,
                'activity': activity,
                'timestamp': current_time,
                'zone': zone,
                'resource': np.random.choice(resources),
                'patient_id': f"P{i:05d}",
                'severity': severity,
                'arrival_time': arrival,
                'waiting_time': (current_time - arrival).total_seconds() / 60 if activity != 'Triage' else 0.0
            })
            
            # 服务时间（指数分布，平均20分钟）
            service_time = np.random.exponential(20)
            current_time += pd.Timedelta(minutes=service_time)
        
        # 添加结局
        admission = np.random.random() < 0.3  # 30% 入院率
        lwbs = np.random.random() < 0.1 and (current_time - arrival).total_seconds() / 60 > 60  # 10% LWBS（等待>1小时）
        
        if lwbs:
            cases.append({
                'case_id': case_id,
                'activity': 'Left',
                'timestamp': current_time,
                'zone': 'Waiting',
                'resource': 'System',
                'patient_id': f"P{i:05d}",
                'severity': severity,
                'arrival_time': arrival,
                'waiting_time': (current_time - arrival).total_seconds() / 60,
                'admission': False,
                'lwbs': True
            })
        else:
            cases[-1]['admission'] = admission
            cases[-1]['lwbs'] = False
    
    df = pd.DataFrame(cases)
    return df
