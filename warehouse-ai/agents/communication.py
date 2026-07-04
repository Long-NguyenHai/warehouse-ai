from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable
import uuid


@dataclass(frozen=True)
class AgentMessage:
    sender: str
    recipient: str
    topic: str
    payload: dict[str, Any] = field(default_factory=dict)
    correlation_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class MessageQueue:
    def __init__(self) -> None:
        self._messages: deque[AgentMessage] = deque()

    def send(self, message: AgentMessage) -> None:
        self._messages.append(message)

    def receive(self) -> AgentMessage | None:
        if not self._messages:
            return None
        return self._messages.popleft()

    def drain(self) -> list[AgentMessage]:
        messages: list[AgentMessage] = []
        while message := self.receive():
            messages.append(message)
        return messages


@dataclass(frozen=True)
class TaskItem:
    id: str
    owner: str
    payload: dict[str, Any] = field(default_factory=dict)
    priority: int = 0
    status: str = "pending"


class TaskQueue:
    def __init__(self) -> None:
        self._items: deque[TaskItem] = deque()

    def push(self, task: TaskItem) -> None:
        self._items.append(task)

    def pop(self) -> TaskItem | None:
        if not self._items:
            return None
        return self._items.popleft()

    def requeue(self, task: TaskItem) -> None:
        self._items.appendleft(task)

    def snapshot(self) -> list[TaskItem]:
        return list(self._items)


@dataclass(frozen=True)
class EventRecord:
    name: str
    payload: dict[str, Any] = field(default_factory=dict)


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[EventRecord], None]]] = {}

    def subscribe(self, event_name: str, handler: Callable[[EventRecord], None]) -> None:
        self._subscribers.setdefault(event_name, []).append(handler)

    def publish(self, event_name: str, payload: dict[str, Any] | None = None) -> None:
        event = EventRecord(name=event_name, payload=payload or {})
        for handler in self._subscribers.get(event_name, []):
            handler(event)