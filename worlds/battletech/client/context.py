import asyncio
import logging
from argparse import Namespace
from typing import TYPE_CHECKING, Any

from CommonClient import ClientCommandProcessor, CommonContext, gui_enabled, server_loop
from NetUtils import ClientStatus

from .bridge import ModBridge
from .protocol import (
    PROTOCOL_VERSION, describe_item, get_location_ids, is_without_location, parse_checks, parse_identity,
)

if TYPE_CHECKING:
    from kvui import GameManager

logger = logging.getLogger("Client")


class BattleTechCommandProcessor(ClientCommandProcessor):
    ctx: "BattleTechContext"

    def _cmd_game(self) -> bool:
        """Show whether the game is connected."""
        self.output(self.ctx.describe_game())
        return True


class BattleTechContext(CommonContext):
    game = "BATTLETECH"
    items_handling = 0b111
    command_processor = BattleTechCommandProcessor

    def __init__(self, server_address: str | None, password: str | None, port: int) -> None:
        super().__init__(server_address, password)
        self.bridge = ModBridge(port, self.on_game_connected, self.on_game_message, self.on_game_disconnected)
        self.slot_data: dict[str, Any] | None = None
        """None while not connected to a room."""

        self.game_ready = False
        """Whether a game with a compatible mod is connected."""
        self.sent_room: tuple[str, int, int] | None = None
        self.sent_item_count = 0

        self.save_identity: tuple[str, int, int] | None = None
        """The slot of the save that is loaded in the game."""
        self.save_slot_name = ""
        self.save_checks: set[str] = set()
        self.save_goal = False
        self.reported_problems: set[str] = set()

    # Archipelago server

    async def server_auth(self, password_requested: bool = False) -> None:
        await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def on_package(self, cmd: str, args: dict[str, Any]) -> None:
        if cmd == "Connected":
            self.slot_data = args["slot_data"]
            self.watcher_event.set()
        elif cmd == "ReceivedItems" and args["index"] == 0:
            # The server sent everything again.
            self.sent_item_count = 0
            self.watcher_event.set()

    async def connection_closed(self) -> None:
        self.slot_data = None
        await super().connection_closed()
        self.watcher_event.set()

    @property
    def room_identity(self) -> tuple[str, int, int] | None:
        if self.slot_data is None or self.server_seed_name is None or self.team is None or self.slot is None:
            return None
        return self.server_seed_name, self.team, self.slot

    # Game

    def on_game_connected(self) -> None:
        self.game_ready = False
        self.bridge.send({"type": "hello", "protocol": PROTOCOL_VERSION})

    def on_game_disconnected(self) -> None:
        if self.game_ready:
            logger.info("The game was disconnected.")
        self.game_ready = False
        self.set_save(None)

    def on_game_message(self, message: dict[str, Any]) -> None:
        kind = message.get("type")
        if kind == "hello":
            if message.get("protocol") != PROTOCOL_VERSION:
                logger.error("The mod in the game does not fit this client. Update both to their latest version.")
                return
            logger.info("The game is connected.")
            self.game_ready = True
            self.sent_room = None
            self.bridge.send({"type": "room", "room": None})
        elif not self.game_ready:
            return
        elif kind == "state":
            self.set_save(message.get("save"))
        elif kind == "checks":
            if self.save_identity is None or parse_identity(message.get("identity")) != self.save_identity:
                return
            self.save_checks.update(parse_checks(message.get("checks")))
            self.save_goal = self.save_goal or message.get("goal") is True
        elif kind == "sync":
            self.sent_item_count = 0
        # Anything else is ignored, so that new messages can be added without breaking older clients.
        self.watcher_event.set()

    def set_save(self, save: Any) -> None:
        self.save_identity = parse_identity(save.get("identity")) if isinstance(save, dict) else None
        self.save_checks = set()
        self.save_goal = False
        self.save_slot_name = ""
        if self.save_identity:
            self.save_checks.update(parse_checks(save.get("checks")))
            self.save_goal = save.get("goal") is True
            self.save_slot_name = str(save.get("slot_name", ""))

    def describe_game(self) -> str:
        if not self.game_ready:
            return "The game is not connected."
        if self.save_identity is None:
            return "The game is connected, but no Archipelago save is loaded."
        if self.room_identity is None:
            return f"The game is connected with a save of {self.save_slot_name}. Connect to the server to play."
        if self.save_identity != self.room_identity:
            return f"The loaded save belongs to {self.save_slot_name} in another room or slot. Nothing is exchanged."
        return "The game is connected, and its save belongs to this room."

    # Exchange

    async def exchange(self) -> None:
        """Bring the game and the server up to date. Does nothing if there is no news."""
        room = self.room_identity
        if self.game_ready:
            if self.sent_room != room:
                self.sent_room = room
                self.sent_item_count = 0
                self.bridge.send({"type": "room", "room": room and {
                    "identity": dict(zip(("seed", "team", "slot"), room)),
                    "slot_name": self.player_names.get(self.slot, ""),
                    "slot_data": self.slot_data,
                }})
            if room and len(self.items_received) > self.sent_item_count:
                items = self.items_received[self.sent_item_count:]
                self.bridge.send({
                    "type": "items",
                    "start": self.sent_item_count,
                    "items": [describe_item(item, self.player_names) for item in items],
                })
                self.sent_item_count = len(self.items_received)

        if room is None or self.save_identity is None:
            return
        if self.save_identity != room:
            self.report_once(self.describe_game())
            return
        locations: set[int] = set()
        for check in self.save_checks:
            found = get_location_ids(check)
            locations |= found
            if not found and not is_without_location(check):
                self.report_once(f"There is no location for {check!r}.")
        await self.check_locations(locations)
        if self.save_goal and not self.finished_game:
            self.finished_game = True
            await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])

    def report_once(self, problem: str) -> None:
        if problem not in self.reported_problems:
            self.reported_problems.add(problem)
            logger.warning(problem)

    async def exchange_loop(self) -> None:
        while not self.exit_event.is_set():
            await self.watcher_event.wait()
            self.watcher_event.clear()
            try:
                await self.exchange()
            except Exception:
                logger.exception("Could not exchange data with the game.")

    def make_gui(self) -> "type[GameManager]":
        ui = super().make_gui()
        ui.base_title = "Archipelago BATTLETECH Client"
        return ui


async def main(args: Namespace) -> None:
    ctx = BattleTechContext(args.connect, args.password, args.mod_port)
    ctx.auth = args.name
    try:
        await ctx.bridge.start()
        logger.info("Waiting for the game. Start BATTLETECH with the BattleTechArchipelago mod.")
    except OSError as e:
        logger.error(f"The game cannot connect, because port {args.mod_port} is not available. "
                     f"Is another BATTLETECH Client open? ({e})")
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
    exchange_task = asyncio.create_task(ctx.exchange_loop(), name="game exchange")

    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()

    await ctx.exit_event.wait()
    exchange_task.cancel()
    await ctx.bridge.stop()
    await ctx.shutdown()
