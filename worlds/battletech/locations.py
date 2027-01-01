from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from BaseClasses import ItemClassification, Location, Region

from .game_data import CAMPAIGN_MISSIONS, LOCATIONS
from .items import BattleTechItem

if TYPE_CHECKING:
    from .world import BattleTechWorld

LOCATION_NAME_TO_ID = {name: data.id for name, data in LOCATIONS.items()}

LOCATION_NAME_GROUPS: dict[str, set[str]] = {
    group: {name for name, data in LOCATIONS.items() if data.kind == kind}
    for group, kind in (("Campaign", "campaign"), ("Flashpoints", "flashpoint"), ("Argo Upgrades", "argo"))
}

VICTORY = "Victory"
FLASHPOINT_COMPLETED = "Flashpoint Completed"
"""Event item that counts the completed flashpoints for the goal."""


class BattleTechLocation(Location):
    game = "BATTLETECH"


def create_regions(world: BattleTechWorld) -> None:
    """Create one region for every campaign mission and active flashpoint, all connected to the origin region."""
    locations: dict[str, dict[str, int | None]] = defaultdict(dict)
    for name, data in LOCATIONS.items():
        locations[data.parent][name] = data.id

    menu = Region(world.origin_region_name, world.player, world.multiworld)
    menu.add_locations(locations[""], BattleTechLocation)  # Argo upgrades
    world.multiworld.regions.append(menu)

    for name in (*CAMPAIGN_MISSIONS, *world.flashpoints):
        region = Region(name, world.player, world.multiworld)
        region.add_locations(locations[name], BattleTechLocation)
        world.multiworld.regions.append(region)
        menu.connect(region, name)

    for name in world.goal_flashpoints:
        add_event(world, world.get_region(name), f"{name} Completed", FLASHPOINT_COMPLETED)
    add_event(world, menu, VICTORY, VICTORY)


def add_event(world: BattleTechWorld, region: Region, location_name: str, item_name: str) -> None:
    location = BattleTechLocation(world.player, location_name, None, region)
    location.place_locked_item(BattleTechItem(item_name, ItemClassification.progression, None, world.player))
    region.locations.append(location)
