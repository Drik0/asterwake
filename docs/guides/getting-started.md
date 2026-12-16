# Getting started on the phone

This guide sets up a game with the phone alone. A Windows PC or a Mac prepares a game much faster: see
[Preparing a game on a PC or a Mac](pc-mac-packing.md). Back to the [guides](README.md).

## What you need

- Android 13 or newer on a 64-bit ARM device with Vulkan 1.3. Custom drivers require a supported Adreno GPU.
  Asterwake defaults to [Universal v3](gpu-drivers.md) on supported Adreno 6xx, 7xx and 8xx devices.
- We recommend 12 GB of RAM for most games and 16 GB for Mario Kart World. Ocarina of Time has experimental
  8 GB support. We tested the lower memory limits by reserving RAM on a 16 GB AYN Thor (Adreno 740).
- A phone cooler is recommended, strongly for Mario Kart World (`0400C3F00006E000`).
- Your own dump of the game, made from your own console, as a folder (or a `.nup` file of one). **Add game** also
  accepts NSP, XCI, NSZ and XCZ files. For [encrypted imports](../../ASTERWAKE.md#import-an-encrypted-switch-nsp),
  use your own console’s `prod.keys` and supply `title.keys` if prompted. A plain NSP that NSP Box wrote is read where it is, as a `.nup` is: Add game › the
  `.nsp` file. Keep a game's other NSPs (its DLC, other versions) in the same folder and the app finds them by what they hold, whatever they are called
  (only when the folder is read by its path, with All files access; a file picked without it is used alone). `scripts/nsp_extract.py` unpacks
  one into a dump folder instead (no keys). Mario Kart World (`0400C3F00006E000`) 1.8.0 is a dump with `base/` only.
  ```
  Switch2/
    DonkeyKongBananza/
      base/program/0/                the game (exefs/, romfs/)
      updates/<version>/program/0/   its update (exefs/, romfs/), if any
      dlc/<title id>/<version>/      extra content (base/, and updates/ with its patch), if any
  ```
  This is the console's own layout, the folder OunceCake serves: copy it as it is. A flattened folder, with
  `exefs/` and `romfs/` directly in `base/` and `updates/<version>/`, works too.
- Leave space for the prepared pack and temporary files. The size varies by game. Copying a folder or importing
  an encrypted game also needs room for the game itself. See [Storage access](storage-access.md).
- Optional: your own `Lossless.dll` from Lossless Scaling for Windows, for frame generation (not included).

## Steps

1. **Copy your dump** to the phone, for example to `Switch2/DonkeyKongBananza`.
2. **Install the app.** Download `asterwake-1.3.0.apk` from the [1.3.0 release](https://github.com/Link-248/asterwake/releases/tag/v1.3.0).
   The separate NPU package is optional.
3. **Add the game.** Tap **Add game**. In Android’s picker choose your game file or any file inside your dump folder.
   For a folder, grant **All files access** or choose **Copy its dump folder**. A single readable NUP can stay in place.
4. **Prepare.** Follow the prompts. The app rewrites the game code and can translate shaders in the background.
   Keep the phone charging. Use **Pause** and **Resume** on the game card. If Android 15 or later stops a long
   preparation job, tap **Resume** to continue. **Shader workers** sets a limit. The app can use fewer workers
   when memory runs low or the phone gets hot.
5. **Play.** Tap **Play** when ready. If the game offers two editions, choose one. You can change it on the game page.
   The editions share saves and use separate packs. See [preparing the second edition](pc-mac-packing.md).

A computer is recommended for Mario Kart World (`0400C3F00006E000`).

## Next

- Settings (the gear at the top of Home) holds the defaults for every game: **Overlay**, **On-screen controls**,
  **Resolution**, **Frame rate cap**, **Frame generation**, **Button mapping** and more. A game's own settings
  (its ⋯ button: the **Performance** and **Game** tabs) override them.
- Back up your saves now and then: [Saves](saves.md).
- Something wrong: [Troubleshooting](troubleshooting.md).
