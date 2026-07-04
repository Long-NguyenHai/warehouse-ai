from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping
import json

from backend.llm import BaseLLM, LLMError, LLMRequest
from config.settings import AppSettings


@dataclass(frozen=True)
class PlannerInput:
    order: Mapping[str, Any]
    inventory: Mapping[str, Any]
    robot_status: Mapping[str, Any]
    warehouse_layout: Mapping[str, Any]


@dataclass(frozen=True)
class TaskStep:
    id: str
    action: str
    target: dict[str, Any] = field(default_factory=dict)
    dependencies: list[str] = field(default_factory=list)
    priority: int = 0


@dataclass(frozen=True)
class PlannerOutput:
    tasks: list[TaskStep]


class Planner:
    """Generate task plans only; it never sends commands to robots directly."""

    def __init__(self, llm: BaseLLM, settings: AppSettings) -> None:
        self._llm = llm
        self._settings = settings

    @property
    def name(self) -> str:
        return f"{self._settings.app_name} Planner"

    def _build_prompt(self, payload: PlannerInput) -> LLMRequest:
        system_prompt = (
            "You are the WarehouseMind planning agent. "
            "Return ONLY valid JSON with a top-level object containing a 'tasks' array. "
            "Each task must include id, action, target, dependencies, and priority. "
            "Do not command robots directly. Only plan."
        )
        prompt = json.dumps(
            {
                "order": payload.order,
                "inventory": payload.inventory,
                "robot_status": payload.robot_status,
                "warehouse_layout": payload.warehouse_layout,
            },
            ensure_ascii=True,
            indent=2,
        )
        return LLMRequest(prompt=prompt, system_prompt=system_prompt, temperature=0.1)

    def plan(self, payload: PlannerInput) -> PlannerOutput:
        request = self._build_prompt(payload)

        try:
            result = self._llm.generate_json(request)
        except Exception:
            return PlannerOutput(tasks=self._fallback_plan(payload))

        return PlannerOutput(tasks=self._parse_tasks(result))

    def _parse_tasks(self, payload: Mapping[str, Any]) -> list[TaskStep]:
        raw_tasks = payload.get("tasks", [])
        if not isinstance(raw_tasks, list):
            raise LLMError("Planner output must contain a tasks array.")

        tasks: list[TaskStep] = []
        for index, raw_task in enumerate(raw_tasks, start=1):
            if not isinstance(raw_task, Mapping):
                raise LLMError("Each planner task must be a JSON object.")

            tasks.append(
                TaskStep(
                    id=str(raw_task.get("id", f"task-{index}")),
                    action=str(raw_task.get("action", "unknown")),
                    target=dict(raw_task.get("target", {})),
                    dependencies=[str(item) for item in raw_task.get("dependencies", [])],
                    priority=int(raw_task.get("priority", 0)),
                )
            )

        return tasks

    def _fallback_plan(self, payload: PlannerInput) -> list[TaskStep]:
        order_items = payload.order.get("items", [])
        if not isinstance(order_items, list):
            order_items = []

        tasks: list[TaskStep] = []
        for index, item in enumerate(order_items, start=1):
            tasks.append(
                TaskStep(
                    id=f"pick-{index}",
                    action="pick_item",
                    target={"item": item},
                    priority=index,
                )
            )

        if not tasks:
            tasks.append(
                TaskStep(
                    id="idle-1",
                    action="wait_for_order",
                    target={},
                    priority=0,
                )
            )

        return tasks


def create_planner(llm: BaseLLM, settings: AppSettings) -> Planner:
    return Planner(llm=llm, settings=settings)