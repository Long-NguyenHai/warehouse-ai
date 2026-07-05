"""Validated, Isaac-independent warehouse scene configuration."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Mapping


class SceneConfigError(ValueError):
    """Raised when the scene configuration is missing or invalid."""


@dataclass(frozen=True)
class FloorConfig:
    width: float
    length: float
    wall_height: float


@dataclass(frozen=True)
class ZoneConfig:
    id: str
    name: str
    bounds: tuple[float, float, float, float]
    color: tuple[float, float, float]


@dataclass(frozen=True)
class ShelfConfig:
    id: str
    position: tuple[float, float, float]
    size: tuple[float, float, float]


@dataclass(frozen=True)
class RobotConfig:
    type: str
    asset_path: str
    start_position: tuple[float, float, float]


@dataclass(frozen=True)
class WarehouseSceneConfig:
    floor: FloorConfig
    zones: tuple[ZoneConfig, ...]
    shelves: tuple[ShelfConfig, ...]
    robot: RobotConfig
    packing_station: tuple[float, float, float]
    labeling_station: tuple[float, float, float]
    shipping_area: tuple[float, float, float]


def load_scene_config(path: Path) -> WarehouseSceneConfig:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(payload, Mapping):
            raise ValueError("scene root must be a JSON object")
        return _parse_scene(payload)
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SceneConfigError(f"Unable to load warehouse scene from {path}") from exc


def _parse_scene(payload: Mapping[str, Any]) -> WarehouseSceneConfig:
    floor_data = _mapping(payload["floor"])
    floor = FloorConfig(
        width=_positive_float(floor_data["width"]),
        length=_positive_float(floor_data["length"]),
        wall_height=_positive_float(floor_data.get("wall_height", 3.0)),
    )
    zones = tuple(
        ZoneConfig(
            id=str(_mapping(zone)["id"]),
            name=str(_mapping(zone)["name"]),
            bounds=_floats(_mapping(zone)["bounds"], 4),
            color=_floats(_mapping(zone)["color"], 3),
        )
        for zone in _array(payload["zones"])
    )
    shelves = tuple(
        ShelfConfig(
            id=str(_mapping(shelf)["id"]),
            position=_floats(_mapping(shelf)["position"], 3),
            size=_floats(_mapping(shelf)["size"], 3),
        )
        for shelf in _array(payload["shelves"])
    )
    robot_data = _mapping(payload["robot"])
    stations = _mapping(payload["stations"])
    return WarehouseSceneConfig(
        floor=floor,
        zones=zones,
        shelves=shelves,
        robot=RobotConfig(
            type=str(robot_data["type"]),
            asset_path=str(robot_data["asset_path"]),
            start_position=_floats(robot_data["start_position"], 3),
        ),
        packing_station=_floats(stations["packing"], 3),
        labeling_station=_floats(stations["labeling"], 3),
        shipping_area=_floats(stations["shipping"], 3),
    )


def _mapping(value: Any) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise TypeError("expected a JSON object")
    return value


def _array(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise TypeError("expected a JSON array")
    return value


def _positive_float(value: Any) -> float:
    result = float(value)
    if result <= 0:
        raise ValueError("value must be greater than zero")
    return result


def _floats(value: Any, expected_length: int) -> tuple:
    if not isinstance(value, (list, tuple)) or len(value) != expected_length:
        raise ValueError(f"expected {expected_length} numeric values")
    return tuple(float(item) for item in value)
