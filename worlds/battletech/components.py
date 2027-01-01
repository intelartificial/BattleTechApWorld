from worlds.LauncherComponents import Component, Type, components, launch


def run_client(*args: str) -> None:
    # Imported here, so that the client's code is only loaded when it is used.
    from .client.launch import launch_client

    launch(launch_client, name="BATTLETECH Client", args=args)


components.append(
    Component(
        "BATTLETECH Client",
        func=run_client,
        game_name="BATTLETECH",
        component_type=Type.CLIENT,
        supports_uri=True,
        description="Connect BATTLETECH to an Archipelago room.",
    )
)
