# BATTLETECH world: project context

Read this before changing the world. It is meant for people and for AI assistants: to start a new discussion, give the
assistant this file and `CONTEXT.md` of the
[BattleTechArchipelago](https://github.com/intelartificial/BattleTechArchipelago) repository, then describe what you want
to add. That file has the decisions about the game itself and the steps that involve the mod. Update both when a decision
changes.

## Overview

Only `worlds/battletech` belongs to this project. The rest of the repository is Archipelago and should stay unchanged.

| File | Content |
|---|---|
| `data/game_data.json` | All items, locations, campaign missions and flashpoints. Generated, do not edit. |
| `game_data.py` | Loads that file |
| `options.py`, `world.py` | Options, choice of flashpoints, slot data |
| `items.py` | Classifications, starting items, item pool |
| `locations.py` | One region for each campaign mission and flashpoint, events for the goal |
| `rules.py` | Logic |
| `client/` | The BATTLETECH Client: `context.py` (Archipelago), `bridge.py` (connection to the mod), `protocol.py` (IDs and messages) |
| `docs/` | Player guides |
| `test/` | Tests |

## Data and IDs

- `game_data.json` comes from the CSV files and `ApWorld/build_apworld_data.py` in the BattleTechArchipelago repository. Run
  the script again after changing them. By default it expects both repositories next to each other.
- The script keeps the IDs of everything that is already in the file. An entry that is removed loses its ID, and a new
  entry of the same kind can get it. Do not mix versions of the world within one room.
- First IDs of items: campaign 1000, flashpoint 2000, weapon 3000, gear 4000, ammo 5000, mech 6000, pilot 7000, argo 8000,
  cash 9000, loot box 9500. Locations: campaign 10000, flashpoint 20000, argo 30000.

## Decisions

### Flashpoints

- The 4 Heavy Metal flashpoints are always included. `flashpoint_count` more are selected at random from the other 28.
- The locations are those of the longest route: most missions, then most objectives, then the first branch.
- Difficulty is the game's own rating (3 to 10). The starting flashpoint has at most 5.
- The logic expects harder ones later: difficulty 6 after 3 campaign missions, 7 after 6, 8 after 9, 9 and 10 after 12. The
  mod does not enforce this, so players can go early. It also applies with a low Showdown Requirement.

### Campaign and goal

- Missions are played in order, so each one needs the items of all earlier ones. Showdown needs its own item and the first
  `showdown_requirement` missions.
- Goals: Showdown alone, with the 4 Heavy Metal flashpoints, or with `flashpoint_requirement` of the selected ones. If that
  is more than were selected, it is lowered.

### Items

- Only campaign missions and flashpoints are progression. Equipment, 'Mechs, pilots and Argo upgrades are useful, C-Bills
  and loot boxes are filler.
- Starting items: Medium Laser, SRM2, LRM5, AC/2, Standard Heat Sink, 1 light, 2 medium and 1 heavy 'Mech (no special
  variants), 4 pilots (the original crew is more likely), the Tutorial and one flashpoint. With `ammo_sanity` off, also
  the ammunition of these weapons.
- All Argo upgrades are always in the pool. Buying one only sends its check, so the benefits have to come from somewhere.
  Ammunition is always in the pool if `ammo_sanity` is off.
- 20% of the other places are filler, of which 60% are C-Bills. The rest is a random selection of weapons, gear, 'Mechs and
  pilots, because there are far more of them than locations.
- The pilots Shoe and Trigger are unfinished test pilots of the game and are left out.

### Client

- It ships inside the `.apworld` and is based on `CommonClient`.
- It only accepts connections from the same computer.
- It exchanges nothing if the save and the room have a different seed, team or slot.
- Checks without a location are normal for the shorter routes of a flashpoint. Any others are logged once.

## How to add something

- **An item of an existing kind:** change the CSV files or the generator, and run it.
- **A kind of item:** also add it to `CLASSIFICATIONS`, `GROUP_NAMES` and `create_all_items` in `items.py`. Extra data needs a
  field in `ItemData` and a line in `describe_item` in `client/protocol.py`.
- **A location of an existing kind:** change the CSV files or the generator, and run it. The item pool grows by itself.
- **A kind of location:** also add it to `LOCATION_NAME_GROUPS` in `locations.py`, and to `_location_key` and
  `get_location_id` in `client/protocol.py`. Locations without a `parent` are available from the start.
- **An option:** add it to `BattleTechOptions` and `option_groups` in `options.py`, and to `fill_slot_data` in `world.py` if
  the mod needs it.

Then update the tests, the player guides and `world_version` in `archipelago.json`. New kinds also need a change in the mod.

## Testing and building

Run these in the root of the repository. `SKIP_REQUIREMENTS_UPDATE=1` avoids installing the packages of other games. Some
unrelated worlds then print loading errors, which can be ignored.

- Tests: `python -m pytest worlds/battletech`
- Package: `python Launcher.py "Build APWorlds" -- "BATTLETECH"`. The result is `build/apworlds/battletech.apworld`. Install
  it and restart the Launcher.
- After changing the logic or the pool, generate many games with different options, including the smallest and largest
  numbers of flashpoints.
