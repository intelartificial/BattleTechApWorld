from ..game_data import CAMPAIGN_MISSIONS, FINAL_MISSION, FLASHPOINTS, HEAVY_METAL_FLASHPOINTS, ITEMS
from ..items import STARTING_AMMO, STARTING_EQUIPMENT
from .bases import BattleTechTestBase


class TestDefault(BattleTechTestBase):
    def test_starting_items(self) -> None:
        names = {item.name for item in self.multiworld.precollected_items[self.player]}
        self.assertLessEqual(set(STARTING_EQUIPMENT), names)
        self.assertEqual(self.names_of_kind("campaign", True), [CAMPAIGN_MISSIONS[0]])
        flashpoints = self.names_of_kind("flashpoint", True)
        self.assertEqual(len(flashpoints), 1)
        self.assertLessEqual(FLASHPOINTS[flashpoints[0]].difficulty, 5)
        self.assertEqual(len(self.names_of_kind("pilot", True)), 4)
        weights = [ITEMS[name].weight_class for name in self.names_of_kind("mech", True)]
        self.assertEqual(sorted(weights), ["Heavy", "Light", "Medium", "Medium"])

    def test_pool(self) -> None:
        self.assertEqual(self.names_of_kind("ammo") + self.names_of_kind("ammo", True), [])
        self.assertEqual(len(self.names_of_kind("argo")), 30)
        self.assertTrue(self.names_of_kind("cash") + self.names_of_kind("loot_box"))
        pool = [item.name for item in self.multiworld.itempool if not item.filler]
        self.assertEqual(len(pool), len(set(pool)))
        precollected = {item.name for item in self.multiworld.precollected_items[self.player]}
        self.assertFalse(precollected.intersection(pool))

    def test_campaign_is_played_in_order(self) -> None:
        self.collect_by_name(CAMPAIGN_MISSIONS[2])
        self.assertFalse(self.can_reach_region(CAMPAIGN_MISSIONS[2]))
        self.collect_by_name(CAMPAIGN_MISSIONS[1])
        self.assertTrue(self.can_reach_region(CAMPAIGN_MISSIONS[2]))

    def test_showdown_is_last(self) -> None:
        self.collect_by_name([FINAL_MISSION, *CAMPAIGN_MISSIONS[1:15]])
        self.assertBeatable(False)
        self.collect_by_name(CAMPAIGN_MISSIONS[15])
        self.assertBeatable(True)


class TestShowdownRequirement(BattleTechTestBase):
    options = {"showdown_requirement": 5}

    def test_showdown_needs_five_missions(self) -> None:
        self.collect_by_name(CAMPAIGN_MISSIONS[1:5])
        self.assertBeatable(False)
        self.collect_by_name(FINAL_MISSION)
        self.assertBeatable(True)
        self.assertFalse(self.can_reach_region(CAMPAIGN_MISSIONS[5]))


class TestMinimum(BattleTechTestBase):
    options = {"flashpoint_count": 1, "ammo_sanity": False, "showdown_requirement": 1}

    def test_ammo_is_separate(self) -> None:
        self.assertCountEqual(self.names_of_kind("ammo", True), STARTING_AMMO)
        self.assertEqual(len(self.names_of_kind("ammo")), 11)


class TestFlashpointGoal(BattleTechTestBase):
    options = {"flashpoint_count": 10, "flashpoint_requirement": 3, "goal": "campaign_and_flashpoints"}

    def test_any_three_selected_flashpoints_are_needed(self) -> None:
        self.collect_by_name([*CAMPAIGN_MISSIONS, *HEAVY_METAL_FLASHPOINTS])
        # The random starting flashpoint may already count towards the goal.
        starting = self.names_of_kind("flashpoint", True)
        selected = [name for name in self.world.goal_flashpoints if name not in starting]
        missing = 3 - (len(self.world.goal_flashpoints) - len(selected))
        self.assertEqual(len(self.world.goal_flashpoints), 10)
        self.collect([self.world.create_item(name) for name in selected[-missing + 1:]])
        self.assertBeatable(False)
        self.collect(self.world.create_item(selected[0]))
        self.assertBeatable(True)


class TestMaximumFlashpointGoal(BattleTechTestBase):
    options = {"flashpoint_count": 28, "flashpoint_requirement": 28, "goal": "campaign_and_flashpoints"}


    def test_harder_flashpoints_are_expected_later(self) -> None:
        # Every flashpoint is part of this seed. "Showdown" is not needed for any of them.
        self.collect([self.world.create_item(name) for name in FLASHPOINTS])
        for completed in range(1, len(CAMPAIGN_MISSIONS)):
            hardest = next(d for m, d in ((12, 10), (9, 8), (6, 7), (3, 6), (0, 5)) if completed >= m)
            for name, data in FLASHPOINTS.items():
                with self.subTest(name, completed=completed):
                    self.assertEqual(self.can_reach_region(name), data.difficulty <= hardest)
            self.collect(self.world.create_item(CAMPAIGN_MISSIONS[completed]))


class TestFlashpointRequirementIsLimited(BattleTechTestBase):
    options = {"flashpoint_count": 2, "flashpoint_requirement": 28, "goal": "campaign_and_flashpoints"}

    def test_requirement_is_lowered(self) -> None:
        slot_data = self.world.fill_slot_data()
        self.assertEqual(slot_data["goal_flashpoint_count"], 2)
        self.assertEqual(slot_data["flashpoint_requirement"], 2)


class TestHeavyMetalGoal(BattleTechTestBase):
    options = {"goal": "campaign_and_heavy_metal"}

    def test_heavy_metal_is_needed(self) -> None:
        self.collect_by_name(CAMPAIGN_MISSIONS)
        self.assertBeatable(False)
        self.collect_by_name(HEAVY_METAL_FLASHPOINTS)
        self.assertBeatable(True)
