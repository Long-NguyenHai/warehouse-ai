from __future__ import annotations

from dataclasses import dataclass, field

from .communication import EventBus, MessageQueue, TaskQueue
from .supervisor import SupervisorAgent, SupervisorInput, SupervisorReport


@dataclass
class MultiAgentSystem:
    supervisor: SupervisorAgent = field(default_factory=SupervisorAgent)
    message_queue: MessageQueue = field(default_factory=MessageQueue)
    task_queue: TaskQueue = field(default_factory=TaskQueue)
    event_bus: EventBus = field(default_factory=EventBus)

    def evaluate(self, payload: SupervisorInput) -> SupervisorReport:
        report = self.supervisor.evaluate(payload)
        self.event_bus.publish(
            "supervisor.report.generated",
            {
                "healthy_agents": report.healthy_agents,
                "alerts": report.alerts,
                "actions": [action.__dict__ for action in report.actions],
            },
        )
        return report