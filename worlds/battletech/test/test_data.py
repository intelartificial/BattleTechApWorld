from unittest import TestCase

from ..game_data import CAMPAIGN_MISSIONS, FLASHPOINTS, HEAVY_METAL_FLASHPOINTS, LOCATIONS, SELECTABLE_FLASHPOINTS


class TestData(TestCase):
    def test_counts(self) -> None:
        self.assertEqual(len(CAMPAIGN_MISSIONS), 17)
        self.assertEqual(len(SELECTABLE_FLASHPOINTS), 28)
        self.assertEqual(len(HEAVY_METAL_FLASHPOINTS), 4)
        self.assertEqual(sum(data.kind == "argo" for data in LOCATIONS.values()), 30)

    def test_difficulties(self) -> None:
        self.assertEqual({data.difficulty for data in FLASHPOINTS.values()}, set(range(3, 11)))
        self.assertTrue(any(FLASHPOINTS[name].difficulty <= 5 for name in HEAVY_METAL_FLASHPOINTS))

    def test_longest_path_is_used(self) -> None:
        expected = {
            "Flashpoint: White Lies": 3,  # branch B is longer than branch A
            "Flashpoint: The Long Hunt": 4,  # branch C continues branches A and B
            "Flashpoint: Double Agent": 2,  # branches A, B and C are alternatives
            "Flashpoint: Prototype": 4,  # no branches
        }
        for name, length in expected.items():
            with self.subTest(name):
                self.assertEqual(len(FLASHPOINTS[name].path), length)

    def test_every_mission_has_completion_and_objective(self) -> None:
        contracts = {data.game_id for data in LOCATIONS.values() if data.kind != "argo"}
        for contract in contracts:
            with self.subTest(contract):
                objectives = [data.objective for data in LOCATIONS.values() if data.game_id == contract]
                self.assertEqual(objectives.count(""), 1)
                self.assertGreater(len(objectives), 1)
