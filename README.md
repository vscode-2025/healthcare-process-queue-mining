# Emergency Department Decision Support System

**Process Mining | Queue Mining | Healthcare Analytics | Operational Decision Support**

An interactive Streamlit application designed to analyze emergency department (ED) patient journeys, identify operational bottlenecks, detect process deviations, and support data-driven healthcare decisions.

The application has been demonstrated locally using an event log containing **88,029 event records**.

## Business Problem

Emergency departments face complex operational challenges, including prolonged waiting times, resource constraints, inconsistent patient pathways, and fluctuating demand.

Traditional aggregate reporting provides limited visibility into how these problems emerge throughout the patient journey.

This project applies process mining and queueing theory to transform event-level healthcare data into actionable operational insights.

## Key Features

| Module | Functionality |
|---|---|
| Process Discovery | Automatically reconstruct patient pathways using Directly-Follows Graphs (DFGs). |
| Conformance Checking | Identify skipped activities, sequencing errors, and process deviations. |
| Queue Mining | Analyze queue lengths, arrival rates, service rates, and waiting times. |
| Anomaly Detection | Identify unusually long waiting times and abnormal patient pathways. |
| Data Management | Support interactive CSV event log uploads and sample data exploration. |
| Interactive Dashboard | Present operational insights through a Streamlit interface. |

## Technical Approach

The system follows a modular analytics pipeline:

**Event Log → Data Processing → Process Discovery → Conformance Checking → Queue Mining → Operational Insights**

### Process Mining

- Reconstruct observed patient journeys from timestamped event logs.
- Generate Directly-Follows Graphs to visualize activity transitions.
- Identify process deviations and irregular patient pathways.

### Queue Mining & Operations Research

- Estimate patient arrival and service rates.
- Analyze queue lengths and waiting times.
- Identify potential operational bottlenecks and resource constraints.

### Operational Decision Support

- Detect abnormal waiting times and patient pathways.
- Support evidence-based investigation of operational inefficiencies.
- Provide an interactive interface for healthcare operations analysis.

## Technology Stack

| Category | Technology |
|---|---|
| Programming | Python |
| Application | Streamlit |
| Process Analytics | Process Mining, DFG, Conformance Checking |
| Operations Research | Queueing Theory |
| Data | Event Logs, CSV |
| Visualization | Interactive Dashboards |

## Application Demo

The application supports interactive exploration of emergency department event logs, process flows, queue characteristics, and operational anomalies.

### Application Overview

![Application Overview]
![alt text](<Screenshot 2026-12-02 at 1.40.22 PM.png>)

### Process Discovery

![Process Discovery]
![alt text](<Screenshot 2026-12-02 at 1.41.56 PM.png>)
![alt text](<Screenshot 2026-12-02 at 1.41.24 PM.png>)

### Queue Mining

![Queue Mining]
![alt text](<Screenshot 2026-12-02 at 1.42.09 PM.png>)
![alt text](<Screenshot 2026-12-02 at 1.41.37 PM.png>)



## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Launch the application

```bash
streamlit run app.py
```

### 3. Load data

Upload a compatible event log CSV or select the built-in sample data option.

## Data Schema

| Field | Description | Required |
|---|---|---|
| `case_id` | Unique case identifier | Yes |
| `activity` | Recorded process activity | Yes |
| `timestamp` | Event timestamp | Yes |
| `zone` | Emergency department zone | No |
| `resource` | Assigned operational resource | No |
| `waiting_time` | Recorded waiting duration | No |

## Project Structure

```text
er-decision-support-system/
├── app/
├── core/
├── causality/
├── viz/
├── app.py
├── requirements.txt
├── run_app.sh
├── SETUP.md
└── README.md
```

## Business Value

- Improve visibility into emergency department patient journeys.
- Identify potential sources of excessive waiting.
- Support investigation of workflow deviations.
- Inform resource allocation and process improvement discussions.
- Translate event-level data into operational decision support.

## Future Enhancements

- Left Without Being Seen (LWBS) risk prediction.
- Hospital admission probability prediction.
- Difference-in-Differences (DID) estimation.
- Causal relationship visualization.
- Intervention effect simulation and capacity planning.

These capabilities are planned or under development and are not presented as validated production features.

## Data Privacy & Limitations

This project is an analytical prototype intended for educational and portfolio demonstration purposes.

Public demonstrations should use synthetic or appropriately authorized data. Restricted healthcare event logs and patient-level information must not be distributed.

The application supports operational analysis and is not intended for clinical diagnosis or treatment decisions.


