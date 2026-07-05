"""Run the seven-step workflow in Isaac Sim and publish robot_state.json."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from simulator.robot_workflow import SimulationEngine, WorkflowOrder
from simulator.scene_config import load_scene_config
from simulator.shared_state import shared_state_from_workflow, write_state


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headless", action="store_true", help="Run without an Isaac Sim window")
    parser.add_argument(
        "--auto-close",
        action="store_true",
        help="Close Isaac Sim after the workflow completes",
    )
    parser.add_argument(
        "--graceful-shutdown",
        action="store_true",
        help="Attempt full Kit cleanup on exit instead of fast shutdown",
    )
    parser.add_argument(
        "--scene-config",
        type=Path,
        default=PROJECT_ROOT / "scenes" / "warehouse_scene.json",
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        default=PROJECT_ROOT / "runtime" / "robot_state.json",
    )
    parser.add_argument("--save-usd", type=Path, help="Optional path for the generated USD stage")
    parser.add_argument("--max-steps", type=int, default=2_000)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.max_steps <= 0:
        raise ValueError("--max-steps must be greater than zero")

    # SimulationApp must be constructed before importing omni/pxr modules.
    try:
        from isaacsim.simulation_app import SimulationApp
    except ImportError:  # Isaac Sim 6.0 tutorial-compatible fallback
        from isaacsim import SimulationApp

    simulation_app = SimulationApp({"headless": args.headless})
    try:
        if not args.headless:
            try:
                from isaacsim.core.utils.extensions import enable_extension

                enable_extension("omni.kit.window.stage")
                enable_extension("omni.kit.widget.layers")
            except Exception:
                pass

        import omni.usd
        from isaacsim.storage.native import get_assets_root_path

        from isaac_scripts.spawn_robot import set_robot_position, spawn_robot
        from isaac_scripts.warehouse_room import add_default_camera_and_light, build_warehouse_room

        scene = load_scene_config(args.scene_config)
        context = omni.usd.get_context()
        context.new_stage()
        stage = context.get_stage()
        build_warehouse_room(stage, scene)
        add_default_camera_and_light(stage, scene)

        asset_root = get_assets_root_path()
        if not asset_root:
            raise RuntimeError("Isaac Sim asset root is unavailable; configure ISAACSIM_ASSET_ROOT")
        robot_prim = spawn_robot(stage, scene.robot, asset_root)

        engine = SimulationEngine(
            order=WorkflowOrder("ORD-001", "BOX-A1", 1, (12.0, 5.0, 0.0)),
            movement_speed=3.0,
            phase_duration=1.0,
        )
        delta_seconds = 1.0 / 30.0
        for _ in range(args.max_steps):
            state = engine.tick(delta_seconds)
            set_robot_position(robot_prim, state.position)
            write_state(shared_state_from_workflow(state), args.state_file)
            simulation_app.update()
            if state.cycle_complete:
                break

        if args.save_usd:
            args.save_usd.parent.mkdir(parents=True, exist_ok=True)
            stage.GetRootLayer().Export(str(args.save_usd))

        if not args.auto_close and not args.headless:
            print("Workflow complete; keeping Isaac Sim open. Press Ctrl+C to exit.")
            while True:
                simulation_app.update()
    finally:
        if args.graceful_shutdown:
            simulation_app.close(wait_for_replicator=False, skip_cleanup=False)
        else:
            simulation_app.close(skip_cleanup=True)


if __name__ == "__main__":
    main()
