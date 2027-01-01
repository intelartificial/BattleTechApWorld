"""
Translates between Archipelago's IDs and the messages of the game's mod.

The protocol is described in docs/protocol.md in the BattleTechArchipelago repository. This module does not use the
network, so that it can be tested on its own.
"""
import re
from collections.abc import Iterable
from typing import Any

from NetUtils import NetworkItem

from ..game_data import FLASHPOINTS, ITEMS, LOCATIONS, LocationData

PROTOCOL_VERSION = 1
DEFAULT_PORT = 38295

STARTING_INVENTORY_LOCATION = -2
"""Location that the server uses for items that a player starts with."""

ITEMS_BY_ID = {data.id: data for data in ITEMS.values()}


def normalize_title(title: str) -> str:
    """Remove the differences between an objective's title in the game's files and in game_data.json."""
    return " ".join(re.sub(r"<[^>]*>", "", title).split()).casefold()


def _location_key(location: LocationData) -> tuple[str, ...]:
    if location.kind == "argo":
        return "argo", location.game_id
    if location.objective:
        return "objective", location.game_id, normalize_title(location.objective)
    return "mission", location.game_id


LOCATION_IDS = {_location_key(location): location.id for location in LOCATIONS.values()}

FLASHPOINT_LOCATION_IDS = {
    flashpoint.game_id: frozenset(location.id for location in LOCATIONS.values() if location.game_id in flashpoint.path)
    for flashpoint in FLASHPOINTS.values()
}
"""All locations of each flashpoint. Finishing it by any route sends them."""


def get_location_id(check: str) -> int | None:
    """Return the location of one of the mod's checks, or None if there is no location for it."""
    kind, _, rest = check.partition(":")
    if kind == "objective":
        contract, _, title = rest.partition(":")
        return LOCATION_IDS.get((kind, contract, normalize_title(title)))
    return LOCATION_IDS.get((kind, rest))


def get_location_ids(check: str) -> frozenset[int]:
    """Return all locations that one of the mod's checks sends."""
    kind, _, rest = check.partition(":")
    if kind == "flashpoint":
        return FLASHPOINT_LOCATION_IDS.get(rest, frozenset())
    location = get_location_id(check)
    return frozenset() if location is None else frozenset({location})


def is_without_location(check: str) -> bool:
    """Return whether a check normally has no location, because it belongs to a shorter route of a flashpoint."""
    kind, _, rest = check.partition(":")
    return kind in ("mission", "objective") and ("mission", rest.partition(":")[0]) not in LOCATION_IDS


def describe_item(item: NetworkItem, player_names: dict[int, str]) -> dict[str, Any]:
    """Build the mod's description of a received item."""
    message: dict[str, Any] = {
        "sender": player_names.get(item.player, ""),
        "starting": item.location == STARTING_INVENTORY_LOCATION,
    }
    data = ITEMS_BY_ID.get(item.item)
    if data is None:
        # It still has to be sent, because the mod counts the items.
        return {**message, "kind": "unknown", "game_id": "", "name": f"Unknown item {item.item}"}
    message.update(kind=data.kind, game_id=data.game_id, name=data.name)
    if data.amount:
        message["amount"] = data.amount
    if data.ammo:
        message["ammo"] = list(data.ammo)
    return message


def parse_identity(value: Any) -> tuple[str, int, int] | None:
    if not isinstance(value, dict):
        return None
    seed, team, slot = value.get("seed"), value.get("team"), value.get("slot")
    if isinstance(seed, str) and isinstance(team, int) and isinstance(slot, int):
        return seed, team, slot
    return None


def parse_checks(value: Any) -> Iterable[str]:
    return [check for check in value if isinstance(check, str)] if isinstance(value, list) else []
