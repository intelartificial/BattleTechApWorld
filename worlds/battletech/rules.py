from __future__ import annotations

from typing import TYPE_CHECKING, Any

from rule_builder.rules import Has, HasAll, Rule

from .game_data import CAMPAIGN_MISSIONS, FINAL_MISSION, FLASHPOINTS
from .locations import FLASHPOINT_COMPLETED, VICTORY

if TYPE_CHECKING:
    from .world import BattleTechWorld

MISSIONS_BEFORE_DIFFICULTY = {6: 3, 7: 6, 8: 9, 9: 12, 10: 12}
"""How many campaign missions the logic expects to be completed before a flashpoint of each difficulty."""


def campaign_rule(world: BattleTechWorld, mission: str) -> Rule[Any]:
    """
    A campaign mission needs its own item and the previous mission to be completed.
    That mission has the same requirements, so in the end the items of all earlier missions are needed.
    """
    if mission == FINAL_MISSION:
        required = CAMPAIGN_MISSIONS[:world.options.showdown_requirement.value]
    else:
        required = CAMPAIGN_MISSIONS[:CAMPAIGN_MISSIONS.index(mission)]
    return HasAll(*required, mission)


def flashpoint_rule(flashpoint: str) -> Rule[Any]:
    """
    The game mod makes a flashpoint available as soon as its item is received.
    Harder ones are only expected later, when the player had time to build up a company, but can be played earlier.
    If the mod ever respects the game's own requirements, such as faction alliances, they belong here.
    """
    missions = MISSIONS_BEFORE_DIFFICULTY.get(FLASHPOINTS[flashpoint].difficulty, 0)
    return HasAll(*CAMPAIGN_MISSIONS[:missions], flashpoint)


def set_all_rules(world: BattleTechWorld) -> None:
    for mission in CAMPAIGN_MISSIONS:
        world.set_rule(world.get_entrance(mission), campaign_rule(world, mission))
    for flashpoint in world.flashpoints:
        world.set_rule(world.get_entrance(flashpoint), flashpoint_rule(flashpoint))

    goal = campaign_rule(world, FINAL_MISSION)
    if world.goal_flashpoints:
        goal &= Has(FLASHPOINT_COMPLETED, count=world.goal_flashpoint_count)
    world.set_rule(world.get_location(VICTORY), goal)
    world.set_completion_rule(Has(VICTORY))
