"""2D warehouse floor plan visualization for the standalone simulation."""

from __future__ import annotations

from typing import Sequence

import plotly.graph_objects as go

from simulator.robot_workflow import WorkflowState
from simulator.scene_config import WarehouseSceneConfig


_ROOM_TEMPLATE = dict(
    paper_bgcolor="#020617",
    plot_bgcolor="#0f172a",
    font=dict(color="#e2e8f0", family="Inter, Segoe UI, sans-serif"),
    margin=dict(l=10, r=10, t=55, b=10),
    legend=dict(
        bgcolor="rgba(15, 23, 42, 0.88)",
        bordercolor="rgba(51, 65, 85, 0.8)",
        borderwidth=1,
        font=dict(color="#e2e8f0", size=11),
    ),
)


def render_warehouse_map(
    scene: WarehouseSceneConfig,
    state: WorkflowState,
    trail: Sequence[tuple[float, float]] | None = None,
    robot_color: str = "#38bdf8",
) -> go.Figure:
    """Render a 2D bird's-eye view of the room, shelves, robot trail and target."""
    fig = go.Figure()

    fig.add_shape(
        type="rect",
        x0=0,
        y0=0,
        x1=scene.floor.width,
        y1=scene.floor.length,
        line=dict(color="#94a3b8", width=3),
        fillcolor="rgba(15, 23, 42, 0.35)",
        layer="below",
    )

    _add_zones(fig, scene)
    _add_shelves(fig, scene)
    _add_stations(fig, scene)

    if trail:
        xs = [point[0] for point in trail]
        ys = [point[1] for point in trail]
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines+markers",
                line=dict(color="#c084fc", width=3),
                marker=dict(size=6, color="#c084fc"),
                name="Robot Trail",
            )
        )

    robot_x, robot_y, _ = state.position
    target_x, target_y, _ = state.target_position
    fig.add_trace(
        go.Scatter(
            x=[robot_x],
            y=[robot_y],
            mode="markers+text",
            marker=dict(size=18, color=robot_color, line=dict(color="#e2e8f0", width=2)),
            text=[state.phase.value.replace("_", " ").title()],
            textposition="top center",
            name="Robot",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[target_x],
            y=[target_y],
            mode="markers",
            marker=dict(size=16, color="#f97316", symbol="x", line=dict(color="#f8fafc", width=2)),
            name="Target",
        )
    )

    fig.update_layout(
        **_ROOM_TEMPLATE,
        title=dict(
            text="2D Floor Plan",
            font=dict(size=18, color="#f8fafc"),
            x=0.02,
        ),
        xaxis=dict(
            title="X (m)",
            range=[0, scene.floor.width],
            gridcolor="rgba(148,163,184,0.18)",
            zerolinecolor="#475569",
            constrain="domain",
        ),
        yaxis=dict(
            title="Y (m)",
            range=[0, scene.floor.length],
            gridcolor="rgba(148,163,184,0.18)",
            zerolinecolor="#475569",
            scaleanchor="x",
            scaleratio=1,
        ),
        height=640,
        showlegend=True,
        # THÊM DÒNG NÀY ĐỂ GIỮ NGUYÊN TRẠNG THÁI ZOOM/PAN CỦA MAP 2D
        uirevision="warehouse_2d_view_constant",
    )

    fig.add_annotation(
        x=state.position[0] + 1.0,
        y=state.position[1] + 0.7,
        text=f"Phase: {state.phase.value.replace('_', ' ').title()}",
        font=dict(color="#f8fafc", size=11),
        bgcolor="rgba(15, 23, 42, 0.88)",
        bordercolor="#334155",
        borderwidth=1,
        showarrow=False,
    )
    return fig

def _add_zones(fig: go.Figure, scene: WarehouseSceneConfig) -> None:
    for zone in scene.zones:
        x_min, y_min, x_max, y_max = zone.bounds
        zone_color = _plotly_color(zone.color)
        fig.add_shape(
            type="rect",
            x0=x_min,
            y0=y_min,
            x1=x_max,
            y1=y_max,
            line=dict(color=zone_color, width=1.5),
            fillcolor=_rgba(zone.color, 0.14),
            layer="below",
        )
        fig.add_annotation(
            x=(x_min + x_max) / 2.0,
            y=y_max - 0.65,
            text=zone.name,
            showarrow=False,
            font=dict(color=zone_color, size=11),
            bgcolor="rgba(2, 6, 23, 0.55)",
        )


def _add_shelves(fig: go.Figure, scene: WarehouseSceneConfig) -> None:
    for shelf in scene.shelves:
        x, y, _ = shelf.position
        dx, dy, _ = shelf.size
        fig.add_shape(
            type="rect",
            x0=x - dx / 2.0,
            y0=y - dy / 2.0,
            x1=x + dx / 2.0,
            y1=y + dy / 2.0,
            line=dict(color="#94a3b8", width=1),
            fillcolor="rgba(71,85,105,0.92)",
            layer="above",
        )
        fig.add_annotation(
            x=x,
            y=y,
            text=shelf.id,
            showarrow=False,
            font=dict(color="#f8fafc", size=9),
        )


def _add_stations(fig: go.Figure, scene: WarehouseSceneConfig) -> None:
    stations = [
        (scene.packing_station, "Packing", "#f59e0b"),
        (scene.labeling_station, "Labeling", "#8b5cf6"),
        (scene.shipping_area, "Shipping", "#ef4444"),
    ]
    for position, label, color in stations:
        fig.add_trace(
            go.Scatter(
                x=[position[0]],
                y=[position[1]],
                mode="markers+text",
                marker=dict(size=14, color=color, symbol="square"),
                text=[label],
                textposition="bottom center",
                name=label,
            )
        )


def _rgba(color: tuple[float, float, float] | str, alpha: float) -> str:
    red, green, blue = _rgb_components(color)
    return f"rgba({red}, {green}, {blue}, {alpha})"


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
