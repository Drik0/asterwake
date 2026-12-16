# First start and Prepare

Each game is prepared once into a **pack**: its code rewritten for Android and its shaders translated for Vulkan. You can do this on the phone alone, or on a Windows PC or a Mac, which is much faster. This page covers adding the game and both ways to prepare it. Nothing is uploaded anywhere.

## Phone only

Since 0.3.40 a Switch 2 game's Prepare can skip the shaders: the game starts at once and the app builds the shaders it needs while you play ([Live shader building](Live-Shader-Building)). A full shader Prepare stays available. Prepare asks for shaders only when the game could not play without them; otherwise building them is offered as **Recommended**, never forced.

1. **Copy your dump** to the phone, for example to `Switch2/DonkeyKongBananza`.
2. [Install the app](Installation) and allow **All files access** (or skip it, see [Saves and storage](Saves-and-Storage#storage-access)).
3. Tap **Add game** and pick your `.nup` or a file inside the dump folder. If asked, allow **All files access** or choose **Copy its dump folder**. You can also pick an NSP, XCI, NSZ or XCZ file. For encrypted imports, supply your own `prod.keys` and, if asked, `title.keys`. For an [update](Games#add-a-game-update), the app reuses an accessible original or asks for the base game.
4. The app checks the dump and asks **Prepare ...?** Tap **Prepare**.
5. When the card says it is ready, tap **Play** ([Playing](Playing)).

What to expect while it prepares:

- It runs in the background with a notification. **Pause** and **Resume** on the game's card stop and continue it.
- Keep the phone on the charger. If the screen going off stops it, turn on Settings > **Keep the screen on while preparing**.
- A hot phone does not pause Prepare: a step that starts hot uses one worker, so it is slower. A battery under 20 % that is not charging does pause it ("Paused: battery") and it goes on when charging.
- **How long:** the project's pages disagree and it depends on the game: "about an hour per game" (getting-started guide) and "about 20-45 minutes, mostly translating shaders" for the first Prepare (main page). Mario Tennis Fever (`0400D4201C6EA000`) has 35,045 shaders and takes much longer. Not measured on a range of phones yet.
- Prepare is incremental: later runs reuse existing shaders and only rewrite code when its key changes (a few minutes).
- If it stops, the card says why and offers **Retry**. Close other apps if memory ran out; free space if storage is full.
- A computer is recommended for Mario Kart World (`0400C3F00006E000`).

## Preparing on a PC or a Mac

A Mac prepares Donkey Kong Bananza (`040074A01BF12000`) in about 10-15 minutes. The Mac packer is tested; the Windows one is new and not yet tested on a real PC, so please report how it goes.

1. Get the project's repository from the [official site](https://github.com/Link-248/asterwake) (clone or download). Double-click `scripts\bananative.bat` (Windows) or `scripts/bananative.command` (Mac).
2. The first time, it asks for a folder for its tools and installs them there (Python, the shader tools and the .NET runtime, about 400 MB).
3. In the window, pick the game (**.nup file...** or **Dump folder...**) and click **Prepare**. **Stop** ends it; the next run goes on from where it stopped.
4. The pack ends up in `<title ID>-work/android-pack` next to the game folder (about 250-400 MB). **Show pack** opens it.
5. Copy the game folder or `.nup` to the phone. With **All files access** on, put `<title ID>-work/android-pack` beside it, then add the game as above. You can also choose **Import pack…** > **A pack folder (with pack.tsv and shaders/)** at the Prepare prompt.

The window prepares the original game. For a [Switch 2 Edition](Settings-Game#switch-2-edition) with a bundled profile, make a second pack from the same dump. In the packer's environment, run `python3 scripts/pack_android.py Game.nup --program 1`, replacing `Game.nup` with your NUP or dump folder path. Copy `<edition title ID>-work/android-pack` beside the game too. For an edition without a bundled profile, choose it on the phone to start Prepare.

If it fails, the window's log and tool check say what is missing; `scripts/bananative.command check` (or `scripts\bananative.bat check`) checks the tools again.

## Moving a pack between phones

On the game's **Storage** tab, **Export pack…** writes a zip you can move to another phone. **Import pack…** takes a zip or a pack folder. Both need All files access. See [Updates](Updates#after-an-app-update) for what happens to the shaders after an app update.

## Version warnings

The app warns you before starting an untested game version. It can also generate a profile for an unlisted Switch or Switch 2 game during Prepare. Compatibility for these games is unverified.

<!-- TODO screenshot: the Prepare progress card -->

## Next

[Playing](Playing) · [Troubleshooting](Troubleshooting)
