from dataclasses import dataclass

from Options import Choice, DefaultOnToggle, OptionGroup, PerGameCommonOptions, Range

from .game_data import CAMPAIGN_MISSIONS, SELECTABLE_FLASHPOINTS


class Goal(Choice):
    """
    What you have to complete to win.

    Campaign: Complete the final campaign mission, "Showdown".
    Campaign and Heavy Metal: Complete "Showdown" and the 4 Heavy Metal flashpoints.
    Campaign and Flashpoints: Complete "Showdown" and a number of the randomly selected flashpoints.
    That number is set by Flashpoint Requirement.
    """

    display_name = "Goal"
    option_campaign = 0
    option_campaign_and_heavy_metal = 1
    option_campaign_and_flashpoints = 2
    default = option_campaign


class ShowdownRequirement(Range):
    """
    How many other campaign missions you must complete before "Showdown" can be played.
    You also need to receive the "Showdown" mission item.

    All other campaign missions must be completed in story order.
    With 16, "Showdown" is the last campaign mission, just like in the base game.
    """

    display_name = "Showdown Requirement"
    range_start = 1
    range_end = len(CAMPAIGN_MISSIONS) - 1
    default = range_end


class FlashpointCount(Range):
    """
    How many flashpoints are randomly selected to be part of the game.
    The 4 Heavy Metal flashpoints are always included and do not count towards this number.
    """

    display_name = "Number of Flashpoints"
    range_start = 1
    range_end = len(SELECTABLE_FLASHPOINTS)
    default = 10


class FlashpointRequirement(Range):
    """
    How many of the randomly selected flashpoints you must complete to win. You can choose which ones.
    The 4 Heavy Metal flashpoints do not count.

    Only used if the goal is Campaign and Flashpoints.
    If this is higher than the Number of Flashpoints, all selected flashpoints are required.
    """

    display_name = "Flashpoint Requirement"
    range_start = 1
    range_end = len(SELECTABLE_FLASHPOINTS)
    default = 5


class AmmoSanity(DefaultOnToggle):
    """
    On: Unlocking a weapon also unlocks its ammunition.
    Off: Ammunition boxes are separate items.
    """

    display_name = "Ammo Sanity"


@dataclass
class BattleTechOptions(PerGameCommonOptions):
    goal: Goal
    showdown_requirement: ShowdownRequirement
    flashpoint_requirement: FlashpointRequirement
    flashpoint_count: FlashpointCount
    ammo_sanity: AmmoSanity


option_groups = [
    OptionGroup("Goal", [Goal, ShowdownRequirement, FlashpointRequirement]),
    OptionGroup("Content", [FlashpointCount, AmmoSanity]),
]
