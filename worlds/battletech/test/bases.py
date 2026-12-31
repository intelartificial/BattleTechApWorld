from test.bases import WorldTestBase

from ..world import BattleTechWorld


class BattleTechTestBase(WorldTestBase):
    game = "BATTLETECH"
    world: BattleTechWorld

    def names_of_kind(self, kind: str, precollected: bool = False) -> list[str]:
        from ..game_data import ITEMS

        items = self.multiworld.precollected_items[self.player] if precollected else self.multiworld.itempool
        return [item.name for item in items if ITEMS[item.name].kind == kind]
