from __future__ import annotations

from dataclasses import dataclass

from .runtime import IsaacRuntime


@dataclass(frozen=True)
class CameraHandle:
    prim_path: str


class CameraManager:
    def __init__(self, runtime: IsaacRuntime) -> None:
        self._runtime = runtime

    def create_default_camera(self) -> CameraHandle:
        self._runtime.require()
        prim_path = "/World/Camera"
        self._runtime.prim_utils(prim_path, "Camera")
        return CameraHandle(prim_path=prim_path)