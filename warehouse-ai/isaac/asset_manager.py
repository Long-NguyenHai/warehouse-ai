from __future__ import annotations

from dataclasses import dataclass

from .runtime import IsaacRuntime
from .spec import FloorSpecification


@dataclass(frozen=True)
class AssetHandle:
    prim_path: str
    asset_path: str | None = None


class AssetManager:
    def __init__(self, runtime: IsaacRuntime, asset_root: str) -> None:
        self._runtime = runtime
        self._asset_root = asset_root.rstrip("/")

    def build_floor(self, floor: FloorSpecification) -> AssetHandle:
        self._runtime.require()
        prim_path = "/World/Floor"
        self._runtime.prim_utils(prim_path, "Xform")
        return AssetHandle(prim_path=prim_path)

    def resolve_robot_asset(self, robot_type: str, robot_assets: dict[str, str]) -> str:
        asset_path = robot_assets.get(robot_type)
        if asset_path:
            return asset_path

        raise ValueError(
            f"No robot asset registered for '{robot_type}'. Provide it through scene JSON robot_assets."
        )