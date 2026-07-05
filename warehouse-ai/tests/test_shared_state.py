from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from simulator.robot_workflow import RobotPhase, SimulationEngine
from simulator.shared_state import (
    SharedStateError,
    read_state,
    shared_state_from_workflow,
    write_state,
)


class SharedStateTests(unittest.TestCase):
    def test_workflow_state_round_trips_through_json(self) -> None:
        engine = SimulationEngine()
        engine.tick(delta_seconds=0.25)
        expected = shared_state_from_workflow(engine.state)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "robot_state.json"
            write_state(expected, path)
            actual = read_state(path)

        self.assertEqual(actual, expected)
        self.assertEqual(actual.phase, RobotPhase.RECEIVE_ORDER.value)

    def test_missing_state_file_returns_none(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.json"

            self.assertIsNone(read_state(path))

    def test_invalid_state_file_raises_typed_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "robot_state.json"
            path.write_text(json.dumps({"robot_id": "R-001"}), encoding="utf-8")

            with self.assertRaises(SharedStateError):
                read_state(path)


if __name__ == "__main__":
    unittest.main()
