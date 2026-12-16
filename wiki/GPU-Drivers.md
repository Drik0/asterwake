# GPU drivers

**System** uses the Vulkan driver that came with your device. **Turnip** is Mesa's open-source Vulkan driver for
Adreno GPUs. Asterwake has been tested with both on an AYN Thor (Adreno 740).

## Which one to use

On supported Adreno 6xx, 7xx and 8xx devices, Asterwake defaults to **Universal v3**. Look for
**Turnip c5ef4bd · Asterwake, Adreno 6xx–8xx** in the driver list. Other devices default to **System**.

A driver you pick for a game takes priority. Otherwise, the game uses its recommended driver if it has one,
then the default from Settings. On supported Adreno devices, Ocarina of Time uses Universal v3 and Kirby Air Riders
uses the bundled R3 driver when available for correct outdoor lighting. Changing the default in Settings alone
won't switch these games to a different driver.

| Game | Driver |
|---|---|
| Donkey Kong Bananza (`040074A01BF12000`) | both, about 30 fps on each |
| Fire Emblem Fortune's Weave (`04007EF01F8AE000`) | on Adreno 740 pick Turnip |
| Mario Kart World (`0400C3F00006E000`) | not compared yet |
| Pokémon Pokopia (`0400A3A01EE4C000`) | both, about 60 fps on each |
| Zelda: Ocarina of Time (`0400486024DEC000`, experimental) | **Universal v3** on supported Adreno devices. See [Game settings](Settings-Game) for the Adreno 740 visibility options. |
| Mario Tennis Fever (`0400D4201C6EA000`, experimental) | Turnip; the system driver stalls and shows dark patches |
| Splatoon Raiders (`0400380020056000`, experimental) | a white scene was seen on System: try Turnip |

See [Games](Games) for the current state of each.

## Install Turnip

1. Settings > **GPU driver** > **Install...**
2. **Download...** lists Turnip releases (only when you tap it), or **Pick a zip...** takes a driver zip you already have (a zip with a `meta.json`, as other Android emulators use).
3. Asterwake selects the newly installed driver as the default in Settings.

## Pick a driver

- Choose **System** or an installed driver in Settings > **GPU driver** to change the default.
- For one game, open ... > **Performance** > **GPU driver**. Choose **System** or an installed driver.
  To undo your choice, select the first option. It shows the game's recommendation or the default from Settings.
  Changes take effect the next time you start the game.
- In Settings > **GPU driver** > **Remove...**, select the drivers to remove and confirm. Original ZIP files stay in place.
  Removing the default switches it to **System**. Bundled drivers return when the app restarts.

Settings > **Readiness check** tests the default driver. If a game uses a different driver, Asterwake checks that
driver when you start the game. The first start with a new driver may take longer while it compiles pipelines.
If a game looks wrong or crashes, save the log before trying a different driver and report which drivers you tested.

<!-- TODO screenshot: Settings > GPU driver list -->

For speed differences between drivers see [Getting higher FPS](Getting-Higher-FPS).
