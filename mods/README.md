# 40-K(art)

An unofficial, non-monetised personal hobby project. See [license scope](../LICENSE.md),
[IP notice](../IP_NOTICE.md) and [third-party credits](../THIRD_PARTY_NOTICES.md).

A light-hearted faction racer: oversized drivers on absurdly undersized vehicles.
Eight factions are playable, each with an oversized driver and a tiny vehicle.

![Ultramarine on his tiny combat trike](previews/ultramarine-trike.png)

## Play

From the repository root:

```bash
./tools/mod/race_factions.sh ultramarine_trike
```

Alternatively, start `play.sh` normally and select a character from the
**Factions** kart group. Select any of the eight faction tracks from
the **Faction Worlds** track group. Pickups, weapons and
their HUD art use the 40K arsenal described below.



## Network test builds

The Windows x64 installer and checksum are published in the
[40-K(art) network test release](https://github.com/sthuizen/40kart/releases/tag/40kart-network-test-v0.1.0).
It contains the complete game and uses base asset revision 18627, matching the
Linux workspace build. Use matching releases on all players and the host.

The maintainer confirmed Windows hosting with an Omarchy Linux client on
7 December 2026. This confirms that LAN combination; it is not an internet-play
test.

For a Windows/laptop test, put both computers on the same LAN. On Windows
choose **Network → Local networking → Create Server**. On the laptop launch
**40-K(art)**, then **Network → Local networking → Find Server** and join.
**Enter server address** also accepts the Windows host's LAN IPv4 address.
The Windows installer includes an optional inbound UDP rule restricted to private
network profiles. Game traffic normally uses UDP 2759; discovery uses UDP 2757.
If hosting from a Linux system whose firewall blocks inbound traffic, allow those
two UDP ports from your LAN. Internet servers still require internet permission
and account login; LAN and direct-address games do not require an account.

Rebuild the laptop version with `tools/mod/build.sh`; the installed desktop
launcher points to `build/mod/bin/supertuxkart`. Reinstall the main launcher with
`python tools/mod/install_launchers.py --install` if the workspace moves.

Run `python tools/mod/check_network.py` to start a private server plus two
independent automated clients, agree the eight-faction roster, race one lap of
Macragge, and verify both clients receive results. Profiles and logs are isolated
under `../.local/network-test`. No user accounts or saved settings are used.
`--exe` can test an installed Windows package; `--work` selects a fresh log folder.
The audit clients occupy ordinary player slots so the server waits for the race
to finish. Regular `--network-ai` behavior remains unchanged.

The manually dispatched `.github/workflows/40kart-windows.yml` cross-compiles the Windows executable with
LLVM/MinGW, verifies downloaded toolchain/dependency hashes, exports the pinned
SVN assets, builds a branded NSIS installer, installs it on Windows, and repeats
the network race before creating a GitHub prerelease. Packaging sources are in
`tools/mod/windows/`. The GPL and asset/voice credits are included in the install.


## Command Deck interface

The game is now **40-K(art)**, with an original gunmetal, brass and cyan skin,
custom logo, eight-racer menu lineup, icons, settings panels, race HUD and field
manual. The playable roster and random AI draws contain only the eight faction
racers; upstream mascot vehicles are excluded by `data/warhammer/roster.xml`.

Launch **40-K(art)** from the desktop application launcher, or run
`./tools/mod/play.sh` to open the menu. **Race** opens faction selection and race
setup. **Faction Circuit** opens the eight-world, three-lap championship after
you pick a driver. **Split-screen** keeps local multiplayer available.
**Network** opens LAN discovery, direct-address joining and internet accounts.

Existing profiles receive the new skin and faction defaults once. Audio levels,
voice settings, controls and progress are preserved. The SuperTuxKart executable
and configuration directory names remain internal compatibility details; the
window, launcher and interface use the new name. Original engine attribution and
asset licenses remain in Credits.

Editable interface artwork lives in `mods/source/interface/`, with the actual
racer lineup scene in `mods/source/interface-lineup.blend`. Rebuild with
`python tools/mod/create_interface.py` and
`tools/mod/blender.sh -b --python tools/mod/create_interface_lineup.py`.
Install the main game shortcut with `python tools/mod/install_launchers.py --install`.
This also removes the eight legacy faction entries from the application menu.
Validate assets with `python tools/mod/check_interface.py`; add `--live` for
native screenshots and fourteen menu/navigation and race UI checks using an isolated legacy
profile. Preview screenshots are in `mods/previews/interface/`.

## Race marshal, ceremonies and vehicle audio

The faction race commands keep the starting countdown while skipping the menus.
The original bird referee is replaced by an animated servo-skull carrying the
red READY / amber SET / green GO countdown sign. During rescues it retracts the sign, extends its recovery chains
and wobbles under the driver's weight. Countdown colors, start timing and rescue
physics still use the native game rules.

Every faction has an original four-second mono engine loop and a matching skid
loop. The Marine has a chain-driven motor with a tiny-wheel squeak; the Ork a
rough scrap motor; the Eldar a singing gravitic hum; the Necron a mechanical pulse;
Chaos a lurching furnace; Tau a smooth electric turbine; Guard a piston gearbox;
and the Sisters an organ-like chain-drive motor with small bells. These use the
Sound Effects slider. Character voice banks and the separate voice slider are
preserved.

Championship wins take place at **The Golden Tricycle** stage, with brass-trimmed
armoured podiums, faction banners and tricycle relic trophies. Championship losses
visit **Tactical Pit Stop**, where the maintenance department insists that this
is scheduled servicing. Each faction has a different celebration and disappointed
performance. Stage camera timing and the original podium animation coordinates
are preserved; cinematic racers are scaled for the new roster.

Six original editable MIDI cues replace race win/neutral/loss, championship
win/loss and unlock music. Sources and licenses are in `mods/source/race-audio/`;
the scores use the existing TinySoundFont/GeneralUser GS toolchain. Vehicle
recordings are synthesized from scratch; no commercial samples are included.

Regenerate with:

```bash
python tools/mod/create_race_audio.py
tools/mod/blender.sh -b --python tools/mod/create_race_ceremonies.py
tools/mod/blender.sh -b --python tools/mod/create_celebrations.py
```

Run these after rebuilding base kart models to restore custom audio bindings and
performances. Validate with `python tools/mod/check_race_scenes.py`. Add `--live`
for native start/rescue and both ceremony screenshots with mixer captures; add
`--vehicles` to check all eight engines through the actual mixer. Previews are in
`mods/previews/ceremonies/`. Native audits use isolated profiles and a silent wave
backend, preserving normal player preferences.

## Faction roster

![Ork, Eldar and Necron on their tiny vehicles](previews/warhammer-roster.png)

![Chaos, Tau, Imperial Guard and Sisters of Battle](previews/four-more-factions.png)

| Driver | Tiny vehicle | Existing handling class | Voice bank |
| --- | --- | --- | --- |
| Ultramarine | Combat trike | Heavy | 36 Space Marine Sergeant clips |
| Ork Warboss | Checkered red scrap buggy, toothy bumper, four chunky tyres | Heavy | 42 Warboss clips |
| Eldar Farseer | Wraithbone grav-bike, swept wings and jade spirit stones | Light | 53 Farseer clips |
| Necron Overlord | Crescent command skimmer with green power conduits | Medium | 8 Necron Lord mechanical responses |
| Chaos Lord | Spiked mini-dozer with moving track cleats | Heavy | 31 Chaos Lord clips |
| Tau Commander | Gyroscopic monowheel with energy stabilisers | Light | 29 Commander clips |
| Guard Commissar | Two-legged miniature scout walker | Medium | 34 Commissar clips |
| Sister Canoness | Cathedral scooter with a stained-glass sidecar | Medium | 28 Canoness clips |

Drivers range from .923 to .974 units high, close to the Marine's .926.
Each has its own original model, flat 128px outlined portrait, matching
minimap icon, seven-bone rig, steering lean, victory gesture, disappointed nod
and jump pose. Wheels turn independently; hover vehicles use invisible physical
contacts. The newer vehicles add moving track plates (24 weighted bones), a
rotating monowheel, an alternating walker gait (four bones), and a three-wheel
sidecar layout. Tracks and walking animation follow speed and stop at rest.

[Four-faction race and leaderboard portraits](previews/four-factions-in-game.jpg)

[Eight-racer field, walker and leaderboard portraits](previews/eight-factions-in-game.jpg)

Race all eight factions with any one under player control:

```bash
./tools/mod/race_factions.sh ork_scrapbuggy
./tools/mod/race_factions.sh eldar_gravbike
./tools/mod/race_factions.sh necron_skimmer
./tools/mod/race_factions.sh chaos_minidozer
./tools/mod/race_factions.sh tau_monowheel
./tools/mod/race_factions.sh guard_scoutwalker
./tools/mod/race_factions.sh sister_sidecar
```

The application menu contains only **40-K(art)**. Choose a faction inside the
main game, or use the commands above to start a normal three-lap race on that
driver's home track against the other seven factions. Existing workspace
shortcuts can still be used, but the installer no longer creates faction
shortcuts or adds them to the application menu. Player voice preferences,
including the independent Voice volume control, apply normally.

Faction recordings are from the public Dawn of War catalogs for the
[Ork Warboss](https://www.rtsmuseum.com/dow/en/units/orks-troops-warboss),
[Eldar Farseer](https://www.rtsmuseum.com/dow/en/units/eldar-troops-farseer), and
[Necron Lord](https://www.rtsmuseum.com/dow/en/units/necrons-troops-necron_lord),
[Chaos Lord](https://www.rtsmuseum.com/dow/en/units/chaos-troops-chaos_lord),
[Tau Commander](https://www.rtsmuseum.com/dow/en/units/tau-troops-commander),
[Commissar](https://www.rtsmuseum.com/dow/en/units/imperial_guard-troops-commissar), and
[Canoness](https://www.rtsmuseum.com/dow/en/units/sisters-troops-canoness).
Each driver has 23 event banks with rotating choices: attack/charge responses
for abilities, movement for boosts, damage/under-fire for hits, morale for losses,
and ready/confident command responses for wins. Necron sounds are the original
non-verbal mechanical responses. No synthesized or cloned speech is used.
The four-faction expansion adds 122 distinct recordings, leading fast gameplay
banks with shorter responses while retaining longer alternatives in rotation.
The Canoness uses damage reactions for setbacks because her catalog has no
morale/under-fire category. The full eight-racer roster has 261 recordings.
The catalog URL, original URL, source hash, processing and event mapping are
recorded in each kart's `voice-sources.json`; third-party audio is separately
attributed and is not covered by the code or original-art licenses.

Model sources are `mods/source/<kart_id>.blend` for each driver,
with matching `-icon.svg` portraits. Each source contains labelled mesh pieces,
a rig, animation markers and packed textures. Exclude the studio floor, lights
and camera from game exports. The seven companion racers use a 1024 × 1024
colour atlas each, with 512 × 512 normal and gloss maps. Advanced lighting
shows the surface relief, reflections and illuminated details.

To rebuild a single racer while keeping its sound settings, HUD icons and
game configuration, use the model-only option. For example, run

```bash
GRID_MODELS_ONLY=1 tools/mod/blender.sh -b --factory-startup --python-exit-code 1 \
  --python tools/mod/create_roster.py -- --only ork_scrapbuggy
python tools/mod/check_roster.py --only ork_scrapbuggy
```

Use `create_more_factions.py` for the dozer, monowheel, walker and sidecar.
After all models have been saved, rebuild the main menu artwork with
`tools/mod/blender.sh -b --factory-startup --python tools/mod/create_interface_lineup.py`.
The roster checks cover body dimensions, texture sizes and tangent data.
Run `python tools/mod/check_vehicle_motion.py` to verify the moving tracks and legs.

Recreate the original three faction additions and fetch their recordings with

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_roster.py
python tools/mod/fetch_roster_voices.py
python tools/mod/check_roster.py
```

Generate only the four additional factions (leaves the earlier art intact):

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_more_factions.py
python tools/mod/fetch_roster_voices.py --expansion
python tools/mod/check_roster.py --expansion
python tools/mod/check_vehicle_motion.py
```

The art generator also accepts `-- --only sister_sidecar` (or another expansion
ID). The motion checker reads native SPM skin weights and animation records,
verifying moving transforms and clean 25-frame loops. The official Blender
SPM importer currently imports geometry without reconstructing animation rigs.

Generation overwrites these original source scenes and generated runtime art;
save manual edits separately. All meshes and icons are authored procedurally,
without downloaded commercial models. The voice fetcher supports `--only` with
any new kart ID and caches original downloads outside the repository.

Validation includes forward and reverse eight-faction races with zero rescues,
graphical inspection, and a separate live audio audit for each driver. Audits
use two racers so homing weapons have a target, with random inventory and nitro
use disabled and the auditioned driver parked between scripted animations. With
effects muted and Voice volume at 80%, actual OpenAL WAV captures verify audible
output, rotating attacks, duplicate suppression, ability and damage responses,
and result > damage > attack priority. Run `python tools/mod/audit_roster_voices.py`
(or add `--only` and a kart ID), then `python tools/mod/check_roster.py --live`.
Use `--expansion --jobs 2` on the audio runner and `--expansion --live` on the
checker to check only the four additional racers.
These use isolated test profiles and the silent OpenAL wave backend; the logs
and captures stay under `../logs/` and `../.local/`.

The Eldar victory recording also exercises a Vorbis short-tail regression:
its header advertises 396900 PCM bytes but the decoder returns 396254. The SFX
loader now stops at EOF and submits only decoded PCM, keeping the game responsive
and using the actual decoded duration. A decode error fails cleanly.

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

## Seven more faction tracks

Each faction now has a home course, with distinct silhouettes and scenery rather
than just a different colour scheme. The original stock tracks remain available.

![Eight faction circuits in the native game](previews/faction-tracks.jpg)

| Faction | Home course | Source track | New setting |
| --- | --- | --- | --- |
| Orks | **Da Scrap Speedway** | Old Mine | Looted mineworks, scrap cranes, red armour, tusk gates, glyph signs and industrial lanterns |
| Eldar | **Spiritstone Gardens** | Zen Garden | Wraithbone growths, spirit stones, sweeping webway arches, rounded sanctums and a violet horizon |
| Necrons | **Tombworld Wake-up Call** | Shifting Sands | Ash dunes, stepped tomb monoliths, gauss pylons, green conduits and abandoned skimmers |
| Chaos | **Warpforge Wrong Turn** | Fort Magma | Spiked foundries, eight-point markings, warp crystals, basalt thorns and ruined fortifications |
| T'au | **Greater Good Spaceport** | STK Enterprise | Rounded orbital docks, control domes, drone lamps, sensor dishes and orange/white port panels |
| Imperial Guard | **Last Ration Depot** | Hacienda | Desert command bunkers, vox towers, supply stacks, tank wrecks and scorched vegetation |
| Sisters of Battle | **Saint Celestine's School Run** | Ravenbridge Mansion | Convent bell towers, stained glass, reliquary lanterns, fleur-de-lis banners and sanctuary ruins |

Road and terrain textures, sky/background surfaces, architecture, signs, crates,
vegetation, lamps, water and atmospheric lighting are restyled. Each track has
14 original prop models and four humorous gate signs, plus bunkers, a major
faction landmark, ruins and abandoned vehicles around the lap. There are 2,213
new placements and 908 restyled instances of the original scenery libraries.
The menu thumbnails show the actual tracks in the native game.

Race meshes, route graphs, lap checks, pickup positions, scripted hazards and
forward/reverse conditions are retained. Track-local library overrides keep the
original collision meshes, shapes and transforms as hidden physical bodies;
the replacement art and extra dressing are non-colliding. Original lantern light
positions and the mansion's script-referenced prop identity are retained.
Local copies of shared material definitions preserve gravity, adhesion, surface
effects and slowdown settings when textures are replaced. In particular, the
convent's banked sections still use the original gravity-enabled surfaces.

The faction race commands select their home track automatically. To race
a different driver on any themed course, choose it in the game's track menu or:

```bash
STK_TRACK=necron_tombway ./tools/mod/race_factions.sh ork_scrapbuggy
```

The **Tiny Wheels, Big Galaxy** Grand Prix visits all eight faction tracks,
including Macragge, for three laps each.

Runtime variants are `data/tracks/<track_id>/`. Each contains a
`faction-manifest.json` with source hashes, placement records, texture mappings
and preserved library colliders. Editable prop collections are in
`mods/source/<track_id>.blend`; original texture SVGs are in the matching source
directory. The generator reads installed stock assets and overwrites generated
variants and sources; save manual edits separately before regenerating.
Original track, shared texture and library credits are preserved, with new art
attributed in each variant's `MOD-CREDITS.txt`.

### Rebuilding the racing surfaces

[Compare the eight courses](../docs/visual-update/README.md#reading-the-road)
before choosing an edit. Macragge uses `tools/mod/outpost_deck.py` with
`create_outpost.py`. For Speedway, Gardens and Tombworld, edit the preserved
`road.svg` under `mods/source/<track_id>/` and rebuild the corresponding
track. Tombworld's `road_gloss.svg` controls the kerb lighting.

For Warpforge, Spaceport, Depot and Saint Celestine's, edit `raceway.svg`
and `raceway_gloss.svg` in the corresponding source directories. The blue
channel controls emission. Run `python tools/mod/raceways.py` from the repo
root to refresh all four existing tracks using rsvg-convert or Inkscape
and FFmpeg. This rewrites local surface textures, materials and manifest
entries. The full track builder also applies these edits. Check the changes
with `python tools/mod/check_faction_tracks.py` before committing.

The graphical depot audit also exposed a shutdown lifetime bug: cached mesh
buffers could retain shader references after the OpenGL device was destroyed.
The shader manager now unloads its programs while the context is alive, so a
later shared-reference destructor safely performs an empty unload.

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_faction_tracks.py
python tools/mod/check_faction_tracks.py
python tools/mod/audit_faction_tracks.py --jobs 2
```

The builder accepts `-- --only chaos_warpforge` for one variant. The native
audit runs full eight-racer laps in both directions with isolated preferences.
For graphical checks, use `--graphical --only ork_scrapyard eldar_spirit_garden
--jobs 2` (then the other tracks); this captures 38 seconds of each race with
advanced lighting. Run `check_faction_tracks.py --live` after both sets of checks.
Run `python tools/mod/update_faction_previews.py` to refresh the menu thumbnails
and contact sheet from those captures.
Logs and raw screenshots stay outside the repository in `../logs/` and
`../.local/data/supertuxkart/screenshots/`.

## Original faction soundtrack

[Listen to the 103-second soundtrack preview](previews/faction-soundtrack-preview.mp3)
([chapter timings](previews/faction-soundtrack-preview.json)).

Nine original themes replace the music on all eight faction maps and the menu.
Each racing theme has a separately rendered, faster final-lap arrangement with
extra rhythmic detail. Keys and instrument tuning stay consistent across the
transition. The game uses its normal final-lap crossfade and Music volume control;
character voices keep their independent volume control.

| Course / faction | Original theme | Musical character | Normal / final-lap BPM |
| --- | --- | --- | --- |
| Macragge / Ultramarines | **Pauldron Parade** | Noble brass, organ, choir and marching snare | 112 / 131 |
| Scrapyard / Orks | **Da Brake Pedal Is Optional** | Distorted guitar, scrap percussion and syncopated bass | 138 / 161 |
| Spiritstone Gardens / Eldar | **Runes in the Racing Line** | Flowing 6/8 harp, flute, spirit bells and airy strings | 100 / 117 |
| Tombworld / Necrons | **Sixty Million Second Pit Stop** | Mechanical bass clock, metallic percussion and glassy sequences | 110 / 129 |
| Warpforge / Chaos | **Warp Speed Wobble** | Lurching 7/8 drums, uneasy choir, distorted bass and furnace bells | 116 / 136 |
| Spaceport / T'au | **Greater Grid Position** | Clean electronic pulse, synth brass and spacious pads | 126 / 147 |
| Supply Depot / Guard | **Tea Break at Full Throttle** | Parade-ground snare, trumpet, trombone and pizzicato | 120 / 140 |
| Convent / Sisters | **Hymn for the School Run** | Processional 3/4 organ, layered choir and sanctuary bells | 108 / 126 |
| Menu / character selection | **Tiny Wheels, Big Galaxy** | Brass-and-choir overture with a playful celesta reply | 108 |

The listening shortlist includes Doyle W. Donehoo's
[Dawn of War II faction themes](https://warhammermusic.bandcamp.com/album/warhammer-40000-dawn-of-war-ii-original-soundtrack),
Guillaume David's [Mechanicus](https://warhammermusic.bandcamp.com/album/warhammer-40000-mechanicus-original-soundtrack),
Jesper Kyd's [Darktide](https://warhammermusic.bandcamp.com/album/warhammer-40000-darktide-original-soundtrack),
the [Speed Freeks score](https://warhammermusic.bandcamp.com/album/warhammer-40000-speed-freeks-original-soundtrack),
and Inon Zur's Dark Crusade T'au theme. Specific references, credits and selection
notes are recorded in `mods/source/music/references.json`. Their instrumentation
and atmosphere informed this original score; the compositions and note events
are authored for the kart mod.

There are 17 editable Type 1 Standard MIDI files (480 ticks per quarter note)
and matching note-event JSON sources under `mods/source/music/`: nine normal
themes plus eight final-lap variants. The runtime score is 44.1kHz stereo Vorbis
under `data/warhammer/music/`, because STK's music streamer plays Ogg rather than
MIDI. Each theme has nine instrumental/percussion stems and marked sections.
Normal racing loops last roughly 67–80 seconds, with 57–69-second final-lap
arrangements and a 53-second menu overture.

Render instruments come from **GeneralUser GS 2.0.3**, by
[S. Christian Collins](https://www.schristiancollins.com/generaluser.php), through
the MIT-licensed TinySoundFont/TinyMidiLoader. The pinned bank and renderer
dependencies are cached in `../.local/music-tools/`, with hashes verified by
`setup_music_tools.py`. No system installation is needed. Bank and synthesizer
licenses and the pinned dependency manifest are preserved with the music sources.
Original MIDI compositions and rendered recordings are licensed **CC BY 4.0**;
see `data/warhammer/music/MUSIC-CREDITS.txt`.

The renderer warms sample releases across repeated cycles, adds circular room
reflections, masters toward -19 LUFS, and applies short fades after processing.
Whole-file EOF looping preserves the final partial Vorbis buffer. The generated
`.music` definitions deliberately omit explicit loop-end values for full-file
loops. The music overlay handles both the early title-music lookup and ordinary
track music discovery. Art regeneration retains the new music assignments.

```bash
python tools/mod/setup_music_tools.py
python tools/mod/create_faction_music.py --jobs 2
python tools/mod/check_faction_music.py
python tools/mod/preview_faction_music.py
```

Use `--only ork_scrapyard` on the composer for one faction. Regeneration
overwrites generated MIDI, JSON, rendered Ogg and music descriptors; save manual
DAW/MIDI edits separately. Edit the composition specifications in the generator
to regenerate a changed arrangement.

Native verification captures the actual OpenAL output with effects and voices
muted. Audio fingerprints confirm both normal and final-lap arrangements, and
their order, with correlations above .98. The Macragge test also captures a full
58.626-second final-lap repeat and checks its timing. The menu test enters the
real Audio screen and matches the menu music. These use isolated preferences
and the silent OpenAL wave backend, leaving normal player settings intact.

```bash
python tools/mod/audit_faction_music.py --only macragge_outpost --seconds 84
python tools/mod/audit_faction_music.py --only ork_scrapyard eldar_spirit_garden \
  necron_tombway chaos_warpforge --jobs 2
python tools/mod/audit_faction_music.py --only tau_orbital_port \
  guard_supply_depot sisters_convent menu --jobs 2
python tools/mod/check_faction_music.py --live
```

The opt-in `--music-audit` developer flag permits music during profiling and
requests the normal final-lap transition after twelve seconds. Ordinary profiling
stays silent. Checks cover MIDI/event integrity, unique sources, stereo decoding,
duration, headroom, loop seams, map/menu assignments, actual mixer playback and
the final-lap transition. Raw captures and logs stay outside Git under
`../.local/music-audit-*/` and `../logs/`.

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

The HD prototype adds articulated gauntlet bands, inset red lenses, a layered
chest emblem, rear turbine vents, a chapter badge, springs and striped wheel
rims. The kart shares a 2048 × 2048 colour atlas across its body and wheels.
The 1024 × 1024 normal and gloss maps add relief and reflections with advanced
lighting enabled. [Surface generator](../tools/mod/trike_finish.py) uses
Blender's bundled NumPy. The body retains its original physics dimensions.
Run `python tools/mod/check_ultramarine.py` after exporting.

The [Macragge start gate](source/macragge-outpost/start-gate.blend) is a
separate editable scene. It uses the existing outpost palette and the
original non-colliding placement. Rebuild only the gate from the checkout
root with the following command.

```bash
OUTPOST_GATE_ONLY=1 tools/mod/blender.sh -b --factory-startup --python-exit-code 1 \
  --python tools/mod/create_outpost.py
python tools/mod/check_outpost.py
```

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
animation markers, packed enamel and normal maps, and a studio lighting setup. The floor,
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
