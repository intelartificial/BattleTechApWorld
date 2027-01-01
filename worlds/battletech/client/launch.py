import asyncio

import colorama

import Utils
from CommonClient import get_base_parser, handle_url_arg

from .protocol import DEFAULT_PORT


def launch_client(*args: str) -> None:
    from .context import main

    parser = get_base_parser("Connects BATTLETECH to an Archipelago room.")
    parser.add_argument("--name", default=None, help="Slot name to connect as.")
    parser.add_argument("--mod-port", type=int, default=DEFAULT_PORT,
                        help="Port for the game on this computer. The mod's settings need the same port.")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    launch_args = handle_url_arg(parser.parse_args(args))

    Utils.init_logging("BattleTechClient", exception_logger="Client")
    colorama.just_fix_windows_console()
    asyncio.run(main(launch_args))
    colorama.deinit()
