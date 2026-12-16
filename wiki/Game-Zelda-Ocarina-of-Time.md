# The Legend of Zelda: Ocarina of Time (`0400486024DEC000`)

Experimental. The game plays with full vegetation. Performance varies by location, hardware and driver. Intermittent white flashes and incorrect road textures remain under investigation.

<!-- TODO screenshot: Ocarina of Time gameplay (the gallery file shows Pokopia) -->

## At a glance

| | |
|---|---|
| Status | Experimental |
| Version | 2.0 (only version 2.0 is tested; other versions get a warning, and you can try them) |
| Frame rate | The game's own limit is 60 fps. About 30 fps in Kokiri Forest on Qualcomm's driver and about 50 indoors; Castle Town on Turnip is slow on its first visits |
| Driver | Bundled Universal v3 on supported Adreno 6xx, 7xx and 8xx devices. A manual per-game selection takes priority. |
| Game-specific settings | Resolution presets, Shadow range, Foliage distance, Model detail distance, Full vegetation, Max resolution, Texture pool x2, Unlocked frame rate, Keep cave walls, Aspect ratio, Cheats |

## Slow first starts

The GPU compiles recorded pipelines before play. The first launch and a launch after a driver change can take longer. Let **Compiling pipelines** finish to reduce stutter. New areas can still need more pipelines. See [First start and Prepare](First-Start-and-Prepare).

## Recommended settings

The game recommends the **Performance** preset and **Full vegetation** on. On Adreno 740 with Turnip it also recommends **SGSR 1** and **Predict unseen pipelines**.

Once the app verifies an Adreno 740 with the current bundled Universal v3, it recommends **Skip query waits** on and **Skip occlusion counts** off. The game keeps real visibility results. These two recommendations apply only to this game on that configuration. Your manual choices take priority. See [GPU drivers](GPU-Drivers).

## 8 GB and 12 GB devices

Ocarina defaults to RAM saver **On** on 12 GB devices and **Strong** on 8 GB devices. Your own choice takes priority. Strong keeps the game's normal model and foliage distances on Auto. It doesn't change your frame limit.

We tested on a 16 GB AYN Thor with memory set aside to simulate smaller devices. With 12 GB available, the game finished a 14-minute route through Hyrule Field, Zora's Domain, Castle Town and Zora River. With 8 GB, it finished two runs in a row on the same boot at 24.4 and 24.8 fps while walking. **8 GB is experimental.** Other apps can leave too little memory for an area change. We haven't tested on a physical 8 GB or 12 GB device.

On 16 GB devices the game's texture data stays in RAM (Advanced > **Textures in storage** is off there unless RAM saver is on), which saves about 45 GB of writes to storage per 15 minutes of play.

## Settings that matter for this game

| Setting | What it does | When to toggle | What to expect | Default |
|---|---|---|---|---|
| Resolution | One setting, three choices, in Game settings and the in-game Display tab. **Quality**: window 1920x1080, the game's own dynamic resolution. **Balanced**: 1920x1080 window, fixed 1280x720 scene. **Performance**: 1280x720 window, fixed about 960x540 scene. | Quality if your phone has GPU headroom; Performance otherwise. | The window changes at once; the 3D scene at the next start. In Kokiri Forest on an Adreno 840 and the system driver the GPU time was 42.7 ms at Quality and 39.0 ms at Performance, so the scene size is not the main cost. | Performance (until you choose) |
| Keep GPU clock up | Helps keep the GPU clock from dropping in menus. | Try it if the game stays at 20 fps after a menu when it usually runs at 30. | It helped on an AYN Odin 3 with Qualcomm's driver. The phone can run warmer in menus. | On for Adreno 740 with Turnip, otherwise off |
| Shadow range | Shortens the moving shadows (Long 500, Medium 200, Short 100, Very short 50). Live slider. | When it is slow. | About 10 to 20 % fewer objects at Short and Very short. Distant shadows stop at a line at the short values. | Auto |
| Foliage distance | Grass, bushes and small trees end at 75, 50 or 35 % of the game's distance. Live slider. | In vegetation-heavy places. | Not measured to lower the object count yet. | Auto |
| Model detail distance | Models switch to simpler versions nearer (0.75, 0.5, 0.3). Live slider. | In towns and fields. | Does not lower the object count; any gain would be GPU time and is not confirmed. | Auto |
| Full vegetation | Turning it off removes some grass and foliage at the next launch. | On Qualcomm phones for speed. | In one comparison, 41.0 ms against 42.7 ms of GPU time. Foliage density changes visibly. | On |
| Max resolution | Keeps the 3D scene at full size: sharper, more GPU work. Best with Quality. Switches on Texture pool x2. | If you have headroom. | More memory and GPU work. | Off |
| Texture pool x2 | Twice the game's starting graphics memory. Max resolution needs it. | With Max resolution. | More memory. | Off |
| Unlocked frame rate | Keeps game speed tied to real time as frame rate changes. | Try it if the game slows down when fps drops. | It does not increase fps. | On for Adreno 740 with Turnip, otherwise off |
| Keep cave walls (Qualcomm) | Fixes walls and rocks that vanish on Death Mountain Trail with Qualcomm's driver. | If you see holes. | Costs GPU time on some phones. | Off |
| Frame rate cap (in-game panel) | Uncapped, 45, 40, 30 or 20 fps. The game tops out at 60 fps. | Try 30 for steadier frame times and less heat. | In Link's house with Qualcomm's driver, the 30 fps cap gave 33.3 ms per frame. Uncapped ran at 37 to 38 fps. | Uncapped |
| Aspect ratio | 21:9, 4:3, 10:9, 1:1 and Screen shape. | For a wide or square screen. | The 3D view fills the picture. The HUD, menus and movies stay in the middle 16:9; some pages (the journal's tapestry pictures) show extra edge content at 1:1. | 16:9 |
| Cheats | Rupees 999, ammunition and items 99, Gold Skulltula tokens 100, infinite health and magic (experimental). | If you want them. | Not phone-checked yet in the notes. See [Cheats](Cheats). | Off |

<!-- TODO screenshot: Game settings page of Ocarina of Time (Resolution presets and Game options) -->

Max resolution, Texture pool x2 and Unlocked frame rate patch the game's code, so after switching them on the app may say "Needs Prepare again". The distance rows and the fog row also need the game prepared with this version: a game prepared earlier shows "Needs Prepare again" once.

The distance sliders are independent: each changes only its own value, and none adjusts another. They are new and measured on one phone only; the phone warmed up during the tests, so frame-rate figures moved between runs. Tell us what you see on yours.

## Known issues

- **Intermittent white flashes and road texture corruption.** If either happens, record the location, selected driver and time. Save the log before restarting. See [Troubleshooting](Troubleshooting).

- **Cave walls and rocks can vanish** on Death Mountain Trail on Qualcomm's driver. Turn on **Keep cave walls**.
- **Castle Town** on Turnip is slow on its first visits (open in the notes).
- **Frame rate** in Kokiri Forest on Qualcomm's driver is about 26-30 fps; on Turnip V39 Patched the same spot ran 18 fps (GPU 53 ms) in the same test. The notes call the game GPU-bound.
- Other Qualcomm drivers: on 891.11 and 891.14 versions 16-49 % of draws were skipped in one test (foliage compute).
- **Crash at the opening with a phone language the game lacks** (Thai; [#290](https://git.eden-emu.dev/moceure/BananaNative/issues/290)): in 0.3.40 the game is given only a language it ships. Not run on a phone yet.
- **Crash with a bus error (SIGBUS) on a Snapdragon 888** ([#343](https://git.eden-emu.dev/moceure/BananaNative/issues/343)): the game does an atomic add on an odd address that older cores cannot do; 0.3.40 does it in software. Checked by a unit test only, not run on a Snapdragon 888.
- **Crashes after a while on some phones** ([#265](https://git.eden-emu.dev/moceure/BananaNative/issues/265), [#338](https://git.eden-emu.dev/moceure/BananaNative/issues/338), [#346](https://git.eden-emu.dev/moceure/BananaNative/issues/346), [#349](https://git.eden-emu.dev/moceure/BananaNative/issues/349)): the process ran out of memory areas. 0.3.40 pauses background shader building from half of the limit; this should help and is not proven.
- Frame generation and 60 fps: see [Getting higher FPS](Getting-Higher-FPS).
