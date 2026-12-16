# GPU drivers

The game's graphics run on a Vulkan driver: the phone's own Qualcomm driver (**System**) or a custom driver such as
Turnip (the open-source Mesa driver for Adreno GPUs). Asterwake is tested with both, on an AYN Thor (Adreno 740).
Back to the [guides](README.md).

## Which one to use

On supported Adreno 6xx, 7xx and 8xx devices, **Universal v3** is the recommended default across games.
A game's own driver choice takes priority. Games without a specific driver rule follow your selection in Settings.
Kirby Air Riders uses its bundled R3 driver when available to keep outdoor lighting correct.

| Game | Driver |
|---|---|
| Donkey Kong Bananza (`040074A01BF12000`) | both: about 30 fps on each |
| Mario Kart World (`0400C3F00006E000`) | not compared yet |
| Pokémon Pokopia (`0400A3A01EE4C000`) | both: about 60 fps on each |
| The Legend of Zelda: Ocarina of Time (`0400486024DEC000`, experimental) | **Universal v3** on supported Adreno devices |
| Splatoon Raiders (`0400380020056000`, experimental) | a white scene was seen on System: if you see it, try Turnip |

If a game draws wrongly or crashes on one driver, try the other one and say which you used when you report it
([Troubleshooting](troubleshooting.md)).

## Install Turnip

1. Settings › **GPU driver** › **Install…**
2. **Download…** lists Turnip releases to download (only when you tap it), or **Pick a zip…** takes a driver zip you
   already have (a zip with a `meta.json`, as other Android emulators use).
3. The installed driver appears in the list.

## Pick a driver

- **For every game:** Settings › **GPU driver** and pick **System (the phone's own driver)** or an installed driver. It
  takes effect at the next game start.
- For one game, open ⋯ › **Game settings** › **GPU driver**. The first option shows the recommended driver or the
  default from Settings. You can also choose **System** or an installed driver.
- To remove drivers, open Settings › **GPU driver** › **Remove…**. Check one or more installed drivers and confirm
  the list. The picker stays open. If you remove the default driver, **System** becomes the default.
  Your original ZIP files stay where they are. Bundled drivers return the next time the app starts.

Settings › **Readiness check** shows the GPU and the driver picked. The developer details are in
[android/README.md, Custom GPU drivers](../../android/README.md#custom-gpu-drivers).

## Visibility settings

For Ocarina of Time on Adreno 740 with the bundled Universal v3 driver, the app recommends **Skip query waits**
on and **Skip occlusion counts** off once it has checked the GPU. Your saved choices still take priority.

**Skip query waits** keeps the game's occlusion counts. On supported Turnip drivers it lets the GPU finish a group of
queries together. Universal v3 waits before publishing results, before a global draw condition needs them and when
joining command streams. Some draws still need their own waits. If the game freezes, turn this setting off and
restart the game. Include the selected driver and the game log with a report.

**Skip occlusion counts** treats each query as visible. It can reveal hidden objects and makes the wait setting
inactive. The app keeps real counts on Turnip on Adreno 8xx even if you saved a choice on another driver. Supported
8xx devices can still use **Skip query waits**.

### Reading a GPU failure report

The Android renderer keeps the latest submission information in memory. A caught fatal signal, watchdog report or
GPU hang can write a **GPU state** line. Compare **done** with **queued** to see whether work remained outstanding.
**last_recorded** describes the newest recorded submission. On a hang, match the first pending fence with a
**GPU hang visibility** entry to check the number of queries and which drawing paths ran. A path flag alone cannot
identify the stalled draw. A process killed by the system may leave no final line.

To check query ordering on the host, run
`python3 android/tools/thor-turnip/universal/test-query-waits.py <patched-source-tree>`
after applying the driver build patches. The test uses a C++17 compiler and checks primary and secondary command
buffers, ordering before conditional draws, and the extra barrier on Adreno 8xx.
