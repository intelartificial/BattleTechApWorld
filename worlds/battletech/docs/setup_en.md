# BATTLETECH Setup Guide

## Required Software

* BATTLETECH 1.9.1 for PC, with the Flashpoint, Urban Warfare and Heavy Metal expansions. All three are required.
* [ModTek](https://github.com/BattletechModders/ModTek/releases) 4.5.2 or later
* The BATTLETECH Archipelago mod, from [its repository](https://github.com/intelartificial/BattleTechArchipelago)
* The [Archipelago launcher](https://github.com/ArchipelagoMW/Archipelago/releases)
* `battletech.apworld`

## Installing the Mod

The game folder is the one that contains `BattleTech.exe`. In Steam, right-click the game and select "Manage", then
"Browse local files".

1. Extract the ModTek zip into the game folder, so that it contains a `Mods` folder and `winhttp.dll`.
2. Create the folder `Mods\BattleTechArchipelago` and put the mod's `BattleTechArchipelago.dll` and `mod.json` in it.
3. Start the game. The version number in the corner of the main menu now ends with `/W MODTEK`. If it does not, see
   [ModTek's instructions](https://github.com/BattletechModders/ModTek/blob/master/INSTALL.md).

While the mod is on, the story campaign and Ironman mode are not available.

## Installing the APWorld

Double-click `battletech.apworld`, or select "Install APWorld" in the Archipelago Launcher and choose the file. Restart the
Launcher afterwards.

## Creating a Config File

1. Select "Generate Template Options" in the Archipelago Launcher.
2. Copy `BATTLETECH.yaml` from the opened folder to the `Players` folder of your Archipelago installation.
3. Open the copy in a text editor, enter your name and choose your options.

## Generating and Hosting a Game

1. Put the config files of all players in the `Players` folder.
2. Select "Generate" in the Archipelago Launcher. The game is saved to the `output` folder.
3. Upload that file to the [Archipelago website](https://archipelago.gg/uploads), or open it with "Host" in the Launcher.

## Joining a Game

1. Open "BATTLETECH Client" in the Archipelago Launcher. Enter the address of the room, connect, and enter your name.
2. Start BATTLETECH and create a new **career**. It finds the client by itself.
3. Once you are on your ship, the game asks whether to play this career in Archipelago. Select "Yes". You then receive
   your starting items.

The game only asks on the first day of a career, and only if the client is connected to a room. To continue later, open
the client, connect to the room and load your save. The order does not matter.

Press F2 in the game to see your connection, items, missions, flashpoints and progress towards the goal.

## Good to Know

* You can play without the client or the room. Your checks are sent, and new items arrive, once both are connected again.
* If you load an older save, you receive the items it is missing again.
* If you go bankrupt, load an older save, or start a new career in the same room. You then receive all your items again,
  but have to play the missions again.
* Every save belongs to one room and slot. Nothing is exchanged if you connect to another one.

## Troubleshooting

* **The game does not ask to use Archipelago.** Press F2. If it says that the client is not running or not connected to a
  room, fix that and start a new career.
* **F2 does nothing.** The mod is not loaded. Check the installation steps above.
* **Something else went wrong.** Look for `BattleTechArchipelago` in `Mods\.modtek\battletech_log.txt` in the game folder,
  and include that file when you report the problem. The client's logs are in the `logs` folder of Archipelago.
