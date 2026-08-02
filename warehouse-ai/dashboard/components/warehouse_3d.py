"""3D warehouse scene visualization for the standalone simulation."""

from __future__ import annotations

from typing import Sequence

import plotly.graph_objects as go

from simulator.robot_workflow import WorkflowState
from simulator.scene_config import WarehouseSceneConfig


_PLOT_TEMPLATE = dict(
    paper_bgcolor="#020617",
    plot_bgcolor="#0f172a",
    font=dict(color="#e2e8f0", family="Inter, Segoe UI, sans-serif"),
    margin=dict(l=8, r=8, t=48, b=8),
    legend=dict(
        bgcolor="rgba(15, 23, 42, 0.88)",
        bordercolor="rgba(51, 65, 85, 0.8)",
        borderwidth=1,
        font=dict(color="#e2e8f0", size=11),
    ),
)


def render_warehouse_3d(
    scene: WarehouseSceneConfig,
    state: WorkflowState,
    trail: Sequence[tuple[float, float, float]] | None = None,
    robot_color: str = "#38bdf8",
) -> go.Figure:
    """Render the room, shelves, stations, robot, target and trail in 3D."""
    fig = go.Figure()

    _add_box(
        fig,
        center=(scene.floor.width / 2.0, scene.floor.length / 2.0, -0.025),
        size=(scene.floor.width, scene.floor.length, 0.05),
        color="#1e293b",
        opacity=1.0,
        name="Floor",
        showlegend=False,
    )
    _add_walls(fig, scene)
    _add_scene_zones(fig, scene)
    _add_shelves(fig, scene)
    _add_station(fig, scene.packing_station, "Packing Station", "#f59e0b")
    _add_station(fig, scene.labeling_station, "Labeling Station", "#8b5cf6")
    _add_station(fig, scene.shipping_area, "Shipping Area", "#ef4444")

    if trail:
        xs = [point[0] for point in trail]
        ys = [point[1] for point in trail]
        zs = [point[2] + 0.12 for point in trail]
        fig.add_trace(
            go.Scatter3d(
                x=xs,
                y=ys,
                z=zs,
                mode="lines+markers",
                line=dict(color="#c084fc", width=5),
                marker=dict(size=4, color="#c084fc"),
                name="Path Trail",
            )
        )

    robot = state.position
    target = state.target_position
    fig.add_trace(
        go.Scatter3d(
            x=[robot[0]],
            y=[robot[1]],
            z=[robot[2] + 0.2],
            mode="markers+text",
            marker=dict(size=10, color=robot_color, symbol="circle"),
            text=[state.phase.value.replace("_", " ").title()],
            textposition="top center",
            name="Robot",
        )
    )
    fig.add_trace(
        go.Scatter3d(
            x=[target[0]],
            y=[target[1]],
            z=[target[2] + 0.22],
            mode="markers",
            marker=dict(size=8, color="#f97316", symbol="x"),
            name="Target",
        )
    )

    fig.update_layout(
        **_PLOT_TEMPLATE,
        title=dict(
            text="3D Warehouse Room",
            font=dict(size=18, color="#f8fafc"),
            x=0.02,
        ),
        scene=dict(
            xaxis=dict(title="X (m)", backgroundcolor="#0f172a", gridcolor="#334155", zerolinecolor="#475569"),
            yaxis=dict(title="Y (m)", backgroundcolor="#0f172a", gridcolor="#334155", zerolinecolor="#475569"),
            zaxis=dict(title="Z (m)", backgroundcolor="#0f172a", gridcolor="#334155", zerolinecolor="#475569"),
            aspectmode="data",
            camera=dict(eye=dict(x=1.55, y=-1.75, z=1.25)),
        ),
        showlegend=True,
        height=640,
        # THÊM DÒNG NÀY ĐỂ CHỐNG RESET CAMERA KHI RENDER LẠI
        uirevision="warehouse_3d_view_constant", 
    )
    return fig

def _add_walls(fig: go.Figure, scene: WarehouseSceneConfig) -> None:
    thickness = 0.18
    height = scene.floor.wall_height
    width = scene.floor.width
    length = scene.floor.length
    wall_color = "#94a3b8"
    walls = (
        ((width / 2.0, -thickness / 2.0, height / 2.0), (width, thickness, height)),
        ((width / 2.0, length + thickness / 2.0, height / 2.0), (width, thickness, height)),
        ((-thickness / 2.0, length / 2.0, height / 2.0), (thickness, length, height)),
        ((width + thickness / 2.0, length / 2.0, height / 2.0), (thickness, length, height)),
    )
    for center, size in walls:
        _add_box(fig, center, size, wall_color, opacity=0.55, name="Wall", showlegend=False)


def _add_scene_zones(fig: go.Figure, scene: WarehouseSceneConfig) -> None:
    for zone in scene.zones:
        x_min, y_min, x_max, y_max = zone.bounds
        zone_color = _plotly_color(zone.color)
        _add_box(
            fig,
            center=((x_min + x_max) / 2.0, (y_min + y_max) / 2.0, 0.012),
            size=(x_max - x_min, y_max - y_min, 0.024),
            color=zone_color,
            opacity=0.24,
            name=zone.name,
            showlegend=True,
        )


def _add_shelves(fig: go.Figure, scene: WarehouseSceneConfig) -> None:
    for shelf in scene.shelves:
        _add_box(
            fig,
            center=shelf.position,
            size=shelf.size,
            color="#475569",
            opacity=0.96,
            name=shelf.id,
            showlegend=False,
        )


def _add_station(fig: go.Figure, position: tuple[float, float, float], name: str, color: str) -> None:
    _add_box(
        fig,
        center=(position[0], position[1], 0.4),
        size=(1.4, 1.4, 0.8),
        color=color,
        opacity=0.92,
        name=name,
        showlegend=True,
    )


def _add_box(
    fig: go.Figure,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    color: str,
    opacity: float,
    name: str,
    showlegend: bool,
) -> None:
    x, y, z = center
    dx, dy, dz = size
    x0, x1 = x - dx / 2.0, x + dx / 2.0
    y0, y1 = y - dy / 2.0, y + dy / 2.0
    z0, z1 = z - dz / 2.0, z + dz / 2.0

    fig.add_trace(
        go.Mesh3d(
            x=[x0, x1, x1, x0, x0, x1, x1, x0],
            y=[y0, y0, y1, y1, y0, y0, y1, y1],
            z=[z0, z0, z0, z0, z1, z1, z1, z1],
            i=[0, 0, 0, 1, 2, 4, 4, 5, 6, 3, 3, 7],
            j=[1, 2, 4, 3, 3, 5, 6, 6, 7, 7, 5, 6],
            k=[2, 4, 5, 2, 4, 6, 5, 7, 4, 5, 6, 3],
            color=color,
            opacity=opacity,
            flatshading=True,
            name=name,
            hoverinfo="skip",
            showscale=False,
            showlegend=showlegend,
        )
    )


def _plotly_color(color: tuple[float, float, float] | str) -> str:
    red, green, blue = _rgb_components(color)
    return f"rgb({red}, {green}, {blue})"


def _rgb_components(color: tuple[float, float, float] | str) -> tuple[int, int, int]:
    if isinstance(color, tuple):
        values = tuple(float(component) for component in color)
        if max(values) <= 1.0:
            return tuple(max(0, min(255, round(component * 255))) for component in values)
        return tuple(max(0, min(255, round(component))) for component in values)

    value = color.lstrip("#")
    if len(value) == 3:
        value = "".join(character * 2 for character in value)
    if len(value) != 6:
        raise ValueError(f"Unsupported color format: {color!r}")
    return tuple(int(value[index:index + 2], 16) for index in (0, 2, 4))