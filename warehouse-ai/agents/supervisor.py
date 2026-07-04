from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from .communication import TaskItem


@dataclass(frozen=True)
class AgentHealth:
    name: str
    role: str
    battery: float | None = None
    active_task_id: str | None = None
    failure_count: int = 0
    deadlocked: bool = False
    heartbeat_age_seconds: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SupervisorInput:
    agents: list[AgentHealth]
    failed_tasks: list[TaskItem] = field(default_factory=list)
    pending_tasks: list[TaskItem] = field(default_factory=list)


@dataclass(frozen=True)
class SupervisorAction:
    action: str
    target_agent: str | None = None
    task_id: str | None = None
    reason: str = ""
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SupervisorReport:
    healthy_agents: list[str]
    alerts: list[str]
    actions: list[SupervisorAction]


class SupervisorAgent:
    """Observe the whole multi-agent system and recommend recovery actions."""

    def __init__(self, battery_threshold: float = 20.0, heartbeat_timeout_seconds: float = 30.0) -> None:
        self._battery_threshold = battery_threshold
        self._heartbeat_timeout_seconds = heartbeat_timeout_seconds

    def evaluate(self, payload: SupervisorInput) -> SupervisorReport:
        healthy_agents: list[str] = []
        alerts: list[str] = []
        actions: list[SupervisorAction] = []

        idle_agents = [agent for agent in payload.agents if not agent.active_task_id and not agent.deadlocked]

        for agent in payload.agents:
            if agent.battery is not None and agent.battery < self._battery_threshold:
                alerts.append(f"{agent.name} battery low at {agent.battery:.1f}%")
                actions.append(
                    SupervisorAction(
                        action="reassign_robot",
                        target_agent=agent.name,
                        task_id=agent.active_task_id,
                        reason="battery_low",
                        details={"battery": agent.battery},
                    )
                )
                continue

            if agent.deadlocked:
                alerts.append(f"{agent.name} appears deadlocked")
                actions.append(
                    SupervisorAction(
                        action="retry_task",
                        target_agent=agent.name,
                        task_id=agent.active_task_id,
                        reason="deadlock_detected",
                    )
                )
                if idle_agents:
                    replacement = idle_agents.pop(0)
                    actions.append(
                        SupervisorAction(
                            action="reassign_robot",
                            target_agent=replacement.name,
                            task_id=agent.active_task_id,
                            reason="deadlock_reassignment",
                            details={"from_agent": agent.name},
                        )
                    )
                continue

            if agent.heartbeat_age_seconds is not None and agent.heartbeat_age_seconds > self._heartbeat_timeout_seconds:
                alerts.append(f"{agent.name} missed heartbeat by {agent.heartbeat_age_seconds:.1f}s")
                actions.append(
                    SupervisorAction(
                        action="alert_operator",
                        target_agent=agent.name,
                        reason="heartbeat_timeout",
                        details={"heartbeat_age_seconds": agent.heartbeat_age_seconds},
                    )
                )
                continue

            if agent.failure_count > 0 and agent.active_task_id:
                actions.append(
                    SupervisorAction(
                        action="retry_task",
                        target_agent=agent.name,
                        task_id=agent.active_task_id,
                        reason="recoverable_failure",
                        details={"failure_count": agent.failure_count},
                    )
                )

            healthy_agents.append(agent.name)

        for failed_task in payload.failed_tasks:
            actions.append(
                SupervisorAction(
                    action="retry_task",
                    target_agent=failed_task.owner,
                    task_id=failed_task.id,
                    reason="queue_failure",
                )
            )

        if not payload.agents:
            alerts.append("No agents registered in the system")

        return SupervisorReport(
            healthy_agents=healthy_agents,
            alerts=alerts,
            actions=actions,
        )