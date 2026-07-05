from __future__ import annotations

from pathlib import Path
import unittest

from simulator.scene_config import SceneConfigError, load_scene_config


class SceneConfigTests(unittest.TestCase):
    def test_repository_scene_config_describes_required_room_zones(self) -> None:
        path = Path(__file__).parents[1] / "scenes" / "warehouse_scene.json"

        scene = load_scene_config(path)

        self.assertEqual(scene.floor.width, 30.0)
        self.assertEqual(scene.floor.length, 20.0)
        self.assertEqual(
            {zone.id for zone in scene.zones},
            {"receiving", "storage", "packing", "labeling", "shipping"},
        )
        self.assertEqual(scene.robot.start_position, (3.0, 10.0, 0.0))
        self.assertGreater(len(scene.shelves), 0)

    def test_missing_scene_file_raises_typed_error(self) -> None:
        with self.assertRaises(SceneConfigError):
            load_scene_config(Path("does-not-exist.json"))


if __name__ == "__main__":
    unittest.main()
