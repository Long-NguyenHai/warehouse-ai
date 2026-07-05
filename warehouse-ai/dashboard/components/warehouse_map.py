"""Warehouse 2D map visualization component using matplotlib."""

from __future__ import annotations

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from matplotlib.figure import Figure

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from simulator.warehouse_model import WarehouseModel, RobotState


# Robot status → color mapping
_STATUS_COLORS = {
    "idle": "#6366f1",      # indigo
    "moving": "#22c55e",    # green
    "picking": "#f59e0b",   # amber
    "charging": "#3b82f6",  # blue
    "error": "#ef4444",     # red
}

_STATUS_MARKERS = {
    "idle": "s",
    "moving": "^",
    "picking": "D",
    "charging": "o",
    "error": "X",
}


def render_warehouse_map(warehouse: WarehouseModel, path_points: list[tuple[float, float]] | None = None) -> Figure:
    """Render a 2D bird's-eye view of the warehouse.

    Shows zones, shelves, robot positions, and optional navigation path.
    """
    fig, ax = plt.subplots(1, 1, figsize=(12, 7))
    fig.patch.set_facecolor("#0f172a")
    ax.set_facecolor("#1e293b")

    # Draw zones
    for zone in warehouse.zones:
        rect = patches.FancyBboxPatch(
            (zone.top_left.x, zone.top_left.y),
            zone.width,
            zone.height,
            boxstyle="round,pad=0.3",
            facecolor=zone.color,
            alpha=0.15,
            edgecolor=zone.color,
            linewidth=1.5,
        )
        ax.add_patch(rect)
        ax.text(
            zone.top_left.x + zone.width / 2,
            zone.top_left.y + zone.height - 1,
            zone.name,
            ha="center",
            va="top",
            fontsize=10,
            fontweight="bold",
            color=zone.color,
            alpha=0.8,
        )

    # Draw shelves
    for shelf in warehouse.shelves:
        fill_ratio = shelf.current_load / max(shelf.capacity, 1)
        shelf_color = "#64748b" if fill_ratio < 0.5 else "#f59e0b" if fill_ratio < 0.8 else "#ef4444"
        rect = patches.Rectangle(
            (shelf.position.x - 0.4, shelf.position.y - 0.8),
            0.8,
            1.6,
            facecolor=shelf_color,
            alpha=0.6,
            edgecolor="#94a3b8",
            linewidth=0.5,
        )
        ax.add_patch(rect)
        ax.text(
            shelf.position.x,
            shelf.position.y,
            shelf.id.split("-")[1],
            ha="center",
            va="center",
            fontsize=6,
            color="white",
            fontweight="bold",
        )

    # Draw navigation path
    if path_points and len(path_points) > 1:
        xs = [p[0] for p in path_points]
        ys = [p[1] for p in path_points]
        ax.plot(xs, ys, "--", color="#a78bfa", linewidth=2, alpha=0.7, zorder=5)
        ax.scatter(xs[0], ys[0], color="#22c55e", s=80, zorder=6, marker="o", edgecolors="white", linewidths=1.5)
        ax.scatter(xs[-1], ys[-1], color="#ef4444", s=80, zorder=6, marker="*", edgecolors="white", linewidths=1.5)

    # Draw robots
    for robot in warehouse.robots:
        color = _STATUS_COLORS.get(robot.status, "#94a3b8")
        marker = _STATUS_MARKERS.get(robot.status, "o")
        ax.scatter(
            robot.position.x,
            robot.position.y,
            color=color,
            s=200,
            marker=marker,
            edgecolors="white",
            linewidths=2,
            zorder=10,
        )
        ax.annotate(
            f"{robot.name}\n🔋{robot.battery:.0f}%",
            (robot.position.x, robot.position.y),
            textcoords="offset points",
            xytext=(0, 18),
            ha="center",
            fontsize=7,
            color="white",
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor=color, alpha=0.7, edgecolor="none"),
        )

    # Grid and labels
    ax.set_xlim(-1, warehouse.floor_width + 1)
    ax.set_ylim(-1, warehouse.floor_length + 1)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.1, color="white")
    ax.set_xlabel("X (meters)", color="#94a3b8", fontsize=10)
    ax.set_ylabel("Y (meters)", color="#94a3b8", fontsize=10)
    ax.set_title("🏭 Warehouse Digital Twin — Live Floor Plan", color="white", fontsize=14, fontweight="bold", pad=15)
    ax.tick_params(colors="#64748b")

    for spine in ax.spines.values():
        spine.set_color("#334155")

    # Legend
    legend_elements = []
    for status, color in _STATUS_COLORS.items():
        legend_elements.append(
            plt.Line2D([0], [0], marker=_STATUS_MARKERS[status], color="w", markerfacecolor=color,
                       markersize=10, label=status.capitalize(), linestyle="None")
        )
    ax.legend(handles=legend_elements, loc="lower right", fontsize=8,
              facecolor="#1e293b", edgecolor="#334155", labelcolor="white")

    plt.tight_layout()
    return fig
