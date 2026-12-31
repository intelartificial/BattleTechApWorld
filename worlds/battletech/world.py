from collections.abc import Mapping
from typing import Any

from worlds.AutoWorld import World

from . import items, locations, rules
from .game_data import FLASHPOINTS, HEAVY_METAL_FLASHPOINTS, SELECTABLE_FLASHPOINTS
from .options import BattleTechOptions, Goal
from .web_world import BattleTechWebWorld


class BattleTechWorld(World):
    """
    BATTLETECH is a turn-based tactical game set in the year 3025. Lead a mercenary company of 'Mechs and MechWarriors,
    repair your DropShip, the Argo, and help Lady Kamea Arano to reclaim her throne.
    """

    game = "BATTLETECH"
    web = BattleTechWebWorld()
    options_dataclass = BattleTechOptions
    options: BattleTechOptions

    item_name_to_id = items.ITEM_NAME_TO_ID
    location_name_to_id = locations.LOCATION_NAME_TO_ID
    item_name_groups = items.ITEM_NAME_GROUPS
    location_name_groups = locations.LOCATION_NAME_GROUPS

    flashpoints: list[str]
    """Names of the flashpoints in this seed: the randomly selected ones, followed by those from Heavy Metal."""
    goal_flashpoints: list[str]
    """Names of the flashpoints that count towards the goal."""
    goal_flashpoint_count: int
    """How many of the goal flashpoints have to be completed."""

    def generate_early(self) -> None:
        selected = self.random.sample(SELECTABLE_FLASHPOINTS, self.options.flashpoint_count.value)
        self.flashpoints = [*selected, *HEAVY_METAL_FLASHPOINTS]

        # No more flashpoints can be required than were selected.
        requirement = self.options.flashpoint_requirement
        requirement.value = min(requirement.value, len(selected))

        self.goal_flashpoints = []
        self.goal_flashpoint_count = 0
        if self.options.goal == Goal.option_campaign_and_heavy_metal:
            self.goal_flashpoints = list(HEAVY_METAL_FLASHPOINTS)
            self.goal_flashpoint_count = len(HEAVY_METAL_FLASHPOINTS)
        elif self.options.goal == Goal.option_campaign_and_flashpoints:
            self.goal_flashpoints = selected
            self.goal_flashpoint_count = requirement.value

    def create_regions(self) -> None:
        locations.create_regions(self)

    def create_items(self) -> None:
        items.create_all_items(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_item(self, name: str) -> items.BattleTechItem:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return items.get_random_filler_item_name(self)

    def fill_slot_data(self) -> Mapping[str, Any]:
        return {
            **self.options.as_dict(
                "goal", "showdown_requirement", "flashpoint_requirement", "flashpoint_count", "ammo_sanity",
            ),
            "flashpoints": [FLASHPOINTS[name].game_id for name in self.flashpoints],
            "goal_flashpoints": [FLASHPOINTS[name].game_id for name in self.goal_flashpoints],
            "goal_flashpoint_count": self.goal_flashpoint_count,
        }
