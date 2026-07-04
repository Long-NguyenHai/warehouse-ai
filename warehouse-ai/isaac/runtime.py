from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .errors import IsaacSimUnavailableError


@dataclass(frozen=True)
class IsaacRuntime:
    world_class: Any | None
    stage_utils: Any | None
    prim_utils: Any | None
    import_error: Exception | None = None

    @classmethod
    def load(cls) -> "IsaacRuntime":
        try:
            from omni.isaac.core import World
            from omni.isaac.core.utils.stage import add_reference_to_stage
            from omni.isaac.core.utils.prims import create_prim
        except Exception as exc:  # pragma: no cover - depends on Isaac Sim installation
            return cls(world_class=None, stage_utils=None, prim_utils=None, import_error=exc)

        return cls(world_class=World, stage_utils=add_reference_to_stage, prim_utils=create_prim)

    def require(self) -> None:
        if self.import_error is not None:
            raise IsaacSimUnavailableError(
                "Isaac Sim is not available in this environment. "
                "The bridge layer is ready, but runtime execution requires Isaac Sim 6.0."
            ) from self.import_error