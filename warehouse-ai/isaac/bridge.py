from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from config.settings import AppSettings

from .runtime import IsaacRuntime
from .scene_builder import SceneBuildReport, SceneBuilder


@dataclass(frozen=True)
class IsaacBridge:
    """Facade that hides Isaac Sim behind a single application-level entry point."""

    settings: AppSettings
    runtime: IsaacRuntime
    scene_builder: SceneBuilder

    @classmethod
    def from_settings(cls, settings: AppSettings) -> "IsaacBridge":
        runtime = IsaacRuntime.load()
        scene_builder = SceneBuilder(runtime, settings=settings)
        return cls(settings=settings, runtime=runtime, scene_builder=scene_builder)

    def build_scene(self, scene_json: Mapping[str, Any]) -> SceneBuildReport:
        return self.scene_builder.build(scene_json)