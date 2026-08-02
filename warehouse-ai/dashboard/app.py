"""Standalone warehouse workflow dashboard with synchronized 2D and 3D views."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dataclasses import replace
from dashboard.components.decision_panel import render_event_timeline
from dashboard.components.warehouse_3d import render_warehouse_3d
from dashboard.components.warehouse_map import render_warehouse_map
from dashboard.components.workflow_panel import render_workflow_panel
from simulator.robot_workflow import RobotPhase, SimulationEngine, WorkflowOrder, WorkflowState, ZONE_POSITIONS
from simulator.scene_config import WarehouseSceneConfig, load_scene_config


SCENE_PATH = PROJECT_ROOT / "scenes" / "warehouse_scene.json"


st.set_page_config(
    page_title="WarehouseMind — Workflow Monitor",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .stApp {
        background:
            radial-gradient(circle at top left, rgba(14, 165, 233, 0.15), transparent 28%),
            radial-gradient(circle at top right, rgba(244, 114, 182, 0.12), transparent 22%),
            linear-gradient(180deg, #020617 0%, #0f172a 38%, #111827 100%);
        color: #e2e8f0;
    }
    .main-title {
        padding: 1.1rem 1.2rem;
        border: 1px solid rgba(51, 65, 85, 0.95);
        border-radius: 22px;
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.94), rgba(2, 6, 23, 0.82));
        box-shadow: 0 24px 90px rgba(2, 6, 23, 0.28);
        margin-bottom: 1rem;
    }
    .main-title h1 {
        margin: 0;
        font-size: 1.8rem;
        color: #f8fafc;
    }
    .main-title p {
        margin: 0.35rem 0 0 0;
        color: #94a3b8;
        font-size: 0.94rem;
    }
    .panel-shell {
        border: 1px solid rgba(51, 65, 85, 0.85);
        border-radius: 18px;
        background: rgba(15, 23, 42, 0.72);
        padding: 0.75rem;
        box-shadow: 0 18px 70px rgba(2, 6, 23, 0.22);
    }
    .metric-shell {
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid rgba(51, 65, 85, 0.75);
        border-radius: 16px;
        padding: 0.8rem 0.95rem;
    }
    .timeline-shell {
        background: rgba(15, 23, 42, 0.9);
        border: 1px solid rgba(51, 65, 85, 0.75);
        border-radius: 18px;
        padding: 0.85rem;
    }
    .stSidebar {
        background: linear-gradient(180deg, #0f172a 0%, #111827 100%);
    }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def _load_scene(path: Path) -> WarehouseSceneConfig:
    return load_scene_config(path)


def _phase_title(phase: RobotPhase | str) -> str:
    value = phase.value if isinstance(phase, RobotPhase) else phase
    return value.replace("_", " ").title()


def _order_for_shelf(scene: WarehouseSceneConfig, shelf_id: str, order_id: str, sku: str, quantity: int) -> WorkflowOrder:
    shelf = next((item for item in scene.shelves if item.id == shelf_id), scene.shelves[0])
    return WorkflowOrder(
        order_id=order_id,
        sku=sku,
        quantity=quantity,
        item_position=(shelf.position[0], shelf.position[1], shelf.position[2]),
    )


def _reset_runtime(scene: WarehouseSceneConfig) -> None:
    st.session_state.engine = SimulationEngine(
        order=_order_for_shelf(
            scene,
            st.session_state.selected_shelf,
            st.session_state.order_id,
            st.session_state.sku,
            int(st.session_state.quantity),
        ),
        movement_speed=float(st.session_state.movement_speed),
        phase_duration=float(st.session_state.phase_duration),
    )
    st.session_state.battery = 100.0
    st.session_state.trail_2d = []
    st.session_state.trail_3d = []
    st.session_state.events = [f"Workflow reset to {_phase_title(st.session_state.engine.state.phase)}."]
    st.session_state.last_position = st.session_state.engine.state.position
    st.session_state.cycle_time = 0.0
    st.session_state.find_location_duration = 0.0
    st.session_state.active_alerts = []
    st.session_state.alert_history = []


def _ensure_session_state(scene: WarehouseSceneConfig) -> None:
    if "engine" not in st.session_state:
        st.session_state.order_id = "ORD-001"
        st.session_state.sku = "BOX-A1"
        st.session_state.quantity = 1
        st.session_state.selected_shelf = scene.shelves[2].id if len(scene.shelves) >= 3 else scene.shelves[0].id
        st.session_state.movement_speed = 2.6
        st.session_state.phase_duration = 0.9
        st.session_state.playing = True
        st.session_state.loop_workflow = False
        st.session_state.auto_refresh_seconds = 1.0
        st.session_state.battery = 100.0
        st.session_state.events = ["Simulation started in standalone mode."]
        st.session_state.trail_2d = []
        st.session_state.trail_3d = []
        st.session_state.cycle_time = 0.0
        st.session_state.find_location_duration = 0.0
        st.session_state.active_alerts = []
        st.session_state.alert_history = []
        st.session_state.force_stuck = False
        st.session_state.engine = SimulationEngine(
            order=_order_for_shelf(
                scene,
                st.session_state.selected_shelf,
                st.session_state.order_id,
                st.session_state.sku,
                int(st.session_state.quantity),
            ),
            movement_speed=float(st.session_state.movement_speed),
            phase_duration=float(st.session_state.phase_duration),
        )
        st.session_state.last_position = st.session_state.engine.state.position


def _advance_simulation() -> WorkflowState:
    engine: SimulationEngine = st.session_state.engine
    
    # Sync settings dynamically
    engine._movement_speed = float(st.session_state.movement_speed)
    if st.session_state.get("force_stuck", False) and engine.state.phase == RobotPhase.FIND_LOCATION:
        engine._phase_duration = 99999.0
    else:
        engine._phase_duration = float(st.session_state.phase_duration)

    previous_state = engine.state
    state = engine.tick(1.0)
    
    st.session_state.cycle_time += 1.0

    if state.phase != previous_state.phase:
        st.session_state.events.append(
            f"Phase change: {_phase_title(previous_state.phase)} → {_phase_title(state.phase)}"
        )

    previous_position = st.session_state.last_position
    current_position = state.position
    distance = math.dist(previous_position, current_position)
    drain = 0.08 + distance * 0.9 + state.phase_progress * 0.05
    st.session_state.battery = max(5.0, round(st.session_state.battery - drain, 2))

    st.session_state.trail_2d.append((current_position[0], current_position[1]))
    st.session_state.trail_3d.append(current_position)
    st.session_state.trail_2d = st.session_state.trail_2d[-250:]
    st.session_state.trail_3d = st.session_state.trail_3d[-50:]
    st.session_state.last_position = current_position

    if state.cycle_complete and not any("Workflow complete" in event for event in st.session_state.events):
        st.session_state.events.append("Workflow complete: robot reached the shipping zone.")

    # Update find location duration
    if state.phase == RobotPhase.FIND_LOCATION:
        st.session_state.find_location_duration += 1.0
    else:
        st.session_state.find_location_duration = 0.0

    # Rule 1 & Rule 2 & Decision Logic
    battery_level = st.session_state.battery
    active_alerts = []

    # Rule 1 (Red Alert - Critical): Battery_Level < 15%
    if battery_level < 15.0:
        alert_msg = f"CRITICAL: Battery level is extremely low ({battery_level:.1f}%)!"
        active_alerts.append({"level": "critical", "message": alert_msg})
        if not any(alert_msg in log for log in st.session_state.alert_history):
            st.session_state.alert_history.append(f"🔴 [{st.session_state.cycle_time:.0f}s] {alert_msg}")

        # Decision Logic: Force phase to RETURN_TO_CHARGING
        if state.phase != RobotPhase.RETURN_TO_CHARGING and not state.cycle_complete:
            engine._state = replace(
                engine._state,
                phase=RobotPhase.RETURN_TO_CHARGING,
                target_position=ZONE_POSITIONS[RobotPhase.RETURN_TO_CHARGING],
                progress=0.0,
                phase_progress=0.0,
            )
            state = engine._state
            st.session_state.events.append("Decision Logic: Forcing phase to RETURN_TO_CHARGING due to low battery (<15%).")

    # Rule 2 (Yellow Alert - Warning): Find Location > 5 seconds
    if state.phase == RobotPhase.FIND_LOCATION and st.session_state.find_location_duration > 5.0:
        alert_msg = f"WARNING: Robot stuck in 'Find Location' phase for {st.session_state.find_location_duration:.0f}s. Check path/obstacles!"
        active_alerts.append({"level": "warning", "message": alert_msg})
        if not any(alert_msg in log for log in st.session_state.alert_history):
            st.session_state.alert_history.append(f"⚠️ [{st.session_state.cycle_time:.0f}s] {alert_msg}")

    # Bonus: Battery Level < 10% -> Pause simulation
    if battery_level < 10.0:
        if st.session_state.playing:
            st.session_state.playing = False
            pause_msg = f"BONUS: Battery critical ({battery_level:.1f}% < 10%). Pausing simulation automatically!"
            st.session_state.alert_history.append(f"🛑 [{st.session_state.cycle_time:.0f}s] {pause_msg}")
            st.session_state.events.append(pause_msg)

    st.session_state.active_alerts = active_alerts

    return state


def _sidebar(scene: WarehouseSceneConfig) -> None:
    with st.sidebar:
        st.markdown("## Controls")
        st.toggle("Auto play", key="playing")
        st.toggle("Loop workflow", key="loop_workflow")
        st.slider("Refresh interval (sec)", 0.2, 2.5, key="auto_refresh_seconds", step=0.1)
        st.slider("Movement speed", 1.0, 6.0, key="movement_speed", step=0.1)
        st.slider("Phase duration (sec)", 0.4, 2.5, key="phase_duration", step=0.1)
        st.selectbox("Item shelf", [shelf.id for shelf in scene.shelves], key="selected_shelf")
        st.text_input("Order ID", key="order_id")
        st.text_input("SKU", key="sku")
        st.number_input("Quantity", min_value=1, max_value=99, step=1, key="quantity")

        if st.button("Restart workflow", width="stretch", type="primary"):
            _reset_runtime(scene)
            st.rerun()

        if st.button("Step once", width="stretch"):
            st.session_state.playing = False
            _advance_simulation()
            st.rerun()

        if st.button("Reset view", width="stretch"):
            _reset_runtime(scene)
            st.rerun()

        st.divider()
        st.markdown("## ⚙️ Homework 2 Simulation")
        st.slider("Simulate Battery Level (%)", 0.0, 100.0, key="battery", step=1.0)
        st.toggle("Force stuck in Find Location", key="force_stuck")

        st.divider()
        st.caption("Standalone mode only. No Isaac Sim required.")


def _render_runtime(scene: WarehouseSceneConfig) -> None:
    state = st.session_state.engine.state
    if st.session_state.playing and not state.cycle_complete:
        state = _advance_simulation()
    elif state.cycle_complete and st.session_state.loop_workflow and st.session_state.playing:
        _reset_runtime(scene)
        state = _advance_simulation()

    # Rule checks on render (so it updates in real time on manual slider adjustments)
    battery_level = st.session_state.battery
    active_alerts = []

    # Rule 1
    if battery_level < 15.0:
        alert_msg = f"CRITICAL: Battery level is extremely low ({battery_level:.1f}%)!"
        active_alerts.append({"level": "critical", "message": alert_msg})
        if not any(alert_msg in log for log in st.session_state.alert_history):
            st.session_state.alert_history.append(f"🔴 [{st.session_state.cycle_time:.0f}s] {alert_msg}")

        # Decision Logic: Force current Phase to RETURN_TO_CHARGING
        if state.phase != RobotPhase.RETURN_TO_CHARGING and not state.cycle_complete:
            st.session_state.engine._state = replace(
                st.session_state.engine._state,
                phase=RobotPhase.RETURN_TO_CHARGING,
                target_position=ZONE_POSITIONS[RobotPhase.RETURN_TO_CHARGING],
                progress=0.0,
                phase_progress=0.0,
            )
            state = st.session_state.engine._state
            st.session_state.events.append("Decision Logic: Forcing phase to RETURN_TO_CHARGING due to low battery (<15%).")

    # Rule 2
    if state.phase == RobotPhase.FIND_LOCATION and st.session_state.find_location_duration > 5.0:
        alert_msg = f"WARNING: Robot stuck in 'Find Location' phase for {st.session_state.find_location_duration:.0f}s. Check path/obstacles!"
        active_alerts.append({"level": "warning", "message": alert_msg})
        if not any(alert_msg in log for log in st.session_state.alert_history):
            st.session_state.alert_history.append(f"⚠️ [{st.session_state.cycle_time:.0f}s] {alert_msg}")

    # Bonus: Battery Level < 10%
    if battery_level < 10.0:
        if st.session_state.playing:
            st.session_state.playing = False
            pause_msg = f"BONUS: Battery critical ({battery_level:.1f}% < 10%). Pausing simulation automatically!"
            st.session_state.alert_history.append(f"🛑 [{st.session_state.cycle_time:.0f}s] {pause_msg}")
            st.session_state.events.append(pause_msg)

    st.session_state.active_alerts = active_alerts

    # Set custom robot color for 2D/3D plots
    if battery_level < 10.0:
        robot_color = "#ef4444"  # Red
    elif battery_level < 15.0:
        robot_color = "#eab308"  # Yellow/Orange
    else:
        robot_color = "#38bdf8"  # Blue (normal)

    # Calculate Robot Health Score (Bonus scoring/ranking system)
    health_score = 100
    if battery_level < 15.0:
        health_score -= 50
    elif battery_level < 20.0:
        health_score -= 20
        
    if state.phase == RobotPhase.FIND_LOCATION and st.session_state.find_location_duration > 5.0:
        health_score -= 30
    elif st.session_state.find_location_duration > 0.0:
        health_score -= int(min(st.session_state.find_location_duration * 4, 25))
        
    health_score = max(5, health_score)

    if health_score >= 80:
        score_color = "#22c55e" # Green
    elif health_score >= 50:
        score_color = "#eab308" # Yellow
    else:
        score_color = "#ef4444" # Red

    st.markdown(
        """
        <div class="main-title">
            <h1>WarehouseMind — 2D / 3D Robot Workflow Monitor</h1>
            <p>Standalone warehouse simulation with a synchronized floor plan, 3D room, workflow tracker, and event timeline.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Display Active Alerts (Part B requirement)
    if active_alerts:
        for alert in active_alerts:
            if alert["level"] == "critical":
                st.error(f"🚨 {alert['message']}")
            else:
                st.warning(f"⚠️ {alert['message']}")

    # Metrics Layout (Part A requirement: Battery_Level, Phase_Progress, Cycle_Time + Health Index)
    metric_cols = st.columns(6)
    metric_cols[0].markdown(
        f'<div class="metric-shell"><div style="color:#94a3b8;font-size:0.78rem;">Phase</div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{_phase_title(state.phase)}</div></div>',
        unsafe_allow_html=True,
    )
    metric_cols[1].markdown(
        f'<div class="metric-shell"><div style="color:#94a3b8;font-size:0.78rem;">Phase Progress</div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{state.phase_progress * 100.0:.0f}%</div></div>',
        unsafe_allow_html=True,
    )
    metric_cols[2].markdown(
        f'<div class="metric-shell"><div style="color:#94a3b8;font-size:0.78rem;">Total Progress</div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{state.progress * 100.0:.0f}%</div></div>',
        unsafe_allow_html=True,
    )
    metric_cols[3].markdown(
        f'<div class="metric-shell"><div style="color:#94a3b8;font-size:0.78rem;">Battery Level</div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{st.session_state.battery:.1f}%</div></div>',
        unsafe_allow_html=True,
    )
    metric_cols[4].markdown(
        f'<div class="metric-shell"><div style="color:#94a3b8;font-size:0.78rem;">Health Index</div><div style="font-size:1.25rem;font-weight:800;color:{score_color};">{health_score} / 100</div></div>',
        unsafe_allow_html=True,
    )
    metric_cols[5].markdown(
        f'<div class="metric-shell"><div style="color:#94a3b8;font-size:0.78rem;">Cycle Time</div><div style="font-size:1.25rem;font-weight:800;color:#f8fafc;">{st.session_state.cycle_time:.0f}s ({"Done" if state.cycle_complete else "Running"})</div></div>',
        unsafe_allow_html=True,
    )

    top_left, top_right = st.columns(2, gap="large")
    with top_left:
        st.markdown('<div class="panel-shell">', unsafe_allow_html=True)
        st.plotly_chart(
            render_warehouse_map(scene, state, trail=st.session_state.trail_2d, robot_color=robot_color),
            width="stretch",
            config={"displayModeBar": False},
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with top_right:
        st.markdown('<div class="panel-shell">', unsafe_allow_html=True)
        st.plotly_chart(
            render_warehouse_3d(scene, state, trail=st.session_state.trail_3d, robot_color=robot_color),
            use_container_width=True,
            theme=None,
            config={"displayModeBar": False},
        )
        st.markdown("</div>", unsafe_allow_html=True)

    bottom_left, bottom_right = st.columns([1.05, 0.95], gap="large")
    with bottom_left:
        st.markdown(render_workflow_panel(state, st.session_state.battery), unsafe_allow_html=True)
    with bottom_right:
        st.markdown(
            '<div class="timeline-shell"><div style="color:#f8fafc;font-weight:800;font-size:1rem;margin-bottom:0.45rem;">Event Timeline</div>'
            f'{render_event_timeline(st.session_state.events[-12:])}</div>',
            unsafe_allow_html=True,
        )
        st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
        
        # Display Alert History (Part B requirement: "lưu vết" các alert)
        alert_history = st.session_state.get("alert_history", [])
        alert_history_html = "".join(f"<div style='margin-bottom:0.35rem;font-size:0.88rem;color:#f8fafc;'>{item}</div>" for item in reversed(alert_history[-10:]))
        if not alert_history_html:
            alert_history_html = "<div style='color:#64748b;font-size:0.88rem;'>No alerts recorded.</div>"
            
        st.markdown(
            f'<div class="timeline-shell"><div style="color:#f8fafc;font-weight:800;font-size:1rem;margin-bottom:0.45rem;">⚠️ Alert History Log</div>'
            f'<div style="max-height:160px;overflow-y:auto;line-height:1.4;">{alert_history_html}</div></div>',
            unsafe_allow_html=True,
        )



def main() -> None:
    scene = _load_scene(SCENE_PATH)
    _ensure_session_state(scene)
    _sidebar(scene)

    runtime_view = st.fragment(_render_runtime, run_every=float(st.session_state.auto_refresh_seconds))
    runtime_view(scene)


if __name__ == "__main__":
    main()
