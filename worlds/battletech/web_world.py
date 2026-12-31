from BaseClasses import Tutorial
from worlds.AutoWorld import WebWorld

from .options import option_groups


class BattleTechWebWorld(WebWorld):
    game = "BATTLETECH"
    theme = "stone"
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up BATTLETECH for MultiWorld.",
        "English",
        "setup_en.md",
        "setup/en",
        ["Intelartificial"],
    )]
    option_groups = option_groups
