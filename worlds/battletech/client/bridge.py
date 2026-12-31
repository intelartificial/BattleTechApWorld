"""The local connection that the game's mod uses. It is only reachable from the same computer."""
import asyncio
import json
import logging
from collections.abc import Callable
from typing import Any

logger = logging.getLogger("Client")

MAX_LINE_LENGTH = 16 * 1024 * 1024


class ModBridge:
    """Exchanges messages with the mod, one JSON object per line. Only the newest connection is used."""

    def __init__(self, port: int, on_connect: Callable[[], None], on_message: Callable[[dict[str, Any]], None],
                 on_disconnect: Callable[[], None]) -> None:
        self.port = port
        self.on_connect = on_connect
        self.on_message = on_message
        self.on_disconnect = on_disconnect
        self._server: asyncio.Server | None = None
        self._writer: asyncio.StreamWriter | None = None

    async def start(self) -> None:
        """Raises OSError if the port cannot be used."""
        self._server = await asyncio.start_server(self._handle, "127.0.0.1", self.port, limit=MAX_LINE_LENGTH)
        self.port = self._server.sockets[0].getsockname()[1]

    async def stop(self) -> None:
        if self._server:
            self._server.close()
            self._server = None
        if self._writer:
            self._writer.close()

    def send(self, message: dict[str, Any]) -> None:
        if self._writer:
            self._writer.write(json.dumps(message, ensure_ascii=False).encode() + b"\n")

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        if self._writer:
            self._writer.close()
            self.on_disconnect()
        self._writer = writer
        self.on_connect()
        try:
            while line := await reader.readline():
                if self._writer is not writer:
                    return
                self._handle_line(line)
        except (OSError, ValueError) as e:
            # ValueError means that a line was too long.
            logger.debug("The connection to the game failed: %s", e)
        finally:
            writer.close()
            if self._writer is writer:
                self._writer = None
                self.on_disconnect()

    def _handle_line(self, line: bytes) -> None:
        try:
            message = json.loads(line)
        except ValueError:
            message = None
        if not isinstance(message, dict):
            logger.warning("Ignored an invalid message from the game.")
            return
        try:
            self.on_message(message)
        except Exception:
            logger.exception("Could not handle a message from the game.")
