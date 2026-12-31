import asyncio
import json
from unittest import IsolatedAsyncioTestCase, TestCase

from NetUtils import NetworkItem

from ..client.bridge import ModBridge
from ..client.protocol import LOCATION_IDS, describe_item, get_location_id, get_location_ids, is_without_location
from ..game_data import FLASHPOINTS, ITEMS, LOCATIONS


class TestProtocol(TestCase):
    def test_every_location_has_its_own_check(self) -> None:
        self.assertEqual(len(LOCATION_IDS), len(LOCATIONS))

    def test_checks(self) -> None:
        for check, name in {
            "mission:Story_1A_Retreat_Default": "Campaign 01: Tutorial - Mission Complete",
            "objective:Story_1A_Retreat_Default:Tutorial": "Campaign 01: Tutorial - Tutorial",
            "argo:argoUpgrade_drive1": "Argo: Buy Drive Repairs",
        }.items():
            self.assertEqual(get_location_id(check), LOCATIONS[name].id)
        # The game's files contain formatting.
        self.assertIsNotNone(get_location_id("objective:Story_5_ServedCold_Default:The <i>Newgrange</i> must not escape"))

    def test_unknown_checks(self) -> None:
        for check in ("", "mission", "mission:nothing", "objective:Story_1A_Retreat_Default", "future:thing"):
            self.assertIsNone(get_location_id(check))

    def test_finished_flashpoints_send_their_whole_path(self) -> None:
        for name, flashpoint in FLASHPOINTS.items():
            expected = {location.id for location in LOCATIONS.values() if location.parent == name}
            self.assertGreaterEqual(len(expected), len(flashpoint.path))
            self.assertEqual(get_location_ids("flashpoint:" + flashpoint.game_id), expected)
        self.assertFalse(get_location_ids("flashpoint:nothing"))

    def test_only_missions_of_other_routes_are_without_location(self) -> None:
        self.assertTrue(is_without_location("mission:c_fp_allianceDavion_b1_rescue"))
        self.assertTrue(is_without_location("objective:c_fp_allianceDavion_b1_rescue:Something"))
        self.assertFalse(is_without_location("objective:Story_1A_Retreat_Default:Something"))
        self.assertFalse(is_without_location("argo:nothing"))

    def test_items(self) -> None:
        weapon = next(data for data in ITEMS.values() if data.ammo)
        item = describe_item(NetworkItem(weapon.id, 5, 2, 0), {2: "Someone"})
        self.assertEqual((item["kind"], item["game_id"], item["ammo"]), ("weapon", weapon.game_id, list(weapon.ammo)))
        self.assertEqual((item["sender"], item["starting"]), ("Someone", False))
        self.assertTrue(describe_item(NetworkItem(weapon.id, -2, 0, 0), {})["starting"])
        self.assertEqual(describe_item(NetworkItem(-5, 1, 1, 0), {})["kind"], "unknown")


class TestBridge(IsolatedAsyncioTestCase):
    async def test_bad_lines_and_reconnecting(self) -> None:
        events: asyncio.Queue = asyncio.Queue()
        bridge = ModBridge(0, lambda: events.put_nowait("connected"), events.put_nowait,
                           lambda: events.put_nowait("disconnected"))
        await bridge.start()
        self.addAsyncCleanup(bridge.stop)
        for _ in range(2):
            reader, writer = await asyncio.open_connection("127.0.0.1", bridge.port)
            self.assertEqual(await events.get(), "connected")
            with self.assertLogs("Client", "WARNING"):
                writer.write(b'nonsense\n[1]\n\xff\n{"type": "hello"}\n')
                self.assertEqual(await events.get(), {"type": "hello"})
            bridge.send({"type": "room"})
            self.assertEqual(json.loads(await reader.readline()), {"type": "room"})
            writer.close()
            self.assertEqual(await events.get(), "disconnected")
