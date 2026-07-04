from __future__ import annotations

from dataclasses import dataclass

from .runtime import IsaacRuntime


@dataclass(frozen=True)
class LightHandle:
    prim_path: str


class LightingManager:
    def __init__(self, runtime: IsaacRuntime) -> None:
        self._runtime = runtime

    def create_default_lighting(self) -> LightHandle:
        self._runtime.require()
        prim_path = "/World/Lighting/DistantLight"
        self._runtime.prim_utils(prim_path, "DistantLight")
        return LightHandle(prim_path=prim_path)