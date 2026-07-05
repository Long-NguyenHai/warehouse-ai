"""Spawn and kinematically position the Carter robot USD asset."""

from __future__ import annotations

from typing import Any

from simulator.scene_config import RobotConfig


ROBOT_PRIM_PATH = "/World/Robot"


def spawn_robot(stage: Any, robot: RobotConfig, asset_root: str) -> Any:
    """Reference Carter from Isaac's configured asset root."""
    from pxr import Gf, UsdGeom

    asset_path = f"{asset_root.rstrip('/')}/{robot.asset_path.lstrip('/')}"
    robot_prim = stage.DefinePrim(ROBOT_PRIM_PATH, "Xform")
    robot_prim.GetReferences().AddReference(asset_path)
    xform = UsdGeom.Xformable(robot_prim)
    xform.AddTranslateOp().Set(Gf.Vec3d(*robot.start_position))
    return robot_prim


def set_robot_position(robot_prim: Any, position: tuple[float, float, float]) -> None:
    """Move the robot root prim without physical wheel dynamics (PoC mode)."""
    from pxr import Gf, UsdGeom

    xform = UsdGeom.Xformable(robot_prim)
    translate_ops = [
        operation
        for operation in xform.GetOrderedXformOps()
        if operation.GetOpType() == UsdGeom.XformOp.TypeTranslate
    ]
    translate_op = translate_ops[0] if translate_ops else xform.AddTranslateOp()
    translate_op.Set(Gf.Vec3d(*position))
