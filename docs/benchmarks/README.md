# Da Scrap Speedway driving tests

In forward races, AI drivers needed **81% fewer rescues** after the driving
changes. Their average finish time also fell by 2.6 seconds. The biggest
visible difference is on the winding section in the centre of the map.

![Rescue positions before and after the AI changes on the forward course](speedway.png)

## How we compared the builds

Each race used eight AI drivers, one lap and Expert difficulty. The test
rotated the starting grid and included classic and faction handling.
We paired results by direction, seed, handling mode, kart and starting slot.
A rescue counts each time a kart needs recovery, so one finish can account
for several rescues.

| Direction | Matched races per build | Finishes per build | Rescues before → after | Mean finish before → after |
| --- | ---: | ---: | ---: | ---: |
| Forward | 32 | 256 | 343 → 66 | 61.7 s → 59.1 s |
| Reverse | 23 | 184 | 221 → 39 | 64.3 s → 62.1 s |

The [raw comparison](speedway-comparison.csv) contains 32 reverse races for
the updated build and only 23 for the original. We excluded the nine unpaired
races from both the reverse comparison and its averages. The smaller sample
limits what we can conclude about reverse driving. Random race events can
change the results even with matching seed arguments.

The updated AI follows [direction-specific guidance](../../data/warhammer/racing-lines.xml)
and checks for stalled karts. Both changes were active together, so these
tests cannot separate their effects. The course geometry and checkpoints
stayed the same. These figures describe AI races on this course only.

[Repeat the tests](../../mods/FACTION_PREVIEW.md#repeating-the-tests) ·
[Course and contributor credits](../../THIRD_PARTY_NOTICES.md#december-2026-preview)
