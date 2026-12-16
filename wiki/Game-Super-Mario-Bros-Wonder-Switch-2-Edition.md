# Super Mario Bros. Wonder - Nintendo Switch 2 Edition (`040015100B514001`)

Experimental. From a dump folder, it reached a first course at 30 fps with a Turnip driver on one phone (about 9.5 minutes of play). The system driver and other phones have not been tested.

## At a glance

| | |
|---|---|
| Status | Experimental |
| Version | update 327680 (1.2.1), program 1 |
| Frame rate | 30 fps on one AYN Thor (Adreno 740) with Turnip; not measured elsewhere |
| Driver | Turnip tested; system driver not tested |
| Memory | The game asks for a 4.9 GB heap; the notes give no phone memory figure yet |

## Your dump

The Switch 2 Edition is program 1. The tested dump folder has it in `updates/327680/program/1/`. A paired `.nup` can also contain both programs. This is experimental and still needs a playback check on Android.

Make the edition's [separate pack on a computer](First-Start-and-Prepare#preparing-on-a-pc-or-a-mac) with `--program 1`. Choose the edition at first **Play** or change it later on the game's **Game** tab. Both versions share a save.

## What to expect

- The game reads three trees: its own files, the original game's files and an add-on that holds the edition's content, so a dump missing any of them can fail to boot.
- One pipeline is built during the first frames (85.5 ms) because the prewarm had not reached it yet.
- Settings: no game-specific settings; see [Settings overview](Settings-Overview).

## Known issues

- Not tested on the system driver or on other phones.
- Some movie fixes (the "playing while online" movie after New Game stuttered because audio was starved) have been made and were not yet checked on a phone.
- Switching frame generation on and off during a run had hung the GPU in an earlier build; the notes say the fix is not yet checked on a phone.
