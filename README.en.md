# Track Previews

[Español](README.md)

A mod for **Mario Kart Wii** with **Retro Rewind** that shows a video or picture of each track behind the *Courses* screen while you choose.

![Courses screen with the track's video in the background](docs/courses.jpg)

> [!WARNING]
> **Offline play only.** This mod changes Retro Rewind's code and does not include its anti-cheat.
> Playing online with it installed could get you banned. Run `Desinstalar.bat` (uninstall) first.

## Requirements

- Windows and [WheelWizard](https://github.com/TeamWheelWizard/WheelWizard) with **WiiCompiled** (tested with 0.9.12 and 0.9.14). It does not work on Dolphin or a Wii.
- **Retro Rewind 6.14.3**, that exact version.
- Your own copy of Mario Kart Wii, **USA version (RMCE01)**.
- The game started at least once, and an internet connection.

## Install

1. Download `TrackPreviews-6.14.3.zip` from the [latest release](https://github.com/CyberSG-Zero/mariokartwii-bg-cupscreen/releases/latest) and extract all of it into a folder you will keep.
2. Close the game and WheelWizard.
3. Double-click **`Instalar.bat`**. It takes one or two minutes.
4. Start the game from WheelWizard with the "Track Previews" mod enabled.

If Windows warns you about the `.bat`: *More info → Run anyway*. The installer speaks English unless Windows is in Spanish.

You will have videos for the 32 original tracks, taken from your own copy of the game. The others keep the normal background until you add one.

## Adding the other tracks

This repository **does not include videos**, because they are game footage. There are two ways to get them:

### Record them automatically

Double-click **`Grabar videos.bat`**. It opens each track in a separate copy of the game, records its intro and converts it. Its messages are in Spanish.

- There are 328 tracks and it takes **about two and a half hours**. You can close the window and open it again later: it continues where it stopped.
- It needs **about 32 GB free** and 64-bit [Python 3.10 or later](https://www.python.org/downloads/).
- It needs Windows 11 or a recent Windows 10, because of how it captures the window.
- Do not open the game or put the PC to sleep while it records.
- Your installation and save are not touched. Afterwards you can delete the `grabadora` folder; use File Explorer for that.
- **Do not share the `grabadora` folder**: it contains a copy of your save, including your game profile.

For some tracks only, from a terminal: `"Grabar videos.bat" 148 149`. The IDs are in `pistas.csv`, created on the first run. Add `--carrera` to record a piece of a race instead of the intro.

### Use your own pictures and videos

1. Save them in `capturas` named after the track's ID or name: `148.png`, `DS Yoshi Falls.mp4`.
2. Double-click **`Convertir capturas.bat`** (it needs Python too).

The first 10 seconds of each video are used, without sound. Change that with `--inicio 2.5 --duracion 8` (start and length). To remove one: `--quitar 148`.

## Uninstall

Double-click **`Desinstalar.bat`**. It restores the official code, saved during installation, and moves the videos to WheelWizard's `backups` folder.

Disabling the mod in WheelWizard only hides the videos: **to play online you must uninstall it**.

### Getting your videos back after uninstalling

You do not need to record them again. **Before** reinstalling the mod:

1. Close the game and WheelWizard.
2. Press `Windows + R`, type `%APPDATA%\CT-MKWII` and press Enter.
3. Open `backups` and find the `Track Previews` folder with the date you uninstalled, for example `Track Previews 2026-12-29 144021`.
4. Move it to the `Mods` folder and rename it to `Track Previews`, without the date.
5. Double-click **`Instalar.bat`**. It keeps the videos and pictures already there.

## FAQ

**What if Retro Rewind updates?** The update replaces the mod's code and the videos stop showing. The installer refuses to touch other versions: the mod has to be adapted.

**Does it work in local multiplayer?** Yes, tested with 3 and 4 players.

**Battle arenas?** They have no video.

## How it works

Retro Rewind is compiled on each PC from `Code.pul`. The mod ships a version of that file with one addition ([`track-previews.patch`](codigo-fuente/track-previews.patch)): when a track is highlighted it reads `tv_<id>.bin` (video) or `tp_<id>.tpl` (picture) and draws it on a new pane of the menu background. The installer swaps the file, builds that pane from your installation and recompiles.

To build it yourself, see [`codigo-fuente/COMPILAR.md`](codigo-fuente/COMPILAR.md) (in Spanish).

## License and credits

[GPL v3](LICENSE), like [Retro Rewind (rr-pulsar)](https://github.com/Retro-Rewind-Team/rr-pulsar), which it derives from. Retro Rewind in turn builds on [Pulsar](https://github.com/MelgMKW/Pulsar) and [mkw-sp](https://github.com/mkw-sp/mkw-sp), both MIT licensed. Their notices are in [`codigo-fuente`](codigo-fuente).

A fan project, not affiliated with Nintendo or the Retro Rewind, WheelWizard or WiiCompiled teams. Please do not ask them for help with this mod. No game files are included.
