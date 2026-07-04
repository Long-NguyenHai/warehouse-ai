from __future__ import annotations

from dataclasses import asdict
import json

from config.settings import load_settings
from backend.llm import create_llm
from agents.planner import PlannerInput, create_planner
from agents.navigation import NavigationAgent, NavigationRequest
from agents.supervisor import AgentHealth, SupervisorInput
from agents.system import MultiAgentSystem
from isaac.bridge import IsaacBridge


def _print_step(label: str) -> None:
    print(label)
    print()


def main() -> None:
    _print_step("Start")

    settings = load_settings()

    _print_step("Load Config")

    llm = create_llm(settings)
    _print_step("Create LLM")

    planner = create_planner(llm, settings)
    _print_step("Create Planner")

    isaac_bridge = IsaacBridge.from_settings(settings)

    sample_scene = {
        "floor": {
            "width": settings.isaac_default_floor_width,
            "length": settings.isaac_default_floor_length,
        },
        "robots": [
            {
                "type": "nova_carter",
                "position": [0.0, 0.0, 0.0],
            }
        ],
        "shelves": 10,
        "boxes": 20,
        "robot_assets": {
            "nova_carter": f"{settings.isaac_asset_root}/robots/nova_carter.usd",
        },
    }
    scene_report = isaac_bridge.build_scene(sample_scene)

    planner_input = PlannerInput(
        order={"id": "order-001", "items": [{"sku": "BOX-001", "quantity": 2}]},
        inventory={"BOX-001": {"available": 10, "location": "A-01"}},
        robot_status={"nova_carter-1": {"battery": 82, "state": "idle"}},
        warehouse_layout={"zones": ["A", "B"], "aisles": 4},
    )
    planner_output = planner.plan(planner_input)

    navigation = NavigationAgent()
    navigation_request = NavigationRequest(
        start=(0.0, 0.0),
        goal=(6.0, 4.0),
        obstacles=[(2.0, 2.0), (2.0, 3.0)],
        grid_resolution=1.0,
    )
    navigation_plan = navigation.plan(navigation_request)

    system = MultiAgentSystem()
    supervision_report = system.evaluate(
        SupervisorInput(
            agents=[
                AgentHealth(name="planner-1", role="planner", battery=None, active_task_id=None),
                AgentHealth(name="robot-1", role="robot", battery=18.0, active_task_id="pick-1"),
                AgentHealth(name="vision-1", role="vision", battery=None, active_task_id=None, deadlocked=False),
            ]
        )
    )

    print(json.dumps({"scene": asdict(scene_report)}, indent=2, ensure_ascii=True))
    print(json.dumps({"planner_tasks": [asdict(task) for task in planner_output.tasks]}, indent=2, ensure_ascii=True))
    print(json.dumps({"navigation": asdict(navigation_plan)}, indent=2, ensure_ascii=True))
    print(json.dumps({"supervision": asdict(supervision_report)}, indent=2, ensure_ascii=True))

    print("Ready")


if __name__ == "__main__":
    main()
