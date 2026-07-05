"""Build the simplified warehouse room using stable OpenUSD primitives."""

from __future__ import annotations

from typing import Any

from simulator.scene_config import WarehouseSceneConfig


def build_warehouse_room(stage: Any, scene: WarehouseSceneConfig) -> None:
    """Create floor, walls, zones, shelves, and station markers."""
    floor = scene.floor
    _create_cube(
        stage,
        "/World/Warehouse/Floor",
        (floor.width / 2.0, floor.length / 2.0, -0.05),
        (floor.width, floor.length, 0.1),
        (0.25, 0.27, 0.30),
    )
    _build_walls(stage, scene)

    for zone in scene.zones:
        x_min, y_min, x_max, y_max = zone.bounds
        _create_cube(
            stage,
            f"/World/Warehouse/Zones/{zone.id}",
            ((x_min + x_max) / 2.0, (y_min + y_max) / 2.0, 0.01),
            (x_max - x_min, y_max - y_min, 0.02),
            zone.color,
        )

    for shelf in scene.shelves:
        _create_cube(
            stage,
            f"/World/Warehouse/Shelves/{shelf.id}",
            shelf.position,
            shelf.size,
            (0.38, 0.42, 0.48),
        )

    _create_station(stage, "PackingStation", scene.packing_station, (0.96, 0.62, 0.04))
    _create_station(stage, "LabelingStation", scene.labeling_station, (0.66, 0.33, 0.97))
    _create_station(stage, "ShippingMarker", scene.shipping_area, (0.94, 0.27, 0.27))


def add_default_camera_and_light(stage: Any, scene: WarehouseSceneConfig) -> None:
    """Add an overhead camera and a simple distant light."""
    from pxr import Gf, UsdGeom, UsdLux

    camera = UsdGeom.Camera.Define(stage, "/World/Camera")
    camera.AddTranslateOp().Set(Gf.Vec3d(scene.floor.width / 2.0, -18.0, 30.0))
    camera.AddRotateXYZOp().Set(Gf.Vec3f(50.0, 0.0, 0.0))
    light = UsdLux.DistantLight.Define(stage, "/World/Sun")
    light.CreateIntensityAttr(1_500.0)
    light.AddRotateXYZOp().Set(Gf.Vec3f(-45.0, 30.0, 0.0))


def _build_walls(stage: Any, scene: WarehouseSceneConfig) -> None:
    width = scene.floor.width
    length = scene.floor.length
    height = scene.floor.wall_height
    thickness = 0.15
    wall_color = (0.72, 0.75, 0.78)
    walls = (
        ("South", (width / 2.0, 0.0, height / 2.0), (width, thickness, height)),
        ("North", (width / 2.0, length, height / 2.0), (width, thickness, height)),
        ("West", (0.0, length / 2.0, height / 2.0), (thickness, length, height)),
        ("East", (width, length / 2.0, height / 2.0), (thickness, length, height)),
    )
    for name, position, size in walls:
        _create_cube(stage, f"/World/Warehouse/Walls/{name}", position, size, wall_color)


def _create_station(stage: Any, name: str, position: tuple[float, float, float], color: tuple[float, float, float]) -> None:
    _create_cube(
        stage,
        f"/World/Warehouse/Stations/{name}",
        (position[0], position[1], 0.4),
        (1.5, 1.5, 0.8),
        color,
    )


def _create_cube(
    stage: Any,
    prim_path: str,
    position: tuple[float, float, float],
    size: tuple[float, float, float],
    color: tuple[float, float, float],
) -> Any:
    from pxr import Gf, UsdGeom

    cube = UsdGeom.Cube.Define(stage, prim_path)
    cube.CreateSizeAttr(1.0)
    cube.CreateDisplayColorAttr([Gf.Vec3f(*color)])
    cube.AddTranslateOp().Set(Gf.Vec3d(*position))
    cube.AddScaleOp().Set(Gf.Vec3f(*size))
    return cube.GetPrim()
