# Installation

New here? The [Quick start](Quick-Start) has the five steps on one page, and the [Glossary](Glossary) explains the words. Asterwake is an Android app (an APK). This page says what phone you need, where to get the app, and what to turn on after installing. Your game is added afterwards: see [First start and Prepare](First-Start-and-Prepare).

## What you need

- **Android 13 or newer**, 64-bit ARM and Vulkan 1.3. Custom drivers require a supported Adreno GPU. See [GPU drivers](GPU-Drivers) and [Tested devices](Tested-Devices).
- **Memory.** We recommend 12 GB of RAM for most games and 16 GB for Mario Kart World. Ocarina of Time’s 8 GB support is experimental. Lower memory limits were simulated on a 16 GB AYN Thor.
- **Your own dump** of the game, made from your own console, as a folder (or a `.nup` file of one). The folder has `base/`, and `updates/<version>/` and `dlc/` if you have them, each with `exefs/` and `romfs/`. **Add game** also takes NSP, XCI, NSZ and XCZ files. A dump folder or `.nup` file needs no keys; an encrypted file needs your own console's `prod.keys`, plus `title.keys` if prompted. No firmware is needed, and this wiki does not explain how to get games.
- **Free space.** Allow room for the pack and temporary files. Copying a dump or importing an encrypted game also requires space for another copy. Size varies by game.
- Recommended: a phone cooler (strongly for Mario Kart World), and a Windows PC or a Mac to prepare games faster ([PC or Mac](First-Start-and-Prepare#preparing-on-a-pc-or-a-mac)).
- Optional: your own `Lossless.dll` from Lossless Scaling for Windows, for frame generation. It is not included.

Expected folder layout for a dump (copy it as it is):

```
Switch2/
  DonkeyKongBananza/
    base/program/0/                the game (exefs/, romfs/)
    updates/<version>/program/0/   its update, if any
    dlc/<title id>/<version>/      extra content, if any
```

A flattened folder, with `exefs/` and `romfs/` directly in `base/` and `updates/<version>/`, works too.

## Get the app

1. Download `asterwake-1.3.4.apk` from the [official 1.3.4 release](https://github.com/Link-248/asterwake/releases/tag/v1.3.4). The NPU package is optional.
2. Install it. Android may ask you to allow installing from your browser or file manager; that is a normal Android prompt.
3. Open **Asterwake**.

Later versions come through the app's own updater ([Updates](Updates)).

## Allow file access

Home shows an **Allow file access** card with an **Allow** button. It opens Android's settings, where you turn on **All files access** for Asterwake; then come back. With it on, the app reads your dump where it is.

A game's update and add-on content can sit in the same folder as the game: **update and DLC `.nup` files** (a `.nup` with a base game stays a game of its own), or **`.nsp` files** beside a `.nup` game. The app finds them by title and adds them to that game; **Add game** lists only the game. (New in 0.3.40; in 0.3.43 a Pokopia add-on beside its `.nup` links to the game.)

You can skip it: a `.nup` file is then used where it is, and you can choose to copy a dump folder into app storage (needs the dump's size again, plus 2 GB). See [Saves and storage](Saves-and-Storage#storage-access) for the three ways and what each means on uninstall.

## Check the phone

Settings > **Readiness check** tells you whether this phone can run your games: Android, memory, file access, storage, the GPU and its driver, and each game's needs. Items that need fixing have a button that opens the right place.

<!-- TODO screenshot: Home with the Allow file access card -->
<!-- TODO screenshot: Settings > Readiness check result -->

## Next

[First start and Prepare](First-Start-and-Prepare)
