from __future__ import annotations

from dataclasses import dataclass

from config.settings import AppSettings

from .runtime import IsaacRuntime


@dataclass(frozen=True)
class PhysicsSetupResult:
    enabled: bool


class PhysicsManager:
    def __init__(self, runtime: IsaacRuntime, settings: AppSettings) -> None:
        self._runtime = runtime
        self._settings = settings

    def configure(self) -> PhysicsSetupResult:
        self._runtime.require()
        world = self._runtime.world_class(stage_units_in_meters=self._settings.isaac_stage_units)
        world.scene.add_default_ground_plane()
        return PhysicsSetupResult(enabled=True)