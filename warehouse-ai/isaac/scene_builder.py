from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from config.settings import AppSettings

from .asset_manager import AssetManager
from .camera_manager import CameraManager
from .lighting_manager import LightingManager
from .physics_manager import PhysicsManager
from .robot_spawner import RobotSpawner
from .runtime import IsaacRuntime
from .spec import SceneSpecification


@dataclass(frozen=True)
class SceneBuildReport:
    floor_prim: str | None
    robot_prims: list[str] = field(default_factory=list)
    camera_prim: str | None = None
    lighting_prim: str | None = None
    notes: list[str] = field(default_factory=list)


class SceneBuilder:
    """Build an Isaac scene from JSON and keep the raw Isaac API isolated here."""

    def __init__(self, runtime: IsaacRuntime, settings: AppSettings) -> None:
        self._runtime = runtime
        self._asset_manager = AssetManager(runtime, asset_root=settings.isaac_asset_root)
        self._robot_spawner = RobotSpawner(runtime, self._asset_manager)
        self._physics_manager = PhysicsManager(runtime, settings)
        self._camera_manager = CameraManager(runtime)
        self._lighting_manager = LightingManager(runtime)

    def build(self, scene_json: Mapping[str, Any]) -> SceneBuildReport:
        spec = SceneSpecification.from_json(scene_json)

        if self._runtime.import_error is not None:
            return SceneBuildReport(
                floor_prim=None,
                robot_prims=[],
                camera_prim=None,
                lighting_prim=None,
                notes=[
                    "Isaac Sim is not available in this environment.",
                    f"Scene preview parsed for floor {spec.floor.width}x{spec.floor.length}.",
                    f"Preview robot count: {len(spec.robots)}.",
                ],
            )

        self._runtime.require()
        self._physics_manager.configure()

        floor = self._asset_manager.build_floor(spec.floor)
        robot_prims: list[str] = []

        for robot in spec.robots:
            result = self._robot_spawner.spawn(robot, spec.robot_assets)
            robot_prims.append(result.prim_path)

        camera = self._camera_manager.create_default_camera()
        lighting = self._lighting_manager.create_default_lighting()

        notes = [
            f"Built floor with size {spec.floor.width}x{spec.floor.length}.",
            f"Spawned {len(robot_prims)} robot(s).",
            f"Placed {spec.shelves} shelf(s) and {spec.boxes} box(es) as future extensions.",
        ]

        return SceneBuildReport(
            floor_prim=floor.prim_path,
            robot_prims=robot_prims,
            camera_prim=camera.prim_path,
            lighting_prim=lighting.prim_path,
            notes=notes,
        )