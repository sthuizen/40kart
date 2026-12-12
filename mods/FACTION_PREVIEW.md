# Faction handling preview

After [local setup](#local-setup), open **40-K(art) Faction Preview** from the Linux application menu. Pick
**Training Cup**, highlight a driver to see their trait, then confirm the
selection. Start with seven opponents to practise drafting, or set AI karts
to zero for solo practice. The cup uses one lap each of Macragge Motor Pool,
Spiritstone Gardens and Tombworld Wake-up Call. The full Faction Circuit
still runs three laps on each of eight worlds.

![Training Cup](previews/interface/training.png)

## What to try

Each trait works automatically through the normal driving controls. Changes
are relative to the same driver's classic handling class.

| Driver | Try this |
| --- | --- |
| Ultramarine | Follow a rival closely. Drafting takes 20% less time to charge. |
| Ork | Use plasma on long straights. Boost duration increases 20% and consumption rises 6%. |
| Eldar | Take the inside line. The turning radius is tighter and drift rewards charge 12% sooner. |
| Necron | Recover from a missed corner. Rescue duration drops 25%. |
| Chaos | Save plasma for overtaking. The speed bonus rises 20% at a 15% higher consumption rate. |
| T'au | Use sustained boosts. Plasma consumption drops 8%. |
| Guard | Time your launch with the countdown for a 25% stronger starting boost. |
| Sisters | Hold a drift through the second reward tier for a 20% longer boost. |

![Selection screen](previews/interface/roster.png)

## Local setup

From the repository root with the matching runtime assets in `../stk-assets`
and the dependencies in [MODDING.md](../MODDING.md), run

```bash
tools/mod/build.sh -DCMAKE_BUILD_TYPE=Release
python tools/mod/install_launchers.py --preview --install
tools/mod/play.sh --faction
```

The launcher points to this checkout. Keep the checkout and its adjacent
asset folder together. Run the installer again after moving them.
Use the launcher's **Classic handling** action where supported, or run
`tools/mod/play.sh --classic`. The preview stores settings and data under
`../.local/faction`. Classic mode uses the existing development profile.
Both modes share the texture cache. Network races use classic physics even
when launched from the preview. The profile switch is made at startup.

## Testing

```bash
python tools/mod/benchmark_factions.py --output ../balance.csv
python tools/mod/check_network.py
```

The benchmark runs each of eight tracks at Expert difficulty with eight grid
rotations in each mode. Each AI driver starts once in each slot per track and
mode. The two modes use matching seed arguments. Results still vary across
runs. Use `--track ork_scrapyard --rotations 2` for a short comparison.
The CSV contains one row per finish, elapsed seconds, rescue counts and engine
parameters. The script checks the grid, finishing positions, timing bounds and
per-driver changes against [roster.xml](../data/warhammer/roster.xml).
The network check runs a classic server, a preview client and a classic
client through one local Macragge race.

## Da Scrap Speedway

On marked bends the AI now aims for the centre of the road, releases drift
and eases off the throttle before braking. The two directions have their
own [racing lines](../data/warhammer/racing-lines.xml). The changes apply
to AI drivers in both handling modes. Players still choose their own line.
The road, collision surfaces, pickups, checkpoints and lap rules are unchanged.

A second recovery check watches for a kart bouncing against scenery. It
requests a normal rescue if an active AI racer spends six seconds within
four metres of the same position. It measures movement in the world so a
missed checkpoint alone cannot trigger a rescue. This applies across tracks.

[See the rescue map, paired results and limitations](../docs/benchmarks/README.md).

### Repeating the tests

From the checkout root, run

```bash
python tools/mod/check_faction_tracks.py --only ork_scrapyard
python tools/mod/benchmark_factions.py --track ork_scrapyard --direction both \
    --repeats 2 --output ../speedway-results.csv --traces ../speedway-events.csv
python tools/mod/check_network.py --track ork_scrapyard
```

The benchmark runs 64 one-lap races with eight karts each. The results
file contains one row per finish. The trace file contains one row per
counted rescue with the simulation tick, speed, distance along the route
and world coordinates. Use X and Z to map incidents. Distance alone can
point to a different stretch of road when the kart has fallen from a bridge.
Omit `--track` and `--repeats` to run all eight tracks once per grid rotation
and direction. Randomised race events can cause different results on reruns.

To tune another section, identify the graph nodes in the course's
`quads.xml` and `graph.xml`. Set the expected node count and specify
inclusive, non-overlapping ranges in ascending node order under each
direction. Speeds are in metres per second. The loader ignores invalid
ranges and skips a course if its node count changes. Untuned sections
continue to use the normal AI racing line.
