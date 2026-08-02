"""Deterministic seven-step robot fulfillment workflow for the PoC."""

from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
import math

Position3D = tuple[float, float, float]


class RobotPhase(str, Enum):
    RECEIVE_ORDER = "receive_order"
    CONFIRM_ITEM = "confirm_item"
    FIND_LOCATION = "find_location"
    PICK = "pick"
    PACK = "pack"
    LABEL = "label"
    MOVE_TO_SHIPPING = "move_to_shipping"
    IDLE = "idle"
    RETURN_TO_CHARGING = "return_to_charging_station"


WORKFLOW_PHASES: tuple[RobotPhase, ...] = (
    RobotPhase.RECEIVE_ORDER,
    RobotPhase.CONFIRM_ITEM,
    RobotPhase.FIND_LOCATION,
    RobotPhase.PICK,
    RobotPhase.PACK,
    RobotPhase.LABEL,
    RobotPhase.MOVE_TO_SHIPPING,
)

ZONE_POSITIONS: dict[RobotPhase, Position3D] = {
    RobotPhase.RECEIVE_ORDER: (3.0, 10.0, 0.0),
    RobotPhase.CONFIRM_ITEM: (3.0, 10.0, 0.0),
    RobotPhase.PACK: (22.0, 7.0, 0.0),
    RobotPhase.LABEL: (22.0, 13.0, 0.0),
    RobotPhase.MOVE_TO_SHIPPING: (27.5, 10.0, 0.0),
    RobotPhase.IDLE: (27.5, 10.0, 0.0),
    RobotPhase.RETURN_TO_CHARGING: (3.0, 2.0, 0.0),
}


@dataclass(frozen=True)
class WorkflowOrder:
    order_id: str
    sku: str
    quantity: int
    item_position: Position3D

    def __post_init__(self) -> None:
        if not self.order_id.strip() or not self.sku.strip():
            raise ValueError("order_id and sku must not be empty")
        if self.quantity <= 0:
            raise ValueError("quantity must be greater than zero")
        if len(self.item_position) != 3:
            raise ValueError("item_position must contain x, y, and z")


@dataclass(frozen=True)
class WorkflowState:
    robot_id: str
    phase: RobotPhase
    position: Position3D
    target_position: Position3D
    order: WorkflowOrder
    progress: float
    phase_progress: float
    completed_phases: tuple[RobotPhase, ...]
    cycle_complete: bool = False


class SimulationEngine:
    """Advance one robot through the seven fulfillment phases."""

    def __init__(
        self,
        order: WorkflowOrder | None = None,
        *,
        robot_id: str = "R-001",
        movement_speed: float = 3.0,
        phase_duration: float = 1.0,
    ) -> None:
        if movement_speed <= 0 or phase_duration <= 0:
            raise ValueError("movement_speed and phase_duration must be greater than zero")
        self._movement_speed = movement_speed
        self._phase_duration = phase_duration
        self._phase_elapsed = 0.0
        self._phase_start_distance = 0.0
        initial_order = order or WorkflowOrder("ORD-001", "BOX-A1", 1, (12.0, 5.0, 0.0))
        start = ZONE_POSITIONS[RobotPhase.RECEIVE_ORDER]
        self._state = WorkflowState(
            robot_id, RobotPhase.RECEIVE_ORDER, start, start, initial_order, 0.0, 0.0, ()
        )

    @property
    def state(self) -> WorkflowState:
        return self._state

    def submit_order(self, order: WorkflowOrder) -> WorkflowState:
        start = ZONE_POSITIONS[RobotPhase.RECEIVE_ORDER]
        self._phase_elapsed = 0.0
        self._phase_start_distance = 0.0
        self._state = WorkflowState(
            self._state.robot_id, RobotPhase.RECEIVE_ORDER, start, start, order, 0.0, 0.0, ()
        )
        return self._state

    def tick(self, delta_seconds: float = 1.0) -> WorkflowState:
        if delta_seconds <= 0:
            raise ValueError("delta_seconds must be greater than zero")
        if self._state.cycle_complete:
            return self._state
        target = self._target_for(self._state.phase)
        position, reached = self._move_toward(
            self._state.position, target, self._movement_speed * delta_seconds
        )
        if self._phase_start_distance == 0.0:
            self._phase_start_distance = math.dist(self._state.position, target)
        if reached:
            self._phase_elapsed += delta_seconds
        phase_progress = self._calculate_phase_progress(position, target)
        phase_index = WORKFLOW_PHASES.index(self._state.phase)
        self._state = replace(
            self._state,
            position=position,
            target_position=target,
            progress=min((phase_index + phase_progress) / len(WORKFLOW_PHASES), 1.0),
            phase_progress=phase_progress,
        )
        if reached and self._phase_elapsed >= self._phase_duration:
            self._advance_phase()
        return self._state

    def _advance_phase(self) -> None:
        current = self._state.phase
        completed = (*self._state.completed_phases, current)
        current_index = WORKFLOW_PHASES.index(current)
        self._phase_elapsed = 0.0
        self._phase_start_distance = 0.0
        if current_index == len(WORKFLOW_PHASES) - 1:
            self._state = replace(
                self._state,
                phase=RobotPhase.IDLE,
                target_position=ZONE_POSITIONS[RobotPhase.IDLE],
                progress=1.0,
                phase_progress=1.0,
                completed_phases=completed,
                cycle_complete=True,
            )
            return
        next_phase = WORKFLOW_PHASES[current_index + 1]
        next_target = self._target_for(next_phase)
        self._phase_start_distance = math.dist(self._state.position, next_target)
        self._state = replace(
            self._state,
            phase=next_phase,
            target_position=next_target,
            progress=(current_index + 1) / len(WORKFLOW_PHASES),
            phase_progress=0.0,
            completed_phases=completed,
        )

    def _target_for(self, phase: RobotPhase) -> Position3D:
        if phase in (RobotPhase.FIND_LOCATION, RobotPhase.PICK):
            return self._state.order.item_position
        return ZONE_POSITIONS[phase]

    def _calculate_phase_progress(self, position: Position3D, target: Position3D) -> float:
        remaining = math.dist(position, target)
        if self._phase_start_distance > 0.0:
            travel = 1.0 - min(remaining / self._phase_start_distance, 1.0)
            dwell = min(self._phase_elapsed / self._phase_duration, 1.0)
            return min(0.8 * travel + 0.2 * dwell, 1.0)
        return min(self._phase_elapsed / self._phase_duration, 1.0)

    @staticmethod
    def _move_toward(start: Position3D, target: Position3D, distance: float) -> tuple[Position3D, bool]:
        remaining = math.dist(start, target)
        if remaining == 0.0 or distance >= remaining:
            return target, True
        ratio = distance / remaining
        values = tuple(a + (b - a) * ratio for a, b in zip(start, target))
        return (values[0], values[1], values[2]), False
