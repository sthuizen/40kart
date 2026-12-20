# A closer look at the grid and the eight circuits

[40-K(art)](../../README.md) · 20 December 2026 · Source preview

## From the trike to the full grid

Start with the Ultramarine's shoulder plates and front wheel. The new paint
follows the armour seams, and the wheel has a distinct metal rim. The trike
uses a 2048 × 2048 colour atlas and two 1024 × 1024 maps for relief and finish.
The seven companion racers use 1024 × 1024 colour and 512 × 512 detail maps.
Enable advanced lighting to see highlights and luminous accents.

These are in-engine captures. Open a picture at full size to inspect the
materials. Each driver's name links to the project's asset notice.

| Racer | Before | After |
| --- | --- | --- |
| [Ultramarine](../../data/karts/ultramarine_trike/ASSET-CREDITS.txt) | ![Ultramarine before](ultramarine_trike-before.png) | ![Ultramarine after](ultramarine_trike-after.png) |
| [Ork Warboss](../../data/karts/ork_scrapbuggy/ASSET-CREDITS.txt) | ![Ork Warboss before](ork_scrapbuggy-before.png) | ![Ork Warboss after](ork_scrapbuggy-after.png) |
| [Eldar Farseer](../../data/karts/eldar_gravbike/ASSET-CREDITS.txt) | ![Eldar Farseer before](eldar_gravbike-before.png) | ![Eldar Farseer after](eldar_gravbike-after.png) |
| [Necron Overlord](../../data/karts/necron_skimmer/ASSET-CREDITS.txt) | ![Necron Overlord before](necron_skimmer-before.png) | ![Necron Overlord after](necron_skimmer-after.png) |
| [Chaos Lord](../../data/karts/chaos_minidozer/ASSET-CREDITS.txt) | ![Chaos Lord before](chaos_minidozer-before.png) | ![Chaos Lord after](chaos_minidozer-after.png) |
| [Tau Commander](../../data/karts/tau_monowheel/ASSET-CREDITS.txt) | ![Tau Commander before](tau_monowheel-before.png) | ![Tau Commander after](tau_monowheel-after.png) |
| [Guard Commissar](../../data/karts/guard_scoutwalker/ASSET-CREDITS.txt) | ![Guard Commissar before](guard_scoutwalker-before.png) | ![Guard Commissar after](guard_scoutwalker-after.png) |
| [Sister Canoness](../../data/karts/sister_sidecar/ASSET-CREDITS.txt) | ![Sister Canoness before](sister_sidecar-before.png) | ![Sister Canoness after](sister_sidecar-after.png) |

## Reading the road

The quickest comparison is Tombworld. Follow the left kerb into shadow in
both shots. At Saint Celestine's, look past the rider to the first bend.
The light paving traces the turn against the dark walls. Each track name
links to its original course credits.

| Course and visual changes | Before | After |
| --- | --- | --- |
| **[Macragge Motor Pool](../../data/tracks/macragge_outpost/MOD-CREDITS.txt)** · Riveted steel and hazard paint frame the run through the new gate. | ![Macragge Motor Pool before](macragge_outpost-before.png) | ![Macragge Motor Pool after](macragge_outpost-after.png) |
| **[Da Scrap Speedway](../../data/tracks/ork_scrapyard/MOD-CREDITS.txt)** · Striped mine beams and worn decking mark the edge in the tunnels. | ![Da Scrap Speedway before](ork_scrapyard-before.png) | ![Da Scrap Speedway after](ork_scrapyard-after.png) |
| **[Spiritstone Gardens](../../data/tracks/eldar_spirit_garden/MOD-CREDITS.txt)** · Ivory paving separates the road from the verge on long curves. | ![Spiritstone Gardens before](eldar_spirit_garden-before.png) | ![Spiritstone Gardens after](eldar_spirit_garden-after.png) |
| **[Tombworld Wake-up Call](../../data/tracks/necron_tombway/MOD-CREDITS.txt)** · Jade slabs and luminous kerbs carry the line through the obelisk shadows. | ![Tombworld Wake-up Call before](necron_tombway-before.png) | ![Tombworld Wake-up Call after](necron_tombway-after.png) |
| **[Warpforge Wrong Turn](../../data/tracks/chaos_warpforge/MOD-CREDITS.txt)** · Copper seams and orange rails stand out against the rock. | ![Warpforge Wrong Turn before](chaos_warpforge-before.png) | ![Warpforge Wrong Turn after](chaos_warpforge-after.png) |
| **[Greater Good Spaceport](../../data/tracks/tau_orbital_port/MOD-CREDITS.txt)** · Cyan deck panels replace the large orange emblems under the arches. | ![Greater Good Spaceport before](tau_orbital_port-before.png) | ![Greater Good Spaceport after](tau_orbital_port-after.png) |
| **[Last Ration Depot](../../data/tracks/guard_supply_depot/MOD-CREDITS.txt)** · Pale paving and dashed amber shoulders continue into the tunnel. | ![Last Ration Depot before](guard_supply_depot-before.png) | ![Last Ration Depot after](guard_supply_depot-after.png) |
| **[Saint Celestine's School Run](../../data/tracks/sisters_convent/MOD-CREDITS.txt)** · Small inlaid stars keep the paving legible where the texture rotates across the bend. | ![Saint Celestine's School Run before](sisters_convent-before.png) | ![Saint Celestine's School Run after](sisters_convent-after.png) |

## What we checked

The Linux build completed **32 one-lap AI races** at game revision
`77a208f`. Each course ran forward and in reverse with both classic and
faction handling, using seed 17 and one grid rotation. All 256 entries
finished. The game recorded **78 rescues**.
[Inspect the individual results](races.csv) for finish positions, times and
rescues. This short run checks completion. It does not measure human
visibility, performance on other GPUs or changes in driver balance.

The asset checks covered kart dimensions, animation, interface layouts,
course geometry, checks and pickups. To repeat one course after
[setting up the build](../../mods/FACTION_PREVIEW.md#local-setup), run

```sh
python tools/mod/benchmark_factions.py --track necron_tombway --rotations 1 --direction both --jobs 3 --output tombworld.csv
```

## Sources and credits

[sthuizen](https://github.com/sthuizen) maintains 40-K(art). OpenAI Codex
assisted with procedural modelling, materials, tooling, checks and documentation.
The [editable Blender and SVG files](../../mods/source) accompany the
[generators](../../tools/mod). See the [mod guide](../../mods/README.md)
for rebuilding and the [track credits](../../THIRD_PARTY_NOTICES.md#track-adaptations)
for the original SuperTuxKart artists. Screenshots show the modified game
and retain the underlying artwork's rights and attribution requirements.
[Project licence](../../LICENSE.md) · [Fan project and IP notice](../../IP_NOTICE.md).
