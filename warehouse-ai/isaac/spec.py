from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Mapping

from .errors import SceneValidationError


@dataclass(frozen=True)
class FloorSpecification:
    width: float
    length: float


@dataclass(frozen=True)
class RobotSpecification:
    type: str
    position: tuple[float, float, float]


@dataclass(frozen=True)
class SceneSpecification:
    floor: FloorSpecification
    robots: list[RobotSpecification]
    shelves: int
    boxes: int
    robot_assets: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_json(cls, payload: Mapping[str, Any]) -> "SceneSpecification":
        if not isinstance(payload, Mapping):
            raise SceneValidationError("SceneBuilder must receive a JSON object.")

        floor_data = payload.get("floor")
        if not isinstance(floor_data, Mapping):
            raise SceneValidationError("Scene JSON must include a floor object.")

        robots_data = payload.get("robots", [])
        if not isinstance(robots_data, list):
            raise SceneValidationError("Scene JSON robots must be a list.")

        robot_assets = payload.get("robot_assets", {})
        if not isinstance(robot_assets, Mapping):
            raise SceneValidationError("Scene JSON robot_assets must be an object.")

        floor = FloorSpecification(
            width=float(floor_data.get("width", 20.0)),
            length=float(floor_data.get("length", 20.0)),
        )

        robots: list[RobotSpecification] = []
        for robot_data in robots_data:
            if not isinstance(robot_data, Mapping):
                raise SceneValidationError("Each robot entry must be a JSON object.")

            position = robot_data.get("position", [0.0, 0.0, 0.0])
            if not isinstance(position, list) or len(position) != 3:
                raise SceneValidationError("Robot position must contain exactly three numbers.")

            robots.append(
                RobotSpecification(
                    type=str(robot_data.get("type", "unknown_robot")),
                    position=(float(position[0]), float(position[1]), float(position[2])),
                )
            )

        return cls(
            floor=floor,
            robots=robots,
            shelves=int(payload.get("shelves", 0)),
            boxes=int(payload.get("boxes", 0)),
            robot_assets={str(key): str(value) for key, value in robot_assets.items()},
        )