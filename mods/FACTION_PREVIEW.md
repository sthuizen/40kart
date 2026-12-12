# Faction handling preview

Open **40-K(art) Faction Preview** from the Linux application menu. Pick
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
