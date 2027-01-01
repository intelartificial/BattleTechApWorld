"""
Static game data, loaded from data/game_data.json.

That file is generated from the game's CSV exports by build_apworld_data.py in the BattleTechArchipelago repository.
Do not edit it by hand.
"""
import pkgutil
from typing import Any, NamedTuple

import orjson


class ItemData(NamedTuple):
    name: str
    id: int
    kind: str
    game_id: str
    weight_class: str = ""
    """Weight class of a 'Mech: Light, Medium, Heavy or Assault."""
    special: bool = False
    """Whether a 'Mech is a unique or LosTech variant."""
    starter: bool = False
    """Whether a pilot belongs to the starting crew of the base game."""
    ammo: tuple[str, ...] = ()
    """Game IDs of the ammunition boxes a weapon can use."""
    amount: int = 0
    """C-Bills granted by a cash item."""


class LocationData(NamedTuple):
    name: str
    id: int
    kind: str
    game_id: str
    parent: str = ""
    """Name of the campaign mission or flashpoint item that unlocks this location."""
    objective: str = ""
    """Contract objective, empty for mission completions and Argo upgrades."""


class FlashpointData(NamedTuple):
    name: str
    game_id: str
    heavy_metal: bool
    difficulty: int
    """The game's own rating, from 3 to 10."""
    path: tuple[str, ...]
    """Contract IDs of the longest path, whose locations are used."""


def _load() -> dict[str, Any]:
    raw = pkgutil.get_data(__name__, "data/game_data.json")
    assert raw is not None, "game_data.json is missing"
    return orjson.loads(raw)


_data = _load()

ITEMS: dict[str, ItemData] = {
    entry["name"]: ItemData(**{**entry, "ammo": tuple(entry.get("ammo", ()))}) for entry in _data["items"]
}
LOCATIONS: dict[str, LocationData] = {entry["name"]: LocationData(**entry) for entry in _data["locations"]}
FLASHPOINTS: dict[str, FlashpointData] = {
    entry["name"]: FlashpointData(**{**entry, "path": tuple(entry["path"])}) for entry in _data["flashpoints"]
}

CAMPAIGN_MISSIONS: tuple[str, ...] = tuple(_data["campaign"])
"""Names of the campaign mission items, in story order."""
FIRST_MISSION = CAMPAIGN_MISSIONS[0]
FINAL_MISSION = CAMPAIGN_MISSIONS[-1]

HEAVY_METAL_FLASHPOINTS = tuple(name for name, data in FLASHPOINTS.items() if data.heavy_metal)
SELECTABLE_FLASHPOINTS = tuple(name for name, data in FLASHPOINTS.items() if not data.heavy_metal)


def items_of_kind(*kinds: str) -> list[ItemData]:
    return [data for data in ITEMS.values() if data.kind in kinds]
