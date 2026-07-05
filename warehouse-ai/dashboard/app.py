"""
WarehouseMind Digital Twin — Real-time Dashboard
=================================================
Streamlit-based visualization for the Warehouse AI Digital Twin prototype.

Run with:
    cd warehouse-ai
    streamlit run dashboard/app.py
"""

from __future__ import annotations

import sys
import os
import time

# Ensure project root is on sys.path so local imports work
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
import pandas as pd

from simulator.warehouse_model import WarehouseModel
from simulator.sensor_simulator import SensorSimulator
from dashboard.components.warehouse_map import render_warehouse_map
from dashboard.components.sensor_charts import (
    render_robot_battery_chart,
    render_temperature_gauge,
    render_environment_cards,
    render_sensor_history,
)
from dashboard.components.decision_panel import (
    run_supervisor_evaluation,
    run_navigation,
    format_supervisor_report,
    generate_planner_tasks,
)

# ─── Page Configuration ──────────────────────────────────────────────────────

st.set_page_config(
    page_title="WarehouseMind Digital Twin",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    /* Dark theme enhancements */
    .stApp { background-color: #0f172a; }
    .stSidebar { background-color: #1e293b; }

    /* Metric cards */
    [data-testid="stMetricValue"] { font-size: 1.4rem; }
    [data-testid="stMetricDelta"] { font-size: 0.8rem; }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
    }
    .main-header h1 {
        color: #f1f5f9;
        margin: 0;
        font-size: 1.6rem;
    }
    .main-header p {
        color: #94a3b8;
        margin: 0.3rem 0 0 0;
        font-size: 0.9rem;
    }

    /* Status badge */
    .status-badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .status-online { background: #22c55e20; color: #22c55e; border: 1px solid #22c55e40; }
    .status-warning { background: #f59e0b20; color: #f59e0b; border: 1px solid #f59e0b40; }
    .status-error { background: #ef444420; color: #ef4444; border: 1px solid #ef444440; }

    /* Section headers */
    .section-header {
        color: #e2e8f0;
        font-size: 1.1rem;
        font-weight: 600;
        border-bottom: 2px solid #334155;
        padding-bottom: 0.5rem;
        margin-bottom: 0.8rem;
    }

    /* Event log */
    .event-log {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 0.8rem;
        max-height: 200px;
        overflow-y: auto;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: #94a3b8;
    }

    /* Hide Streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─── Session State Initialization ────────────────────────────────────────────

if "simulator" not in st.session_state:
    st.session_state.simulator = SensorSimulator()
    st.session_state.history = []
    st.session_state.events_log = []
    st.session_state.auto_refresh = True

sim: SensorSimulator = st.session_state.simulator

# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## ⚙️ Controls")

    auto_refresh = st.toggle("🔄 Auto Refresh", value=st.session_state.auto_refresh)
    st.session_state.auto_refresh = auto_refresh

    refresh_rate = st.slider("Refresh interval (sec)", 1, 10, 2)

    if st.button("▶️ Step Simulation", use_container_width=True, type="primary"):
        tick = sim.step()
        st.session_state.history.append({
            "tick": tick.tick,
            "avg_battery": sum(r.battery for r in tick.warehouse.robots) / max(len(tick.warehouse.robots), 1),
            "ambient_temp": tick.warehouse.environment.get("ambient_temperature", 24),
            "power_kw": tick.warehouse.environment.get("power_consumption_kw", 128),
        })
        st.session_state.events_log.extend(tick.events)

    st.divider()
    st.markdown("## 📊 Status")
    st.metric("Simulation Tick", sim.tick_count)
    st.metric("Active Robots", len(sim.warehouse.robots))
    st.metric("Orders", len(sim.warehouse.orders))
    st.metric("Shelves", len(sim.warehouse.shelves))

    st.divider()
    st.markdown("## 🧭 Navigation Test")
    nav_start_x = st.number_input("Start X", 0.0, 30.0, 3.0, step=1.0)
    nav_start_y = st.number_input("Start Y", 0.0, 20.0, 10.0, step=1.0)
    nav_goal_x = st.number_input("Goal X", 0.0, 30.0, 27.0, step=1.0)
    nav_goal_y = st.number_input("Goal Y", 0.0, 20.0, 10.0, step=1.0)

    st.divider()
    st.markdown(
        '<p style="color:#64748b;font-size:0.75rem;text-align:center;">'
        'WarehouseMind Digital Twin v1.0<br>'
        'Homework Assignment 1 — Digital Twin Prototype<br>'
        'Platform: NVIDIA Isaac Sim (bridge layer) + Streamlit'
        '</p>',
        unsafe_allow_html=True,
    )


# ─── Main Content ────────────────────────────────────────────────────────────

# Header
st.markdown(
    '<div class="main-header">'
    '<h1>🏭 WarehouseMind — Digital Twin Dashboard</h1>'
    '<p>Real-time warehouse monitoring • AI-powered decision making • Sensor telemetry</p>'
    '</div>',
    unsafe_allow_html=True,
)

# Run a simulation step for data
if sim.tick_count == 0 or auto_refresh:
    tick = sim.step()
    st.session_state.history.append({
        "tick": tick.tick,
        "avg_battery": sum(r.battery for r in tick.warehouse.robots) / max(len(tick.warehouse.robots), 1),
        "ambient_temp": tick.warehouse.environment.get("ambient_temperature", 24),
        "power_kw": tick.warehouse.environment.get("power_consumption_kw", 128),
    })
    st.session_state.events_log.extend(tick.events)
    # Keep only last 100 history points
    st.session_state.history = st.session_state.history[-100:]
    st.session_state.events_log = st.session_state.events_log[-50:]

warehouse = sim.warehouse

# ─── Row 1: Environment Overview ─────────────────────────────────────────────

st.markdown('<div class="section-header">📡 Environment Sensors</div>', unsafe_allow_html=True)
st.plotly_chart(render_environment_cards(warehouse), use_container_width=True, key="env_cards")

# ─── Row 2: Warehouse Map + Robot Status ─────────────────────────────────────

col_map, col_status = st.columns([3, 2])

with col_map:
    st.markdown('<div class="section-header">🗺️ Warehouse Floor Plan</div>', unsafe_allow_html=True)

    # Run navigation
    nav_plan = run_navigation(
        (nav_start_x, nav_start_y),
        (nav_goal_x, nav_goal_y),
        warehouse,
    )
    path_points = nav_plan.waypoints if nav_plan.path_found else None

    fig_map = render_warehouse_map(warehouse, path_points=path_points)
    st.pyplot(fig_map, use_container_width=True)

    if nav_plan.path_found:
        st.success(f"✅ Path found: {len(nav_plan.waypoints)} waypoints via {nav_plan.algorithm}")
    else:
        st.error("❌ No path found between start and goal")

with col_status:
    st.markdown('<div class="section-header">🤖 Robot Status</div>', unsafe_allow_html=True)

    for robot in warehouse.robots:
        status_class = "status-online" if robot.status in ("idle", "moving") else "status-warning" if robot.status == "charging" else "status-error"
        st.markdown(
            f'<div style="background:#1e293b;border:1px solid #334155;border-radius:8px;padding:0.8rem;margin-bottom:0.5rem;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<strong style="color:#f1f5f9;">{robot.name}</strong>'
            f'<span class="status-badge {status_class}">{robot.status.upper()}</span>'
            f'</div>'
            f'<div style="color:#94a3b8;font-size:0.8rem;margin-top:0.4rem;">'
            f'📍 ({robot.position.x:.1f}, {robot.position.y:.1f}) • '
            f'🔋 {robot.battery:.1f}% • '
            f'🌡️ {robot.temperature:.1f}°C • '
            f'🏃 {robot.speed:.1f} m/s'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-header" style="margin-top:1rem;">📋 Order Queue</div>', unsafe_allow_html=True)
    for order in warehouse.orders:
        emoji = "✅" if order.status == "completed" else "🔄" if order.status == "in_progress" else "⏳"
        items_str = ", ".join(f"{i.sku}×{i.quantity}" for i in order.items)
        st.markdown(
            f'<div style="background:#1e293b;border:1px solid #334155;border-radius:6px;padding:0.6rem;margin-bottom:0.3rem;">'
            f'<span style="color:#f1f5f9;">{emoji} <strong>{order.id}</strong></span> '
            f'<span style="color:#64748b;font-size:0.8rem;">({items_str})</span>'
            f'</div>',
            unsafe_allow_html=True,
        )


# ─── Row 3: Charts ───────────────────────────────────────────────────────────

st.markdown('<div class="section-header">📊 Telemetry</div>', unsafe_allow_html=True)

col_battery, col_temp = st.columns(2)

with col_battery:
    st.plotly_chart(render_robot_battery_chart(warehouse), use_container_width=True, key="battery_chart")

with col_temp:
    st.plotly_chart(render_temperature_gauge(warehouse), use_container_width=True, key="temp_gauge")

# Time-series history
col_hist1, col_hist2 = st.columns(2)

with col_hist1:
    st.plotly_chart(
        render_sensor_history(st.session_state.history, "avg_battery", "Avg Battery Over Time", "%"),
        use_container_width=True, key="battery_hist",
    )

with col_hist2:
    st.plotly_chart(
        render_sensor_history(st.session_state.history, "power_kw", "Power Consumption", "kW"),
        use_container_width=True, key="power_hist",
    )


# ─── Row 4: AI Decision Panel ────────────────────────────────────────────────

st.markdown('<div class="section-header">🧠 AI Decision Engine</div>', unsafe_allow_html=True)

col_tasks, col_supervisor = st.columns(2)

with col_tasks:
    st.markdown("#### 📋 Planner Tasks")
    tasks = generate_planner_tasks(warehouse)
    if tasks:
        df_tasks = pd.DataFrame(tasks)
        st.dataframe(
            df_tasks,
            column_config={
                "id": "Task ID",
                "action": "Action",
                "target": "Target",
                "order": "Order",
                "priority": st.column_config.NumberColumn("Priority", format="%d"),
                "status": "Status",
            },
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No pending tasks — all orders completed! 🎉")

with col_supervisor:
    st.markdown("#### 🔍 Supervisor Report")
    report = run_supervisor_evaluation(warehouse)
    formatted = format_supervisor_report(report)

    if formatted["alerts"]:
        for alert in formatted["alerts"]:
            st.warning(f"⚠️ {alert}")
    else:
        st.success("✅ All systems healthy — no alerts")

    if formatted["actions"]:
        st.markdown("**Recovery Actions:**")
        df_actions = pd.DataFrame(formatted["actions"])
        st.dataframe(
            df_actions,
            column_config={
                "action": "Action",
                "target": "Target Agent",
                "task": "Task ID",
                "reason": "Reason",
            },
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("**Healthy Agents:**")
    for agent in formatted["healthy_agents"]:
        st.markdown(f"🟢 `{agent}`")


# ─── Row 5: Event Log ────────────────────────────────────────────────────────

st.markdown('<div class="section-header">📝 Event Log</div>', unsafe_allow_html=True)

events = st.session_state.events_log
if events:
    log_html = "<br>".join(f"[tick {sim.tick_count}] {e}" for e in reversed(events[-20:]))
    st.markdown(f'<div class="event-log">{log_html}</div>', unsafe_allow_html=True)
else:
    st.markdown(
        '<div class="event-log">No events yet — click "Step Simulation" or enable auto-refresh.</div>',
        unsafe_allow_html=True,
    )

# ─── Auto-refresh ────────────────────────────────────────────────────────────

if auto_refresh:
    time.sleep(refresh_rate)
    st.rerun()
