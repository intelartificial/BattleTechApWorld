from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

from .game_data import CAMPAIGN_MISSIONS, FIRST_MISSION, FLASHPOINTS, ITEMS, ItemData, items_of_kind

if TYPE_CHECKING:
    from .world import BattleTechWorld

ITEM_NAME_TO_ID = {name: data.id for name, data in ITEMS.items()}

CLASSIFICATIONS = {
    "campaign": ItemClassification.progression,
    "flashpoint": ItemClassification.progression,
    "weapon": ItemClassification.useful,
    "gear": ItemClassification.useful,
    "ammo": ItemClassification.useful,
    "mech": ItemClassification.useful,
    "pilot": ItemClassification.useful,
    "argo": ItemClassification.useful,
    "cash": ItemClassification.filler,
    "loot_box": ItemClassification.filler,
}

GROUP_NAMES = {
    "campaign": ("Campaign Missions",),
    "flashpoint": ("Flashpoints",),
    "weapon": ("Weapons", "Equipment"),
    "gear": ("Equipment",),
    "ammo": ("Ammunition",),
    "mech": ("'Mechs",),
    "pilot": ("Pilots",),
    "argo": ("Argo Upgrades",),
    "cash": ("C-Bills",),
    "loot_box": ("Loot Boxes",),
}

STARTING_EQUIPMENT = ("Medium Laser", "SRM2", "LRM5", "AC/2", "Standard Heat Sink")
STARTING_AMMO = ("SRM Ammo", "LRM Ammo", "AC/2 Ammo")
STARTING_MECHS = {"Light": 1, "Medium": 2, "Heavy": 1}
STARTING_PILOTS = 4
STARTING_FLASHPOINT_MAX_DIFFICULTY = 5
STARTER_PILOT_WEIGHT = 10
"""How much more likely a pilot of the base game's starting crew is to be picked than any other pilot."""

FILLER_PERCENTAGE = 20
"""Share of the item pool, after progression items, that is reserved for C-Bills and loot boxes."""
CASH_PERCENTAGE = 60
"""Share of filler items that are C-Bills, the others are loot boxes."""


class BattleTechItem(Item):
    game = "BATTLETECH"


def create_item_name_groups() -> dict[str, set[str]]:
    groups: dict[str, set[str]] = defaultdict(set)
    for name, data in ITEMS.items():
        for group in GROUP_NAMES[data.kind]:
            groups[group].add(name)
        if data.kind == "mech":
            groups[f"{data.weight_class} 'Mechs"].add(name)
    return dict(groups)


ITEM_NAME_GROUPS = create_item_name_groups()


def create_item(world: BattleTechWorld, name: str) -> BattleTechItem:
    data = ITEMS[name]
    return BattleTechItem(name, CLASSIFICATIONS[data.kind], data.id, world.player)


def get_random_filler_item_name(world: BattleTechWorld) -> str:
    kind = "cash" if world.random.randrange(100) < CASH_PERCENTAGE else "loot_box"
    return world.random.choice(items_of_kind(kind)).name


def choose_starting_mechs(world: BattleTechWorld) -> list[str]:
    mechs: list[str] = []
    for weight_class, count in STARTING_MECHS.items():
        candidates = [m.name for m in items_of_kind("mech") if m.weight_class == weight_class and not m.special]
        mechs += world.random.sample(candidates, count)
    return mechs


def choose_starting_pilots(world: BattleTechWorld) -> list[str]:
    candidates = items_of_kind("pilot")
    chosen: list[str] = []
    for _ in range(STARTING_PILOTS):
        weights = [STARTER_PILOT_WEIGHT if pilot.starter else 1 for pilot in candidates]
        pilot: ItemData = world.random.choices(candidates, weights)[0]
        candidates.remove(pilot)
        chosen.append(pilot.name)
    return chosen


def choose_starting_flashpoint(world: BattleTechWorld) -> str:
    # Two of the Heavy Metal flashpoints are easy enough, so there is always a candidate.
    return world.random.choice([
        name for name in world.flashpoints if FLASHPOINTS[name].difficulty <= STARTING_FLASHPOINT_MAX_DIFFICULTY
    ])


def choose_starting_items(world: BattleTechWorld) -> list[str]:
    return [
        FIRST_MISSION,
        choose_starting_flashpoint(world),
        *STARTING_EQUIPMENT,
        *(() if world.options.ammo_sanity else STARTING_AMMO),
        *choose_starting_mechs(world),
        *choose_starting_pilots(world),
    ]


def create_all_items(world: BattleTechWorld) -> None:
    starting_items = choose_starting_items(world)
    for name in starting_items:
        world.push_precollected(world.create_item(name))

    def without_starting_items(names: list[str]) -> list[str]:
        return [name for name in names if name not in starting_items]

    progression = without_starting_items([*CAMPAIGN_MISSIONS, *world.flashpoints])
    # Argo upgrades and separate ammunition are always in the pool,
    # because buying an upgrade only sends a check and a weapon is useless without its ammunition.
    guaranteed = [data.name for data in items_of_kind("argo")]
    if not world.options.ammo_sanity:
        guaranteed += without_starting_items([data.name for data in items_of_kind("ammo")])

    slots = len(world.multiworld.get_unfilled_locations(world.player)) - len(progression)
    filler_count = slots * FILLER_PERCENTAGE // 100
    optional = without_starting_items([data.name for data in items_of_kind("weapon", "gear", "mech", "pilot")])
    # There is never room for every weapon, piece of gear, 'Mech and pilot, so a random selection is used.
    selected = world.random.sample(optional, slots - filler_count - len(guaranteed))

    names = progression + guaranteed + selected
    names += [world.get_filler_item_name() for _ in range(filler_count)]
    world.multiworld.itempool += [world.create_item(name) for name in names]
