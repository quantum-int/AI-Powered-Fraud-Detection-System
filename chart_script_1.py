import plotly.graph_objects as go
import pandas as pd

# Create the data
data = [
    {"model": "Random Forest", "accuracy": 92.1, "precision": 88.5, "recall": 82.3},
    {"model": "Gradient Boosting", "accuracy": 91.8, "precision": 90.2, "recall": 79.1},
    {"model": "Logistic Regression", "accuracy": 89.7, "precision": 75.4, "recall": 91.2},
    {"model": "Neural Network", "accuracy": 90.5, "precision": 83.7, "recall": 85.6},
    {"model": "ENSEMBLE MODEL", "accuracy": 94.35, "precision": 89.23, "recall": 85.67}
]

df = pd.DataFrame(data)

# Shorten model names to fit 15 character limit
df['model_short'] = df['model'].apply(lambda x: 
    'Random Forest' if x == 'Random Forest' else
    'Gradient Boost' if x == 'Gradient Boosting' else
    'Logistic Reg' if x == 'Logistic Regression' else
    'Neural Net' if x == 'Neural Network' else
    'ENSEMBLE' if x == 'ENSEMBLE MODEL' else x
)

# Create the grouped bar chart
fig = go.Figure()

# Brand colors from the theme
colors = ['#1FB8CD', '#DB4545', '#2E8B57']

# Add bars for each metric
metrics = ['accuracy', 'precision', 'recall']
metric_names = ['Accuracy', 'Precision', 'Recall']

for i, (metric, name) in enumerate(zip(metrics, metric_names)):
    # Create custom marker colors - highlight ensemble model
    marker_colors = []
    for model in df['model']:
        if model == 'ENSEMBLE MODEL':
            # Use a slightly different shade or pattern for ensemble
            marker_colors.append(colors[i])
        else:
            marker_colors.append(colors[i])
    
    fig.add_trace(go.Bar(
        name=name,
        x=df['model_short'],
        y=df[metric],
        marker_color=colors[i],
        text=[f'{val:.1f}%' for val in df[metric]],
        textposition='outside',
        textfont=dict(size=10)
    ))

# Update layout
fig.update_layout(
    title='ML Model Performance - Fraud Detection',
    xaxis_title='Models',
    yaxis_title='Performance (%)',
    barmode='group',
    legend=dict(orientation='h', yanchor='bottom', y=1.05, xanchor='center', x=0.5)
)

# Update y-axis to show percentage format
fig.update_yaxes(range=[0, 100], ticksuffix='%')

# Update traces to clip on axis
fig.update_traces(cliponaxis=False)

# Save the chart
fig.write_image('chart.png')
fig.write_image('chart.svg', format='svg')