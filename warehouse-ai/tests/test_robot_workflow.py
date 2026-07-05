from __future__ import annotations

import unittest

from simulator.robot_workflow import (
    RobotPhase,
    SimulationEngine,
    WorkflowOrder,
)


class SimulationEngineTests(unittest.TestCase):
    def test_robot_completes_all_seven_phases_in_order(self) -> None:
        engine = SimulationEngine(
            order=WorkflowOrder(
                order_id="ORD-TEST",
                sku="BOX-A1",
                quantity=1,
                item_position=(12.0, 5.0, 0.0),
            ),
            movement_speed=20.0,
            phase_duration=0.1,
        )

        visited: list[RobotPhase] = [engine.state.phase]
        for _ in range(100):
            state = engine.tick(delta_seconds=0.1)
            if state.phase != visited[-1]:
                visited.append(state.phase)
            if state.phase is RobotPhase.IDLE and state.cycle_complete:
                break

        self.assertEqual(
            visited,
            [
                RobotPhase.RECEIVE_ORDER,
                RobotPhase.CONFIRM_ITEM,
                RobotPhase.FIND_LOCATION,
                RobotPhase.PICK,
                RobotPhase.PACK,
                RobotPhase.LABEL,
                RobotPhase.MOVE_TO_SHIPPING,
                RobotPhase.IDLE,
            ],
        )
        self.assertTrue(engine.state.cycle_complete)
        self.assertEqual(engine.state.position, engine.state.target_position)
        self.assertEqual(engine.state.progress, 1.0)

    def test_tick_moves_without_overshooting_target(self) -> None:
        engine = SimulationEngine(
            movement_speed=1_000.0,
            phase_duration=1.0,
        )

        state = engine.tick(delta_seconds=1.0)

        self.assertEqual(state.position, state.target_position)
        self.assertGreaterEqual(state.phase_progress, 0.0)
        self.assertLessEqual(state.phase_progress, 1.0)

    def test_invalid_timing_configuration_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            SimulationEngine(movement_speed=0.0)

        with self.assertRaises(ValueError):
            SimulationEngine(phase_duration=-1.0)

    def test_submit_order_restarts_a_completed_cycle(self) -> None:
        engine = SimulationEngine(movement_speed=100.0, phase_duration=0.01)
        for _ in range(100):
            engine.tick(delta_seconds=0.1)
            if engine.state.cycle_complete:
                break

        engine.submit_order(
            WorkflowOrder(
                order_id="ORD-NEXT",
                sku="BOX-B2",
                quantity=2,
                item_position=(14.0, 10.0, 0.0),
            )
        )

        self.assertEqual(engine.state.phase, RobotPhase.RECEIVE_ORDER)
        self.assertEqual(engine.state.order.order_id, "ORD-NEXT")
        self.assertFalse(engine.state.cycle_complete)
        self.assertEqual(engine.state.progress, 0.0)


if __name__ == "__main__":
    unittest.main()
