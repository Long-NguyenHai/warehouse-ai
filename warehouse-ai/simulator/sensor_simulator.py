"""Sensor data simulator — generates real-time telemetry for the Digital Twin."""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field, replace
from typing import Any

from .warehouse_model import Order, Position, RobotState, WarehouseModel


@dataclass
class SensorReading:
    """A single sensor reading with timestamp."""
    sensor_id: str
    sensor_type: str
    value: float
    unit: str
    timestamp: float = field(default_factory=time.time)


@dataclass
class SimulationTick:
    """The result of one simulation step."""
    tick: int
    timestamp: float
    warehouse: WarehouseModel
    sensor_readings: list[SensorReading]
    events: list[str]


class SensorSimulator:
    """Generate realistic warehouse sensor data over time.

    This simulates:
    - Robot position changes (movement along paths)
    - Battery drain / charging
    - Temperature fluctuations (ambient + robot motors)
    - Order progress
    - Environment changes
    """

    def __init__(self, warehouse: WarehouseModel | None = None, tick_interval: float = 1.0) -> None:
        self._warehouse = warehouse or WarehouseModel.create_default()
        self._tick_interval = tick_interval
        self._tick_count = 0
        self._start_time = time.time()
        self._rng = random.Random(42)

    @property
    def warehouse(self) -> WarehouseModel:
        return self._warehouse

    @property
    def tick_count(self) -> int:
        return self._tick_count

    def step(self) -> SimulationTick:
        """Advance the simulation by one tick and return updated state."""
        self._tick_count += 1
        readings: list[SensorReading] = []
        events: list[str] = []

        # Update robots
        new_robots: list[RobotState] = []
        for robot in self._warehouse.robots:
            updated, robot_readings, robot_events = self._update_robot(robot)
            new_robots.append(updated)
            readings.extend(robot_readings)
            events.extend(robot_events)

        # Update environment
        new_env = self._update_environment()
        env_readings = self._read_environment(new_env)
        readings.extend(env_readings)

        # Update orders
        new_orders = self._update_orders()

        self._warehouse = WarehouseModel(
            name=self._warehouse.name,
            floor_width=self._warehouse.floor_width,
            floor_length=self._warehouse.floor_length,
            zones=self._warehouse.zones,
            shelves=self._warehouse.shelves,
            robots=new_robots,
            orders=new_orders,
            environment=new_env,
        )

        return SimulationTick(
            tick=self._tick_count,
            timestamp=time.time(),
            warehouse=self._warehouse,
            sensor_readings=readings,
            events=events,
        )

    def _update_robot(self, robot: RobotState) -> tuple[RobotState, list[SensorReading], list[str]]:
        readings: list[SensorReading] = []
        events: list[str] = []

        new_x = robot.position.x
        new_y = robot.position.y
        new_battery = robot.battery
        new_temp = robot.temperature
        new_speed = robot.speed
        new_status = robot.status

        if robot.status == "moving":
            # Move robot in a path-like pattern
            angle = self._tick_count * 0.1 + hash(robot.id) * 0.5
            new_x += math.cos(angle) * 0.3
            new_y += math.sin(angle) * 0.2
            new_x = max(1, min(self._warehouse.floor_width - 1, new_x))
            new_y = max(1, min(self._warehouse.floor_length - 1, new_y))
            new_speed = 0.8 + self._rng.random() * 0.8
            new_battery -= 0.15 + self._rng.random() * 0.1
            new_temp += self._rng.uniform(-0.3, 0.5)

        elif robot.status == "charging":
            new_battery = min(100.0, new_battery + 0.5)
            new_temp -= 0.1
            new_speed = 0.0
            if new_battery >= 95.0:
                new_status = "idle"
                events.append(f"🔋 {robot.name} fully charged → idle")

        elif robot.status == "idle":
            new_battery -= 0.02
            new_temp += self._rng.uniform(-0.2, 0.1)
            new_speed = 0.0
            # Randomly start a task
            if self._rng.random() < 0.05:
                new_status = "moving"
                events.append(f"🚀 {robot.name} started moving")

        elif robot.status == "picking":
            new_battery -= 0.2
            new_temp += self._rng.uniform(0, 0.3)
            new_speed = 0.0
            if self._rng.random() < 0.1:
                new_status = "moving"
                events.append(f"📦 {robot.name} completed pick → moving")

        # Battery alert
        if new_battery < 20.0 and robot.status != "charging":
            new_status = "charging"
            events.append(f"⚠️ {robot.name} battery low ({new_battery:.1f}%) → charging")

        new_temp = max(30.0, min(60.0, new_temp))
        new_battery = max(0.0, min(100.0, new_battery))

        readings.append(SensorReading(f"{robot.id}-battery", "battery", new_battery, "%"))
        readings.append(SensorReading(f"{robot.id}-temp", "temperature", new_temp, "°C"))
        readings.append(SensorReading(f"{robot.id}-speed", "speed", new_speed, "m/s"))

        updated = RobotState(
            id=robot.id,
            name=robot.name,
            position=Position(round(new_x, 2), round(new_y, 2)),
            battery=round(new_battery, 2),
            status=new_status,
            temperature=round(new_temp, 2),
            speed=round(new_speed, 2),
            current_task=robot.current_task,
            payload_weight=robot.payload_weight,
        )
        return updated, readings, events

    def _update_environment(self) -> dict[str, float]:
        env = dict(self._warehouse.environment)
        t = self._tick_count * 0.01

        env["ambient_temperature"] = 24.0 + 2.0 * math.sin(t) + self._rng.uniform(-0.3, 0.3)
        env["humidity"] = 55.0 + 5.0 * math.cos(t * 0.7) + self._rng.uniform(-1, 1)
        env["air_quality_index"] = max(10, 42.0 + 8.0 * math.sin(t * 1.3) + self._rng.uniform(-2, 2))
        env["power_consumption_kw"] = 120.0 + 20.0 * abs(math.sin(t * 0.5)) + self._rng.uniform(-5, 5)

        return {k: round(v, 2) for k, v in env.items()}

    def _read_environment(self, env: dict[str, float]) -> list[SensorReading]:
        return [
            SensorReading("ENV-TEMP", "temperature", env.get("ambient_temperature", 24.0), "°C"),
            SensorReading("ENV-HUM", "humidity", env.get("humidity", 55.0), "%"),
            SensorReading("ENV-AQI", "air_quality", env.get("air_quality_index", 42.0), "AQI"),
            SensorReading("ENV-PWR", "power", env.get("power_consumption_kw", 128.0), "kW"),
        ]

    def _update_orders(self) -> list[Order]:
        new_orders: list[Order] = []
        for order in self._warehouse.orders:
            if order.status == "in_progress" and self._rng.random() < 0.02:
                new_orders.append(Order(id=order.id, items=order.items, status="completed", priority=order.priority))
            elif order.status == "pending" and self._rng.random() < 0.03:
                new_orders.append(Order(id=order.id, items=order.items, status="in_progress", priority=order.priority))
            else:
                new_orders.append(order)
        return new_orders
