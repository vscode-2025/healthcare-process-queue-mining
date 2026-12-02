"""
ER Decision Support System - Main Application Entry
Intelligent Process Mining ER Decision Support System
"""
import streamlit as st
import pandas as pd
import numpy as np
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.data_loader import load_event_log, preprocess_event_log, generate_synthetic_event_log
from core.dfg_builder import build_dfg, get_node_stats, get_edge_stats
from core.queue_analyzer import compute_queue_length, estimate_arrival_rate, estimate_service_rate, compute_utilization
from core.conformance_checker import detect_deviations, analyze_deviation_impact
from viz.dfg_plots import create_dfg_plotly
from viz.queue_plots import plot_queue_length_timeseries, plot_waiting_time_distribution, plot_queue_heatmap

# 页面配置
st.set_page_config(
    page_title="ER Decision Support System",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化 session state
if 'event_log' not in st.session_state:
    st.session_state.event_log = None
if 'dfg' not in st.session_state:
    st.session_state.dfg = None
if 'node_counts' not in st.session_state:
    st.session_state.node_counts = None

# Sidebar: Navigation and Data Management
st.sidebar.title("🏥 ER Decision Support System")
st.sidebar.markdown("---")

# Data Upload
st.sidebar.header("📊 Data Management")
uploaded_file = st.sidebar.file_uploader("Upload Event Log CSV", type=['csv'])

if st.sidebar.button("Use Sample Data"):
    with st.spinner("Generating sample data..."):
        st.session_state.event_log = generate_synthetic_event_log(n_cases=100)
        st.session_state.event_log = preprocess_event_log(st.session_state.event_log)
        st.sidebar.success(f"Loaded {len(st.session_state.event_log)} event records")

if uploaded_file is not None:
    try:
        st.session_state.event_log = load_event_log(uploaded_file)
        st.session_state.event_log = preprocess_event_log(st.session_state.event_log)
        st.sidebar.success(f"Loaded {len(st.session_state.event_log)} event records")
    except Exception as e:
        st.sidebar.error(f"Loading failed: {str(e)}")

# Navigation Menu
st.sidebar.markdown("---")
st.sidebar.header("🧭 Navigation")
page = st.sidebar.radio(
    "Select Module",
    ["Home", "Real-time Monitor", "Process Mining", "Conformance", "Prediction", "Anomaly Detection", "Causality"]
)

# Main Content Area
if page == "Home":
    st.title("🏥 ER Decision Support System")
    st.markdown("### Intelligent Process Mining ER Decision Support System")
    
    st.markdown("""
    **Welcome to the ER Decision Support System!**
    
    This system provides data-driven real-time decision support for Triage Leads through process mining + queueing theory + machine learning:
    - 🔮 **Predictive**: Early identification of high-risk patients (LWBS/Admission)
    - 🔍 **Diagnostic**: Discover process bottlenecks and anomalous paths
    - 📊 **Explanatory**: Understand root causes of delays (causal analysis)
    - ⚡ **Actionable**: Provide executable resource scheduling recommendations
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("System Status", "Ready" if st.session_state.event_log is not None else "Waiting for Data")
    
    with col2:
        if st.session_state.event_log is not None:
            num_cases = st.session_state.event_log['case_id'].nunique()
            st.metric("Number of Cases", num_cases)
        else:
            st.metric("Number of Cases", "-")
    
    with col3:
        if st.session_state.event_log is not None:
            num_events = len(st.session_state.event_log)
            st.metric("Number of Events", num_events)
        else:
            st.metric("Number of Events", "-")
    
    st.markdown("---")
    st.markdown("### 📋 Feature Modules")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Foundational Features:**
        - **F1. Discovery**: Automatically generate DFG (Directly-Follows Graph) from event logs
        - **F2. Conformance**: Detect process deviations (skips, order errors)
        - **F3. Queue Mining**: Queueing theory analysis (queue length, arrival rate, service rate)
        """)
    
    with col2:
        st.markdown("""
        **Advanced Features:**
        - **A1. Prediction Analysis**: LWBS probability, admission probability prediction
        - **A2. Anomaly Detection**: Long wait times, anomalous path identification
        - **A3. Causal Analysis**: DID estimation, intervention effect simulation
        """)
    
    if st.session_state.event_log is None:
        st.info("👈 Please upload a CSV file or use sample data in the sidebar to start analysis")

elif page == "Real-time Monitor":
    st.title("📊 Real-time Monitor")
    
    if st.session_state.event_log is None:
        st.warning("Please upload data or use sample data first")
    else:
        event_log = st.session_state.event_log
        
        # Debug info (can be removed later)
        with st.expander("Debug: Available Columns"):
            st.write(f"Columns: {list(event_log.columns)}")
            st.write(f"Total records: {len(event_log)}")
            st.write(f"Unique cases: {event_log['case_id'].nunique() if 'case_id' in event_log.columns else 'N/A'}")
        
        # Zone Status Cards
        st.subheader("Zone Status Overview")
        zones = event_log['zone'].unique() if 'zone' in event_log.columns else []
        
        if len(zones) == 0:
            st.info("No 'zone' column found. Showing overall statistics instead.")
            # Show overall statistics
            col1, col2, col3 = st.columns(3)
            with col1:
                num_cases = event_log['case_id'].nunique() if 'case_id' in event_log.columns else 0
                st.metric("Total Cases", num_cases)
            with col2:
                num_events = len(event_log)
                st.metric("Total Events", num_events)
            with col3:
                if 'timestamp' in event_log.columns:
                    time_span = (event_log['timestamp'].max() - event_log['timestamp'].min())
                    st.metric("Time Span", f"{time_span.days} days")
                else:
                    st.metric("Time Span", "N/A")
        else:
            cols = st.columns(min(len(zones), 4))
            
            for idx, zone in enumerate(zones[:4]):
                with cols[idx]:
                    zone_events = event_log[event_log['zone'] == zone]
                    # Calculate queue length at latest timestamp
                    if len(zone_events) > 0:
                        latest_time = zone_events['timestamp'].max()
                        queue_length = len(zone_events[zone_events['timestamp'] == latest_time])
                    else:
                        queue_length = 0
                    
                    # Calculate average waiting time
                    if 'waiting_time' in zone_events.columns:
                        avg_waiting = zone_events['waiting_time'].mean()
                    else:
                        avg_waiting = 0
                    
                    st.metric(f"{zone}", f"Queue: {queue_length}", f"Wait: {avg_waiting:.1f}min")
                    
                    # Calculate utilization
                    try:
                        lambda_ = estimate_arrival_rate(event_log, zone)
                        mu = estimate_service_rate(event_log, zone)
                        rho = compute_utilization(lambda_, mu, num_servers=2)  # Assume 2 servers
                        st.progress(min(1.0, rho), text=f"Utilization: {rho:.1%}")
                    except Exception as e:
                        st.caption(f"Utilization calc error: {str(e)}")
        
        # Queue Length Time Series
        st.subheader("Queue Length Trend")
        if 'zone' in event_log.columns and len(zones) > 0:
            try:
                queue_data_list = []
                for zone in zones:
                    queue_df = compute_queue_length(event_log, zone)
                    if len(queue_df) > 0:
                        queue_df['zone'] = zone
                        queue_data_list.append(queue_df)
                
                if queue_data_list:
                    combined_queue_df = pd.concat(queue_data_list, ignore_index=True)
                    fig = plot_queue_length_timeseries(combined_queue_df)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No queue data available for visualization")
            except Exception as e:
                st.error(f"Error generating queue length chart: {str(e)}")
        else:
            st.info("Zone information not available. Queue length trend requires 'zone' column.")
        
        # Waiting Time Distribution
        st.subheader("Waiting Time Distribution")
        if 'waiting_time' in event_log.columns:
            if 'zone' in event_log.columns and len(zones) > 0:
                try:
                    fig = plot_waiting_time_distribution(event_log)
                    st.plotly_chart(fig, use_container_width=True)
                except Exception as e:
                    st.error(f"Error generating waiting time distribution: {str(e)}")
            else:
                # Show overall waiting time statistics
                st.write("**Overall Waiting Time Statistics:**")
                waiting_stats = event_log['waiting_time'].describe()
                st.dataframe(waiting_stats.to_frame().T, use_container_width=True)
        else:
            st.info("Waiting time data not available. This requires a 'waiting_time' column.")
        
        # Queueing Theory Metrics
        st.subheader("Queueing Theory Metrics")
        if len(zones) > 0:
            try:
                metrics_df = []
                for zone in zones:
                    lambda_ = estimate_arrival_rate(event_log, zone)
                    mu = estimate_service_rate(event_log, zone)
                    rho = compute_utilization(lambda_, mu, num_servers=2)
                    
                    metrics_df.append({
                        'Zone': zone,
                        'Arrival Rate λ (per hour)': f"{lambda_:.2f}",
                        'Service Rate μ (per hour)': f"{mu:.2f}",
                        'Utilization ρ': f"{rho:.2%}",
                        'System Status': 'Stable' if rho < 1 else 'Unstable'
                    })
                
                if metrics_df:
                    st.dataframe(pd.DataFrame(metrics_df), use_container_width=True)
            except Exception as e:
                st.error(f"Error calculating queueing metrics: {str(e)}")
        else:
            st.info("Zone information required for queueing theory metrics.")

elif page == "Process Mining":
    st.title("🔍 Process Mining (Discovery)")
    
    if st.session_state.event_log is None:
        st.warning("Please upload data or use sample data first")
    else:
        event_log = st.session_state.event_log
        
        # Generate DFG
        if st.button("Generate DFG", type="primary"):
            with st.spinner("Building DFG..."):
                st.session_state.dfg, st.session_state.node_counts = build_dfg(event_log)
                st.success("DFG generation completed!")
        
        if st.session_state.dfg is not None:
            # Display DFG Graph
            st.subheader("Directly-Follows Graph (DFG)")
            fig = create_dfg_plotly(st.session_state.dfg, st.session_state.node_counts)
            st.plotly_chart(fig, use_container_width=True)
            
            # Node/Edge Details
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Node Statistics")
                if st.session_state.node_counts:
                    node_df = pd.DataFrame([
                        {'Activity': k, 'Frequency': v}
                        for k, v in st.session_state.node_counts.items()
                    ]).sort_values('Frequency', ascending=False)
                    st.dataframe(node_df, use_container_width=True)
            
            with col2:
                st.subheader("Top 10 Paths")
                if st.session_state.dfg:
                    edge_df = pd.DataFrame([
                        {
                            'Path': f"{k[0]} → {k[1]}",
                            'Frequency': v['count'],
                            'Avg Time (min)': f"{v['avg_time']:.1f}"
                        }
                        for k, v in st.session_state.dfg.items()
                    ]).sort_values('Frequency', ascending=False).head(10)
                    st.dataframe(edge_df, use_container_width=True)
        else:
            st.info("Click the button above to generate DFG")

elif page == "Conformance":
    st.title("✅ Conformance Checking")
    
    if st.session_state.event_log is None:
        st.warning("Please upload data or use sample data first")
    else:
        event_log = st.session_state.event_log
        
        # Standard Process Definition
        st.subheader("Define Standard Process")
        standard_flow_input = st.text_input(
            "Enter standard process (comma-separated)",
            value="Triage,Registration,Assessment,Discharge",
            help="Example: Triage,Registration,Assessment,Discharge"
        )
        
        standard_flow = [s.strip() for s in standard_flow_input.split(',')]
        
        if st.button("Detect Deviations", type="primary"):
            with st.spinner("Detecting deviations..."):
                deviations = detect_deviations(event_log, standard_flow)
                st.session_state.deviations = deviations
                st.success(f"Detection completed! Found {len(deviations)} deviations")
        
        if 'deviations' in st.session_state and len(st.session_state.deviations) > 0:
            # Deviation Statistics
            st.subheader("Deviation Statistics")
            impact_df = analyze_deviation_impact(st.session_state.deviations, event_log)
            
            if len(impact_df) > 0:
                st.dataframe(impact_df, use_container_width=True)
            
            # Deviation Details
            st.subheader("Deviation Details")
            deviation_df = pd.DataFrame([
                {
                    'Type': d['type'],
                    'Case ID': d['case_id'],
                    'Details': str(d.get('skipped_activity', d.get('expected', d.get('extra_activities', ''))))
                }
                for d in st.session_state.deviations
            ])
            st.dataframe(deviation_df, use_container_width=True)
        else:
            st.info("Click the button above to start deviation detection")

elif page == "Prediction":
    st.title("🔮 Prediction Analysis")
    st.info("Prediction analysis feature is under development...")
    st.markdown("""
    Planned Features:
    - **LWBS Probability Prediction**: Use XGBoost model to predict patient Leave Without Being Seen (LWBS) probability
    - **Admission Probability Prediction**: Predict patient final admission probability
    - **Model Evaluation**: ROC curve, AUC, F1-Score and other metrics
    """)

elif page == "Anomaly Detection":
    st.title("⚠️ Anomaly Detection")
    
    if st.session_state.event_log is None:
        st.warning("Please upload data or use sample data first")
    else:
        event_log = st.session_state.event_log
        
        if 'waiting_time' in event_log.columns:
            # Long Wait Time Detection
            st.subheader("Long Wait Time Detection")
            threshold_percentile = st.slider("Threshold Percentile", 90, 99, 95)
            
            if 'zone' in event_log.columns:
                for zone in event_log['zone'].unique():
                    zone_events = event_log[event_log['zone'] == zone]
                    if len(zone_events) > 0 and 'waiting_time' in zone_events.columns:
                        threshold = zone_events['waiting_time'].quantile(threshold_percentile / 100)
                        anomalies = zone_events[zone_events['waiting_time'] > threshold]
                        
                        if len(anomalies) > 0:
                            st.write(f"**{zone}**: {len(anomalies)} anomalous cases (threshold: {threshold:.1f} minutes)")
                            st.dataframe(
                                anomalies[['case_id', 'waiting_time', 'activity']].head(10),
                                use_container_width=True
                            )
        else:
            st.warning("Event log is missing 'waiting_time' column")

elif page == "Causality":
    st.title("🔬 Causal Analysis")
    
    if st.session_state.event_log is None:
        st.warning("Please upload data or use sample data first")
    else:
        event_log = st.session_state.event_log
        
        st.markdown("### Correlation Analysis")
        st.info("Full DID (Difference-in-Differences) analysis requires treatment/control group data. Here we show correlation analysis as a starting point.")
        
        # Basic correlation analysis
        if 'waiting_time' in event_log.columns:
            st.subheader("Factors Affecting Waiting Time")
            
            # Create correlation matrix for numeric columns
            numeric_cols = event_log.select_dtypes(include=[np.number]).columns.tolist()
            if 'waiting_time' in numeric_cols and len(numeric_cols) > 1:
                corr_matrix = event_log[numeric_cols].corr()
                
                # Show correlation with waiting_time
                if 'waiting_time' in corr_matrix.columns:
                    waiting_corr = corr_matrix['waiting_time'].sort_values(ascending=False)
                    waiting_corr = waiting_corr[waiting_corr.index != 'waiting_time']  # Remove self-correlation
                    
                    st.write("**Correlation with Waiting Time:**")
                    corr_df = pd.DataFrame({
                        'Factor': waiting_corr.index,
                        'Correlation': waiting_corr.values
                    }).sort_values('Correlation', key=abs, ascending=False)
                    st.dataframe(corr_df, use_container_width=True)
                    
                    # Visualize correlation
                    import plotly.express as px
                    fig = px.bar(
                        corr_df.head(10),
                        x='Factor',
                        y='Correlation',
                        title='Top Factors Correlated with Waiting Time',
                        color='Correlation',
                        color_continuous_scale='RdBu_r'
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
        
        # Zone comparison (if zone available)
        if 'zone' in event_log.columns and 'waiting_time' in event_log.columns:
            st.subheader("Zone Comparison")
            zone_stats = event_log.groupby('zone')['waiting_time'].agg(['mean', 'median', 'std', 'count']).reset_index()
            zone_stats.columns = ['Zone', 'Mean Wait Time', 'Median Wait Time', 'Std Dev', 'Case Count']
            st.dataframe(zone_stats, use_container_width=True)
            
            # Visualize zone differences
            import plotly.express as px
            fig = px.box(event_log, x='zone', y='waiting_time', title='Waiting Time Distribution by Zone')
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        st.markdown("### Planned Advanced Features")
        st.markdown("""
        - **DID Estimation**: Use Difference-in-Differences method to estimate intervention effects
        - **Causal Graph**: Visualize key factors and their causal relationships  
        - **Intervention Effect Simulation**: Simulate effects of interventions such as increasing doctor count
        """)

if __name__ == "__main__":
    pass
