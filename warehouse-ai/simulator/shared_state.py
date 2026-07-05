"""Atomic JSON state exchange between Isaac Sim and the dashboard."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import tempfile
import time
from typing import Any, Mapping

from .robot_workflow import WorkflowState


class SharedStateError(RuntimeError):
    """Raised when shared robot state cannot be serialized or validated."""


@dataclass(frozen=True)
class SharedRobotState:
    robot_id: str
    phase: str
    position: tuple[float, float, float]
    target_position: tuple[float, float, float]
    order_id: str
    sku: str
    quantity: int
    battery: float
    progress: float
    phase_progress: float
    cycle_complete: bool
    timestamp: float


def shared_state_from_workflow(
    state: WorkflowState,
    *,
    battery: float = 100.0,
    timestamp: float | None = None,
) -> SharedRobotState:
    return SharedRobotState(
        robot_id=state.robot_id,
        phase=state.phase.value,
        position=state.position,
        target_position=state.target_position,
        order_id=state.order.order_id,
        sku=state.order.sku,
        quantity=state.order.quantity,
        battery=battery,
        progress=state.progress,
        phase_progress=state.phase_progress,
        cycle_complete=state.cycle_complete,
        timestamp=time.time() if timestamp is None else timestamp,
    )


def write_state(state: SharedRobotState, path: Path) -> None:
    """Atomically replace the state file so readers never see partial JSON."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = asdict(state)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            json.dump(payload, temporary_file, indent=2, sort_keys=True)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
            temporary_path = Path(temporary_file.name)
        os.replace(temporary_path, path)
    except (OSError, TypeError, ValueError) as exc:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise SharedStateError(f"Unable to write shared state to {path}") from exc


def read_state(path: Path) -> SharedRobotState | None:
    path = Path(path)
    if not path.exists():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, Mapping):
            raise ValueError("state root must be a JSON object")
        return _parse_state(payload)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SharedStateError(f"Unable to read valid shared state from {path}") from exc


def _parse_state(payload: Mapping[str, Any]) -> SharedRobotState:
    return SharedRobotState(
        robot_id=str(payload["robot_id"]),
        phase=str(payload["phase"]),
        position=_parse_position(payload["position"]),
        target_position=_parse_position(payload["target_position"]),
        order_id=str(payload["order_id"]),
        sku=str(payload["sku"]),
        quantity=int(payload["quantity"]),
        battery=float(payload["battery"]),
        progress=float(payload["progress"]),
        phase_progress=float(payload["phase_progress"]),
        cycle_complete=bool(payload["cycle_complete"]),
        timestamp=float(payload["timestamp"]),
    )


def _parse_position(value: Any) -> tuple[float, float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 3:
        raise ValueError("position must contain exactly three numbers")
    return (float(value[0]), float(value[1]), float(value[2]))
