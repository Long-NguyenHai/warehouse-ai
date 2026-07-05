"""AI Decision panel component — shows planner tasks and supervisor alerts."""

from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from simulator.warehouse_model import WarehouseModel

# Import the existing agents
from agents.navigation import NavigationAgent, NavigationRequest, NavigationPlan
from agents.supervisor import AgentHealth, SupervisorAgent, SupervisorInput, SupervisorReport


def run_supervisor_evaluation(warehouse: WarehouseModel) -> SupervisorReport:
    """Run the SupervisorAgent on current warehouse state and return the report."""
    supervisor = SupervisorAgent(battery_threshold=20.0, heartbeat_timeout_seconds=30.0)

    agent_healths = []
    for robot in warehouse.robots:
        agent_healths.append(
            AgentHealth(
                name=robot.id,
                role="robot",
                battery=robot.battery,
                active_task_id=robot.current_task,
                deadlocked=(robot.status == "error"),
            )
        )

    report = supervisor.evaluate(SupervisorInput(agents=agent_healths))
    return report


def run_navigation(start: tuple[float, float], goal: tuple[float, float],
                   warehouse: WarehouseModel) -> NavigationPlan:
    """Run A* navigation from start to goal avoiding shelves."""
    nav = NavigationAgent()

    obstacles: list[tuple[float, float]] = []
    for shelf in warehouse.shelves:
        obstacles.append((shelf.position.x, shelf.position.y))

    request = NavigationRequest(
        start=start,
        goal=goal,
        obstacles=obstacles,
        grid_resolution=1.0,
        max_grid_size=max(int(warehouse.floor_width), int(warehouse.floor_length)),
    )
    return nav.plan(request)


def format_supervisor_report(report: SupervisorReport) -> dict:
    """Format the supervisor report for display in the dashboard."""
    return {
        "healthy_agents": report.healthy_agents,
        "alerts": report.alerts,
        "actions": [
            {
                "action": a.action,
                "target": a.target_agent or "—",
                "task": a.task_id or "—",
                "reason": a.reason,
            }
            for a in report.actions
        ],
    }


def generate_planner_tasks(warehouse: WarehouseModel) -> list[dict]:
    """Generate deterministic planner tasks based on current warehouse state.

    This uses a local fallback instead of calling the LLM, so the demo
    runs without any API keys configured.
    """
    tasks: list[dict] = []
    task_id = 1

    for order in warehouse.orders:
        if order.status == "pending":
            for item in order.items:
                tasks.append({
                    "id": f"task-{task_id:03d}",
                    "action": "pick_item",
                    "target": f"{item.sku} × {item.quantity} from {item.location}",
                    "order": order.id,
                    "priority": order.priority,
                    "status": "⏳ Queued",
                })
                task_id += 1

        elif order.status == "in_progress":
            for item in order.items:
                tasks.append({
                    "id": f"task-{task_id:03d}",
                    "action": "deliver_item",
                    "target": f"{item.sku} × {item.quantity}",
                    "order": order.id,
                    "priority": order.priority,
                    "status": "🔄 In Progress",
                })
                task_id += 1

    # Add maintenance tasks for low-battery robots
    for robot in warehouse.robots:
        if robot.battery < 30:
            tasks.append({
                "id": f"task-{task_id:03d}",
                "action": "charge_robot",
                "target": robot.name,
                "order": "MAINTENANCE",
                "priority": 0,
                "status": "🔋 Charging",
            })
            task_id += 1

    return tasks


def render_event_timeline(events: list[str]) -> str:
    """Render a compact event timeline for the workflow monitor."""
    if not events:
        return (
            '<div style="color:#94a3b8;font-size:0.9rem;padding:0.65rem 0.25rem;">'
            "No workflow events yet."
            "</div>"
        )

    items = []
    for index, event in enumerate(reversed(events[-12:]), start=1):
        items.append(
            f'<div style="display:flex;gap:0.65rem;align-items:flex-start;'
            f'padding:0.45rem 0;border-bottom:1px solid rgba(51,65,85,0.35);">'
            f'<div style="width:22px;height:22px;border-radius:999px;background:rgba(56,189,248,0.16);'
            f'color:#38bdf8;display:flex;align-items:center;justify-content:center;font-size:0.72rem;font-weight:800;">{index}</div>'
            f'<div style="color:#e2e8f0;font-size:0.88rem;line-height:1.35;">{event}</div>'
            f'</div>'
        )

    return (
        '<div style="display:flex;flex-direction:column;gap:0.1rem;">'
        + "".join(items)
        + "</div>"
    )
