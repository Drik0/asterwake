# Storage access

Here are the options for a dump folder or `.nup` file. Back to the [guides](README.md).

| | All files access | A .nup used where it is | A dump folder copied into the app |
|---|---|---|---|
| Needs All files access | yes | no | no |
| Where the game is read from | where it is, for example `Switch2/DonkeyKongBananza` | where it is, through the permission the system picker gives | the app's own storage (`Android/data/<app>/files/games/`) |
| Extra space | none | none | the dump's size again |
| On uninstall | your dump stays | your `.nup` stays | the copy is deleted with the app's data, unless you keep the data |

## All files access

With **All files access** on, the app reads your dump where it is and finds a pack next to it. Turn it on with the
**Allow** button of the **Allow file access** card on Home, or in Android's settings (Apps › Asterwake › All files
access, or Special app access › All files access, depending on the phone). Settings › **Readiness check** shows
whether it is on and opens the setting. A dump folder read where it is needs it: the game opens thousands of files in
it by path. Home shows the card only while a game on the list (or an empty list) needs it.

## Without All files access

**Add game** opens Android's file picker. Pick your game file or a file inside your dump folder.

- Asterwake can read a `.nup` or a complete plaintext `.nsp` where it is. It keeps the picker's permission after a
  restart. If the provider only streams the file, choose **Copy into the app**.
- For a file inside a dump, allow **All files access** or choose **Copy its dump folder** and select the folder
  with `base/`. Leave space for the copy plus 2 GiB. **Stop** cancels the copy.
- [Importing an encrypted game](../../ASTERWAKE.md#import-an-encrypted-switch-nsp) creates a separate NUP in app storage.

**Prepare**, **Play** and launching from a frontend can then work without All files access. The app keeps prepared
packs in its own storage (`packs/`). **Back up saves**,
**Restore saves** and **Import save** work too ([Saves](saves.md)); **Export pack…** and **Import pack…** still ask for
All files access ([Packs and app updates](packs-and-updates.md)).

## A game file that is gone

If a game was moved, renamed or deleted, or the app lost read access, its card says **Game file gone**.
Tap **Pick it again** and choose the same game. Picking a dump folder again needs All files access.
The card keeps its settings, saves and compatible pack. A different game is refused. Settings ›
**Readiness check** also lists missing game files.

If you [kept only NX](pc-mac-packing.md#play-from-an-nxformat-archive-on-android), the card no longer needs
the original to play. Use **Convert back to NUP** for an app copy, or return the external NUP to its original
location and choose **Remove NX selection**.

A pack folder you picked that is gone is forgotten: the card takes the app's own pack (or the one next to the game)
instead of asking to prepare again, when there is one.

## What uninstalling deletes

Deleting the app's data removes its saves (`saves/`), packs (`packs/`), copied and imported games (`games/`),
and NX conversions and recovery indexes (`converted-nx/`) under `Android/data/<app>/files`.
**The NX archive may be your only copy of the game.** Keep a separate backup outside app storage before uninstalling.

Kept either way: your dumps and `.nup` files in their own folders, and the save backups made with All files access,
in `save-backups/<title ID>/` next to the game folder (for example `Switch2/save-backups/040074A01BF12000/`). Back up
your saves before you uninstall ([Saves](saves.md)).

The backups of a copied game or a `.nup` used where it is are exported as a `.zip` to a place you pick, which stays;
the copy the app keeps of them in its own storage is deleted with it.

## Removing a copied game

On the game's **Storage** tab, **Remove from list** offers **Remove only** or **Delete the copy** for a copied
game. The pack and saves stay. For a file opened in place, the app gives up its read permission.
Removing the card also deletes any NX copy made by the app.
When only NX remains, **Remove from list** is unavailable and storage cleanup protects the game's pack.

**Remove game…** also deletes the game's data in app storage, including its pack, any game copy and any NX
conversion and recovery index. Check the list before confirming. Your saves and game files outside the app stay.
