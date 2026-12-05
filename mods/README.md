# Warhammer kart mod

A very serious, full-sized Space Marine on an absurdly undersized three-wheeler.
This is the first playable character for the light-hearted Warhammer kart mod.

![Ultramarine on his tiny combat trike](previews/ultramarine-trike.png)

## Play

From the repository root:

```bash
./tools/mod/play.sh --kart=ultramarine_trike --track=macragge_outpost --race-now
```

Alternatively, start `play.sh` normally and select **Ultramarine** from the
standard or **warhammer** kart group. The kart uses the existing heavy class,
with a small engine sound. Select **Macragge Motor Pool** from the standard or
**warhammer** track group to race on the themed course. Pickups, weapons and
their HUD art use the 40K arsenal described below.

## Macragge Motor Pool

An Ultramarines motor pool on a desolate, ash-covered coast, derived from
**Around the Lighthouse**. Scorched bare trees, cracked masonry, Gothic ruins,
abandoned tanks, soot plumes, rusted machinery and steel perimeter rails replace
the green park scenery. Dust haze and a grey sky surround the weathered metal
road, armoured lighthouse, bunkers and beacon fortress. Blue-and-gold chapter
markings and the playful “Courage. Honour. Tiny wheels.” signs remain.

![Macragge Motor Pool in game](previews/macragge-outpost-start.jpg)

The original Lighthouse stays available. Its race mesh, collision surface,
quads, graph, lap checks and pickup locations are preserved in the derivative.
All 70 original library instances are restyled: dead trees, steel rails and
posts, and armoured lamps. Replacement boundary rails retain static box
collision at their former transforms; other new scenery is non-colliding.
Forward and reverse races are supported, with three laps by default.

Runtime assets: `data/tracks/macragge_outpost/`. Original prop models are in
`mods/source/macragge_outpost.blend`, in separate labelled collections; editable
texture SVGs are in `mods/source/macragge-outpost/`. Recreate them with:

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_outpost.py
python tools/mod/check_outpost.py
```

Regeneration replaces the runtime variant and the source Blender library; save
manual edits separately. It reads the installed upstream Lighthouse assets and
keeps the chosen preview from `mods/previews/macragge-outpost-cover.jpg`.
The original CC-BY-SA 4.0 attribution is retained in `licenses.txt`, with
additional credits in `MOD-CREDITS.txt`. The placement manifest records the
original route hashes. This is an unofficial fan project.

Validation: the native game loaded the graphical course and its custom props
and textures. Four AI karts, including Ultramarine, finished a full lap in
each direction, with zero rescues. The asset checker verifies unchanged race
geometry, checks and pickups, original scenery replacement positions, prop
textures, unique IDs and the intended scenery collision settings.

For repeatable in-game captures, add `--profile-laps=1 --profile-screenshots=8`
to a race command. Screenshots are saved under the project’s local
`../.local/data/supertuxkart/screenshots/` folder. Profiling drives automatically
and mutes audio.

## 40K arsenal and road pickups

![Original 40K-inspired HUD icons](previews/warhammer-arsenal.png)

| Existing gameplay role | New appearance |
| --- | --- |
| Present / random weapon pickup | Sealed requisition crate with skull and purity seal |
| Small / large nitro bottle | Caged cyan plasma cell, in two sizes |
| Banana hazard | Spiked proximity mine |
| Bubblegum trap / shield | Promethium spill / open cyan power-field cage |
| Bowling ball / cake | Rolling krak grenade / thrown frag grenade |
| Rubber ball | Pursuing servo skull / homing shell |
| Plunger | Grapple harpoon; auspex-jammer plate when the view is blocked |
| Swatter | Animated servo-mounted thunder hammer |
| Zipper / switch | Plasma surge / warp-transfer HUD symbols |
| Anvil / parachute / attached bomb | Grav lock / Mechanicus brake pack / melta charge |

All ten inventory icons, attachment status icons, projectile meshes, traps and
road pickups are themed. Matching distant pickup meshes prevent the old presents
and bottles appearing at longer distances. Icons have transparent corners and
distinct silhouettes, with the same dark enamel and gold rim. Gameplay tuning,
probabilities, durations, targeting and original mesh extents remain unchanged; the existing Space
Marine voice triggers continue to apply.

[In-game inventory icon and power-field shield](previews/warhammer-weapons-in-game.jpg)

The arsenal applies throughout this mod build. A small model overlay in
`data/warhammer/models/` takes precedence over installed models, with untouched
assets falling back to STK. All art is original procedural geometry or SVG,
with editable sources in `mods/source/warhammer_arsenal.blend` and
`mods/source/arsenal/`; attribution is in the overlay's `ASSET-CREDITS.txt`.

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_arsenal.py
python tools/mod/check_arsenal.py
SDL_VIDEODRIVER=offscreen STK_CONFIG_HOME="$PWD/../.local/warzone-preview-config" \
  ./tools/mod/play.sh --windowed --screensize=1024x768 --no-sound \
  --race-now --track=macragge_outpost --kart=ultramarine_trike --numkarts=4 \
  --profile-time=64 --arsenal-audit --seed=1 --disable-dynamic-lights --log=0 \
  > ../logs/arsenal-audit.log 2>&1
python tools/mod/check_arsenal.py ../logs/arsenal-audit.log
```

The opt-in audit grants and fires every weapon, then exercises three attachments,
the view obstruction and the shield. It saves in-game screenshots, checks the
actual loaded palette and reports any game errors. It never runs in normal play.
For a fast logic-only run, replace the graphical display flags with
`--no-graphics`, and add `--headless` after the log path passed to the checker;
that skips the GPU palette assertion while retaining the gameplay audit.

## Ultramarine combat trike

The design includes blue power armour, gold shoulder trim, raised chapter and
tactical markings, a backpack, red eye slits, chunky boots, a little saddle,
bicycle bell, three independently rotating wheels, and soft exhaust puffs.
Steering leans, a victory arm raise, a disappointed nod and a jump pose are rigged.
The trike uses the game's existing four-contact physics with three visible wheels.

The complete model is now scaled to 45% of its first version: its helmet top
is 0.926 game units, comparable with existing drivers. Wheels, axle positions,
suspension limits, rig and exhaust coordinates are scaled together. Its driver
remains deliberately oversized relative to the tiny trike.

The leaderboard and minimap use the same transparent 128px illustrated helmet
portrait, with flat shading and dark outlines like the existing driver icons.
The editable vector artwork is `source/ultramarine-icon.svg`.

[In-game scale and leaderboard check](previews/ultramarine-in-game.png)

## Character audio

36 English Space Marine Sergeant recordings from **Dawn of War** are normalized
and mapped into 23 rotating event banks. The voice stays consistent across cues.
Representative mappings:

| Event | Recording choice |
| --- | --- |
| Shield activation | Faith/shield response; defensive hold-line alternatives |
| Bowling ball | Aiming and attack commands |
| Cake/projectile | Commencing/engaging attack variants |
| Swatter or anvil | Crushing-enemy and no-mercy commands |
| Nitro or zipper boost | Charge/moving-out commands |
| Explosion | Heavy-fire, damage and hit reactions |
| Plunger, squash or attachment | Separate attack warnings, grunts and regroup reactions |
| First place | Mission/objective accomplished and position-secure responses |
| Other finishing position | Fall-back/regroup and broken-squad responses |

One voice channel per kart prevents overlapping lines. Event banks rotate without
immediate repeats; a 2.5-second cooldown prevents chatter. Damage can interrupt
an attack line, and race results can interrupt either. Network rewind replays
stay silent. Karts without a voice bank retain their existing audio behaviour.

### Voice volume

Open **Options > Audio > Character Voices**. The **Voice volume** control runs
from 0 (mute) to 100, defaults to 80, and is saved with the player preferences.
**Test voice** plays a sample at the selected level. Sound Effects must be
enabled, but their volume slider no longer lowers the separate voice mixer.

The local player's voice is centred without distance attenuation; nearby AI
voices remain positional. Inactive voices do not send position updates to the
audio thread. This fixes the initial voice mix being too quiet behind effects.

The volume fix was verified by capturing the actual OpenAL mix to WAV with
effects gain at zero: 40% voice output has half the amplitude of 80%, 0% is
silent, and the settings slider/preview produce speech and persist the level.
The [audio settings screenshot](previews/voice-volume-settings.png) shows the UI.
`tools/mod/check_voice_volume.py` validates those WAV captures and saved settings.
The optional `--audio-settings-audit` developer flag exercises the real controls;
always use an isolated `STK_CONFIG_HOME` for that check.

The recordings come from the [RTS Museum's English Sergeant catalog](https://www.rtsmuseum.com/dow/en/units/space_marines-troops-sergeant).
Source URLs, hashes, durations and event assignments are recorded in
`data/karts/ultramarine_trike/voice-sources.json`. These are original third-party
game recordings, with rights retained by their respective owners; they are not
licensed as GPL audio. No generated or cloned voice is used.

To refetch and normalize the selected recordings:

```bash
python tools/mod/fetch_ultramarine_voices.py
```

## Edit or regenerate

The editable, packed Blender source is
[`source/ultramarine_trike.blend`](source/ultramarine_trike.blend).
Open it with the project launcher to enable the STK export tools:

```bash
./tools/mod/blender.sh mods/source/ultramarine_trike.blend
```

The source scene includes the labelled armour pieces, a seven-bone rig,
animation markers, palette materials and a studio lighting setup. The floor,
camera and lights are presentation objects and should not be exported as kart parts.

The generator is also versioned, so the whole asset can be recreated:

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_ultramarine.py
```

This overwrites the generated runtime files, source .blend and previews. Save
manual Blender edits separately before regenerating. Meshes, texture pixels,
icons and shadows are built from scratch by the generator; no downloaded models
or third-party texture packs are used. Warhammer and Ultramarines are Games
Workshop properties; this is an unofficial fan-made character.

The runtime asset lives in `data/karts/ultramarine_trike/`, where the game's normal
kart and themed-icon lookup can find it. Its exhaust definition lives in
`data/gfx/ultramarine_trike_exhaust.xml`. Only this mod's kart is exempted from
the upstream ignore rule for downloaded kart assets.

## Verification

Verified on 5 December 2026 using Blender 5.3.0 and the native game build:

- Source generator and official SPM exporter completed successfully.
- Front and rear renders inspected for silhouette, materials and proportions.
- Kart selected by ID in a graphical four-kart Lighthouse race; it appeared in
  the profiling results and the run exited successfully.
- No custom-kart mesh, material, icon or exhaust loading errors in the final run.
- Shell syntax, Python compilation and Git whitespace checks passed.

The race check uses `STK_CONFIG_HOME` to keep test preferences separate from the
normal project player profile. Logs are local in `../logs/ultramarine-*.log`.

Additional scale, icon and audio checks:

```bash
python tools/mod/check_ultramarine.py
STK_CONFIG_HOME="$PWD/../.local/trike-test-config" ./tools/mod/play.sh \
  --kart=ultramarine_trike --track=lighthouse --race-now --numkarts=4 \
  --profile-time=69 --kart-voice-audit --log=0 > ../logs/ultramarine-voice-audit.log 2>&1
python tools/mod/check_ultramarine.py ../logs/ultramarine-voice-audit.log
```

Enable sound effects in the separate test profile first. Ordinary profiling
mutes sound; `--kart-voice-audit` explicitly enables this sound-on integration
scenario, exercises real abilities and damage hooks, and saves a game screenshot.
