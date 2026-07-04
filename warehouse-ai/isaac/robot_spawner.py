from __future__ import annotations

from dataclasses import dataclass

from .asset_manager import AssetManager
from .runtime import IsaacRuntime
from .spec import RobotSpecification


@dataclass(frozen=True)
class RobotSpawnResult:
    name: str
    prim_path: str
    asset_path: str


class RobotSpawner:
    def __init__(self, runtime: IsaacRuntime, asset_manager: AssetManager) -> None:
        self._runtime = runtime
        self._asset_manager = asset_manager

    def spawn(self, robot: RobotSpecification, robot_assets: dict[str, str]) -> RobotSpawnResult:
        self._runtime.require()
        asset_path = self._asset_manager.resolve_robot_asset(robot.type, robot_assets)
        prim_path = f"/World/Robots/{robot.type}"
        self._runtime.stage_utils(asset_path, prim_path)
        return RobotSpawnResult(name=robot.type, prim_path=prim_path, asset_path=asset_path)
    