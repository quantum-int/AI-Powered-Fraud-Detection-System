import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Load the data
data = [
    {"metric": "System Accuracy", "value": 94.35, "target": 94.0, "unit": "%", "status": "achieved"},
    {"metric": "Processing Speed", "value": 0.23, "benchmark": 1.0, "unit": "seconds", "status": "excellent"},
    {"metric": "Total Transactions", "value": 45234, "unit": "count", "status": "high_volume"},
    {"metric": "Fraud Detected", "value": 387, "rate": 0.86, "unit": "count", "status": "normal"},
    {"metric": "Money Saved", "value": 2847500, "unit": "USD", "status": "high_impact"},
    {"metric": "Detection Rate", "value": 85.67, "industry_avg": 75.0, "unit": "%", "status": "above_average"},
    {"metric": "False Positive Rate", "value": 4.2, "target": 5.0, "unit": "%", "status": "excellent"},
    {"metric": "Uptime", "value": 99.9, "target": 99.5, "unit": "%", "status": "achieved"}
]

df = pd.DataFrame(data)

# Create subplots for dashboard layout
fig = make_subplots(
    rows=2, cols=3,
    subplot_titles=('Accuracy vs Target', 'Detection vs Industry', 'Speed vs Benchmark', 
                   'Daily Volume', 'Financial Impact', 'System Health'),
    specs=[[{"type": "indicator"}, {"type": "indicator"}, {"type": "bar"}],
           [{"type": "bar"}, {"type": "indicator"}, {"type": "bar"}]],
    horizontal_spacing=0.12,
    vertical_spacing=0.25
)

# 1. System Accuracy Gauge (Top Left)
accuracy_data = df[df['metric'] == 'System Accuracy'].iloc[0]
fig.add_trace(go.Indicator(
    mode = "gauge+number",
    value = accuracy_data['value'],
    domain = {'x': [0, 1], 'y': [0, 1]},
    title = {'text': f"Accuracy: {accuracy_data['value']:.1f}%"},
    gauge = {
        'axis': {'range': [90, 100]},
        'bar': {'color': "#2E8B57"},
        'steps': [
            {'range': [90, 94], 'color': "#FFCDD2"},
            {'range': [94, 100], 'color': "#A5D6A7"}],
        'threshold': {
            'line': {'color': "red", 'width': 4},
            'thickness': 0.75,
            'value': accuracy_data['target']}
    }
), row=1, col=1)

# 2. Detection Rate Gauge (Top Middle)
detection_data = df[df['metric'] == 'Detection Rate'].iloc[0]
fig.add_trace(go.Indicator(
    mode = "gauge+number",
    value = detection_data['value'],
    domain = {'x': [0, 1], 'y': [0, 1]},
    title = {'text': f"Detection: {detection_data['value']:.1f}%"},
    gauge = {
        'axis': {'range': [60, 100]},
        'bar': {'color': "#1FB8CD"},
        'steps': [
            {'range': [60, 75], 'color': "#FFCDD2"},
            {'range': [75, 100], 'color': "#A5D6A7"}],
        'threshold': {
            'line': {'color': "orange", 'width': 4},
            'thickness': 0.75,
            'value': detection_data['industry_avg']}
    }
), row=1, col=2)

# 3. Processing Speed Comparison (Top Right)
speed_data = df[df['metric'] == 'Processing Speed'].iloc[0]
fig.add_trace(go.Bar(
    x=['Current', 'Benchmark'],
    y=[speed_data['value'], speed_data['benchmark']],
    marker_color=['#2E8B57', '#DB4545'],
    name='Speed',
    showlegend=False
), row=1, col=3)

# 4. Daily Volume Stats (Bottom Left)
trans_data = df[df['metric'] == 'Total Transactions'].iloc[0]
fraud_data = df[df['metric'] == 'Fraud Detected'].iloc[0]
fig.add_trace(go.Bar(
    x=['Transactions', 'Fraud Cases'],
    y=[trans_data['value']/1000, fraud_data['value']],
    marker_color=['#5D878F', '#D2BA4C'],
    name='Daily Stats',
    showlegend=False
), row=2, col=1)

# 5. Money Saved Indicator (Bottom Middle)
money_data = df[df['metric'] == 'Money Saved'].iloc[0]
fig.add_trace(go.Indicator(
    mode = "number",
    value = money_data['value'],
    number = {'prefix': "$", 'suffix': "", 'font': {'size': 32}},
    title = {'text': "Money Saved", 'font': {'size': 14}},
    domain = {'x': [0, 1], 'y': [0, 1]}
), row=2, col=2)

# 6. System Health Metrics (Bottom Right)
uptime_data = df[df['metric'] == 'Uptime'].iloc[0]
fp_data = df[df['metric'] == 'False Positive Rate'].iloc[0]
fig.add_trace(go.Bar(
    x=['Uptime %', 'False Pos %'],
    y=[uptime_data['value'], fp_data['value']],
    marker_color=['#2E8B57', '#1FB8CD'],
    name='Health',
    showlegend=False
), row=2, col=3)

# Update x-axis labels for bars
fig.update_xaxes(title_text="Metric", row=1, col=3)
fig.update_xaxes(title_text="Volume Type", row=2, col=1)
fig.update_xaxes(title_text="Health Metric", row=2, col=3)

# Update y-axis labels for bars
fig.update_yaxes(title_text="Seconds", row=1, col=3)
fig.update_yaxes(title_text="Count (k)", row=2, col=1)
fig.update_yaxes(title_text="Percentage", row=2, col=3)

# Update layout
fig.update_layout(
    title="Fraud Detection System Dashboard",
    showlegend=False
)

# Format the money saved number
fig.data[4].number.valueformat = ",.0f"

# Update traces for bars
fig.update_traces(cliponaxis=False, selector=dict(type='bar'))

# Save the chart
fig.write_image("fraud_dashboard.png")
fig.write_image("fraud_dashboard.svg", format="svg")