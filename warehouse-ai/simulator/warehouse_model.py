"""Warehouse data model — zones, aisles, shelves, robots for the Digital Twin."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Position:
    """2D position in the warehouse floor plan."""
    x: float
    y: float


@dataclass(frozen=True)
class Zone:
    """A logical zone inside the warehouse (e.g., receiving, storage, shipping)."""
    id: str
    name: str
    top_left: Position
    width: float
    height: float
    color: str = "#3b82f6"


@dataclass(frozen=True)
class Shelf:
    """A storage shelf at a fixed location."""
    id: str
    position: Position
    width: float = 1.0
    height: float = 2.0
    capacity: int = 50
    current_load: int = 0


@dataclass(frozen=True)
class RobotState:
    """Snapshot of a single robot at a point in time."""
    id: str
    name: str
    position: Position
    battery: float  # 0-100
    status: str  # idle, moving, picking, charging, error
    temperature: float  # Celsius
    speed: float  # m/s
    phase: str = "idle"
    current_task: str | None = None
    payload_weight: float = 0.0


@dataclass(frozen=True)
class OrderItem:
    """A single item in a warehouse order."""
    sku: str
    quantity: int
    location: str  # shelf id


@dataclass(frozen=True)
class Order:
    """A warehouse order to be fulfilled."""
    id: str
    items: list[OrderItem]
    status: str  # pending, in_progress, completed, failed
    priority: int = 0


@dataclass
class WarehouseModel:
    """Complete warehouse Digital Twin data model."""
    name: str = "WarehouseMind Digital Twin"
    floor_width: float = 30.0
    floor_length: float = 20.0
    zones: list[Zone] = field(default_factory=list)
    shelves: list[Shelf] = field(default_factory=list)
    robots: list[RobotState] = field(default_factory=list)
    orders: list[Order] = field(default_factory=list)
    environment: dict[str, float] = field(default_factory=dict)

    @classmethod
    def create_default(cls) -> "WarehouseModel":
        """Create a default warehouse layout for demonstration."""
        zones = [
            Zone(id="Z-RCV", name="Receiving", top_left=Position(0, 0), width=6, height=20, color="#22c55e"),
            Zone(id="Z-STO", name="Storage", top_left=Position(6, 0), width=14, height=20, color="#3b82f6"),
            Zone(id="Z-PCK", name="Packing", top_left=Position(20, 0), width=5, height=20, color="#f59e0b"),
            Zone(id="Z-SHP", name="Shipping", top_left=Position(25, 0), width=5, height=20, color="#ef4444"),
        ]

        shelves = []
        shelf_id = 1
        for row in range(4):
            for col in range(5):
                shelves.append(
                    Shelf(
                        id=f"S-{shelf_id:03d}",
                        position=Position(8 + col * 2.5, 2 + row * 5),
                        capacity=50,
                        current_load=int(50 * (0.3 + 0.5 * ((row + col) % 3) / 2)),
                    )
                )
                shelf_id += 1

        robots = [
            RobotState(id="R-001", name="Nova Carter #1", position=Position(3, 10), battery=85.0, status="idle", temperature=38.5, speed=0.0),
            RobotState(id="R-002", name="Nova Carter #2", position=Position(12, 5), battery=62.0, status="moving", temperature=42.1, speed=1.2, current_task="pick-1"),
            RobotState(id="R-003", name="Nova Carter #3", position=Position(22, 15), battery=18.0, status="charging", temperature=35.0, speed=0.0),
        ]

        orders = [
            Order(id="ORD-001", items=[OrderItem("BOX-A1", 2, "S-003"), OrderItem("BOX-B2", 1, "S-007")], status="in_progress", priority=1),
            Order(id="ORD-002", items=[OrderItem("BOX-C3", 5, "S-012")], status="pending", priority=2),
            Order(id="ORD-003", items=[OrderItem("BOX-A1", 1, "S-003"), OrderItem("BOX-D4", 3, "S-018")], status="pending", priority=3),
        ]

        environment = {
            "ambient_temperature": 24.5,
            "humidity": 55.0,
            "air_quality_index": 42.0,
            "power_consumption_kw": 128.5,
        }

        return cls(
            zones=zones,
            shelves=shelves,
            robots=robots,
            orders=orders,
            environment=environment,
        )
