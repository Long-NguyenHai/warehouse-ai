"""Workflow status panel for the warehouse robot simulation."""

from __future__ import annotations

from simulator.robot_workflow import RobotPhase, WorkflowState


_PHASE_LABELS: list[tuple[RobotPhase, str]] = [
    (RobotPhase.RECEIVE_ORDER, "Receive Order"),
    (RobotPhase.CONFIRM_ITEM, "Confirm Item"),
    (RobotPhase.FIND_LOCATION, "Find Location"),
    (RobotPhase.PICK, "Pick"),
    (RobotPhase.PACK, "Pack"),
    (RobotPhase.LABEL, "Label"),
    (RobotPhase.MOVE_TO_SHIPPING, "Move to Shipping"),
]


def render_workflow_panel(state: WorkflowState, battery: float) -> str:
    """Render a compact workflow summary card."""
    progress_pct = max(0.0, min(state.progress * 100.0, 100.0))
    phase_pct = max(0.0, min(state.phase_progress * 100.0, 100.0))
    steps_html = []
    completed = set(state.completed_phases)
    for phase, label in _PHASE_LABELS:
        if phase in completed:
            badge = "✅"
            accent = "#22c55e"
        elif phase is state.phase:
            badge = "🔄"
            accent = "#f59e0b"
        else:
            badge = "⬜"
            accent = "#94a3b8"
        steps_html.append(
            f'<div style="display:flex;justify-content:space-between;align-items:center;'
            f'padding:0.45rem 0.25rem;border-bottom:1px solid rgba(148,163,184,0.12);">'
            f'<span style="color:{accent};font-weight:600;">{badge} {label}</span>'
            f'<span style="color:#cbd5e1;font-size:0.8rem;">{phase.value}</span>'
            f'</div>'
        )

    target = state.target_position
    position = state.position
    order = state.order
    return (
        '<div style="background:linear-gradient(180deg, rgba(15,23,42,0.98), rgba(15,23,42,0.92));'
        'border:1px solid rgba(51,65,85,0.9);border-radius:18px;padding:1rem 1rem 0.85rem 1rem;'
        'box-shadow:0 24px 70px rgba(2,6,23,0.35);">'
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.6rem;">'
        '<div>'
        '<div style="color:#f8fafc;font-size:1.02rem;font-weight:800;">Workflow Panel</div>'
        f'<div style="color:#94a3b8;font-size:0.82rem;">Order {order.order_id} • SKU {order.sku} × {order.quantity}</div>'
        '</div>'
        f'<div style="color:#e2e8f0;font-size:0.82rem;font-weight:700;">{state.phase.value.replace("_", " ").title()}</div>'
        '</div>'
        f'<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0.65rem;margin-bottom:0.75rem;">'
        f'<div style="background:rgba(30,41,59,0.9);border:1px solid rgba(51,65,85,0.7);border-radius:14px;padding:0.7rem;">'
        f'<div style="color:#94a3b8;font-size:0.75rem;">Battery</div>'
        f'<div style="color:#f8fafc;font-size:1.3rem;font-weight:800;">{battery:.1f}%</div>'
        '</div>'
        f'<div style="background:rgba(30,41,59,0.9);border:1px solid rgba(51,65,85,0.7);border-radius:14px;padding:0.7rem;">'
        f'<div style="color:#94a3b8;font-size:0.75rem;">Progress</div>'
        f'<div style="color:#f8fafc;font-size:1.3rem;font-weight:800;">{progress_pct:.0f}%</div>'
        '</div>'
        f'<div style="background:rgba(30,41,59,0.9);border:1px solid rgba(51,65,85,0.7);border-radius:14px;padding:0.7rem;">'
        f'<div style="color:#94a3b8;font-size:0.75rem;">Phase</div>'
        f'<div style="color:#f8fafc;font-size:1.3rem;font-weight:800;">{phase_pct:.0f}%</div>'
        '</div>'
        '</div>'
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:0.65rem;margin-bottom:0.75rem;">'
        f'<div style="background:rgba(30,41,59,0.9);border:1px solid rgba(51,65,85,0.7);border-radius:14px;padding:0.7rem;">'
        f'<div style="color:#94a3b8;font-size:0.75rem;">Position</div>'
        f'<div style="color:#f8fafc;font-size:0.9rem;font-weight:700;">({position[0]:.1f}, {position[1]:.1f}, {position[2]:.1f})</div>'
        '</div>'
        f'<div style="background:rgba(30,41,59,0.9);border:1px solid rgba(51,65,85,0.7);border-radius:14px;padding:0.7rem;">'
        f'<div style="color:#94a3b8;font-size:0.75rem;">Target</div>'
        f'<div style="color:#f8fafc;font-size:0.9rem;font-weight:700;">({target[0]:.1f}, {target[1]:.1f}, {target[2]:.1f})</div>'
        '</div>'
        '</div>'
        '<div style="margin-bottom:0.6rem;">'
        f'<div style="height:10px;border-radius:999px;background:rgba(51,65,85,0.85);overflow:hidden;">'
        f'<div style="height:100%;width:{progress_pct:.1f}%;background:linear-gradient(90deg, #22c55e, #38bdf8);border-radius:999px;"></div>'
        '</div>'
        '</div>'
        '<div style="margin-bottom:0.5rem;">'
        f'<div style="height:8px;border-radius:999px;background:rgba(51,65,85,0.85);overflow:hidden;">'
        f'<div style="height:100%;width:{phase_pct:.1f}%;background:linear-gradient(90deg, #f59e0b, #fb7185);border-radius:999px;"></div>'
        '</div>'
        '</div>'
        '<div style="color:#e2e8f0;font-size:0.82rem;font-weight:700;margin:0.5rem 0 0.25rem 0;">Workflow Steps</div>'
        f'{"".join(steps_html)}'
        '</div>'
    )