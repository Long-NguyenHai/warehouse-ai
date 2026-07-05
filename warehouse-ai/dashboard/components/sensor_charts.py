"""Real-time sensor charts component using Plotly."""

from __future__ import annotations

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from simulator.warehouse_model import WarehouseModel


# Dark theme template
_LAYOUT_TEMPLATE = dict(
    paper_bgcolor="#0f172a",
    plot_bgcolor="#1e293b",
    font=dict(color="#e2e8f0", family="Inter, sans-serif"),
    margin=dict(l=40, r=20, t=40, b=30),
)


def render_robot_battery_chart(warehouse: WarehouseModel) -> go.Figure:
    """Horizontal bar chart showing battery levels for all robots."""
    robots = warehouse.robots
    names = [r.name for r in robots]
    batteries = [r.battery for r in robots]
    colors = ["#ef4444" if b < 20 else "#f59e0b" if b < 50 else "#22c55e" for b in batteries]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=names,
        x=batteries,
        orientation="h",
        marker=dict(color=colors, line=dict(color="#334155", width=1)),
        text=[f"{b:.1f}%" for b in batteries],
        textposition="inside",
        textfont=dict(color="white", size=12),
    ))
    fig.update_layout(
        **_LAYOUT_TEMPLATE,
        title=dict(text="🔋 Robot Battery Levels", font=dict(size=14)),
        xaxis=dict(range=[0, 100], title="Battery (%)", gridcolor="#334155"),
        yaxis=dict(gridcolor="#334155"),
        height=200,
    )
    return fig


def render_temperature_gauge(warehouse: WarehouseModel) -> go.Figure:
    """Gauge charts showing robot and ambient temperatures."""
    robots = warehouse.robots
    ambient = warehouse.environment.get("ambient_temperature", 24.0)

    fig = make_subplots(
        rows=1,
        cols=len(robots) + 1,
        specs=[[{"type": "indicator"}] * (len(robots) + 1)],
        subplot_titles=["Ambient"] + [r.name.split("#")[1].strip() if "#" in r.name else r.id for r in robots],
    )

    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=ambient,
        number=dict(suffix="°C", font=dict(size=16)),
        gauge=dict(
            axis=dict(range=[15, 50], tickcolor="#64748b"),
            bar=dict(color="#3b82f6"),
            bgcolor="#1e293b",
            bordercolor="#334155",
            steps=[
                dict(range=[15, 25], color="rgba(34,197,94,0.12)"),
                dict(range=[25, 35], color="rgba(245,158,11,0.12)"),
                dict(range=[35, 50], color="rgba(239,68,68,0.12)"),
            ],
        ),
    ), row=1, col=1)

    for i, robot in enumerate(robots):
        color = "#22c55e" if robot.temperature < 40 else "#f59e0b" if robot.temperature < 50 else "#ef4444"
        fig.add_trace(go.Indicator(
            mode="gauge+number",
            value=robot.temperature,
            number=dict(suffix="°C", font=dict(size=16)),
            gauge=dict(
                axis=dict(range=[25, 65], tickcolor="#64748b"),
                bar=dict(color=color),
                bgcolor="#1e293b",
                bordercolor="#334155",
                steps=[
                    dict(range=[25, 40], color="rgba(34,197,94,0.12)"),
                    dict(range=[40, 50], color="rgba(245,158,11,0.12)"),
                    dict(range=[50, 65], color="rgba(239,68,68,0.12)"),
                ],
            ),
        ), row=1, col=i + 2)

    fig.update_layout(
        **_LAYOUT_TEMPLATE,
        height=220,
        title=dict(text="🌡️ Temperature Monitoring", font=dict(size=14)),
    )
    for annotation in fig.layout.annotations:
        annotation.font = dict(color="#94a3b8", size=10)

    return fig


def render_environment_cards(warehouse: WarehouseModel) -> go.Figure:
    """Number indicators for environment metrics."""
    env = warehouse.environment

    fig = make_subplots(
        rows=1, cols=4,
        specs=[[{"type": "indicator"}] * 4],
    )

    metrics = [
        ("🌡️ Temp", env.get("ambient_temperature", 24.0), "°C", "#3b82f6"),
        ("💧 Humidity", env.get("humidity", 55.0), "%", "#06b6d4"),
        ("🌬️ Air Quality", env.get("air_quality_index", 42.0), "AQI", "#22c55e"),
        ("⚡ Power", env.get("power_consumption_kw", 128.0), "kW", "#f59e0b"),
    ]

    for i, (title, value, suffix, color) in enumerate(metrics):
        fig.add_trace(go.Indicator(
            mode="number+delta",
            value=value,
            number=dict(suffix=f" {suffix}", font=dict(size=20, color=color)),
            title=dict(text=title, font=dict(size=12, color="#94a3b8")),
            delta=dict(reference=value * 0.98, relative=True, font=dict(size=10)),
        ), row=1, col=i + 1)

    fig.update_layout(**_LAYOUT_TEMPLATE, height=140)
    return fig


def render_sensor_history(history: list[dict], metric_key: str, title: str, unit: str) -> go.Figure:
    """Line chart showing time-series sensor data."""
    if not history:
        fig = go.Figure()
        fig.update_layout(**_LAYOUT_TEMPLATE, height=200, title=title)
        return fig

    ticks = [h.get("tick", i) for i, h in enumerate(history)]
    values = [h.get(metric_key, 0) for h in history]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ticks,
        y=values,
        mode="lines",
        line=dict(color="#8b5cf6", width=2),
        fill="tozeroy",
        fillcolor="rgba(139,92,246,0.1)",
        name=title,
    ))
    fig.update_layout(
        **_LAYOUT_TEMPLATE,
        height=200,
        title=dict(text=f"📈 {title}", font=dict(size=13)),
        xaxis=dict(title="Tick", gridcolor="#334155"),
        yaxis=dict(title=unit, gridcolor="#334155"),
    )
    return fig
