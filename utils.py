import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

def create_ats_gauge(score):
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "ATS Score", 'font': {'size': 24}},
        delta={'reference': 60},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 40], 'color': "#ff4444"},
                {'range': [40, 60], 'color': "#ffaa00"},
                {'range': [60, 80], 'color': "#00cc44"},
                {'range': [80, 100], 'color': "#0066ff"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 60
            }
        }
    ))
    fig.update_layout(height=300, margin=dict(t=50, b=0))
    return fig

def create_skills_chart(matched_skills, missing_skills):
    labels = ["Matched Skills", "Missing Skills"]
    values = [len(matched_skills), len(missing_skills)]
    colors = ["#00cc44", "#ff4444"]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker_colors=colors
    )])
    fig.update_layout(
        title="Skills Match Analysis",
        height=350,
        margin=dict(t=50, b=0)
    )
    return fig

def create_readiness_bar(readiness_score):
    categories = ["Readiness Score"]
    values = [readiness_score]
    
    color = "#ff4444" if readiness_score < 40 else "#ffaa00" if readiness_score < 70 else "#00cc44"
    
    fig = go.Figure(go.Bar(
        x=values,
        y=categories,
        orientation='h',
        marker_color=color,
        text=[f"{readiness_score}%"],
        textposition='inside'
    ))
    fig.update_layout(
        title="Placement Readiness",
        xaxis=dict(range=[0, 100]),
        height=200,
        margin=dict(t=50, b=0)
    )
    return fig

def create_interview_score_chart(scores):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(range(1, len(scores)+1)),
        y=scores,
        mode='lines+markers',
        marker=dict(size=10, color='#0066ff'),
        line=dict(width=3),
        name="Score"
    ))
    fig.add_hline(y=7, line_dash="dash", line_color="green", 
                  annotation_text="Good Score (7)")
    fig.update_layout(
        title="Interview Performance",
        xaxis_title="Question No.",
        yaxis_title="Score (out of 10)",
        yaxis=dict(range=[0, 10]),
        height=350
    )
    return fig

def get_score_color(score):
    if score >= 80:
        return "🟢"
    elif score >= 60:
        return "🟡"
    else:
        return "🔴"

def format_skills_display(skills):
    return " • ".join([f"`{s}`" for s in skills])