# Linux rendering results

Each cell reads **main → revised PR**. The arrows compare builds, not changes over time. Each offline cell is the median of three runs per build. LAN uses one short session per build and course. Percentiles are in milliseconds. CPU is the rendering process as a percentage of one logical CPU. GPU is device-wide busy time.

## One kart

| Circuit | FPS | p95 | p99 | CPU % | GPU % |
| --- | --- | --- | --- | --- | --- |
| Macragge Motor Pool | 248.0 → 237.2 | 4.35 → 5.10 | 4.61 → 5.40 | 24 → 29 | 74 → 75 |
| Da Scrap Speedway | 294.2 → 291.9 | 3.81 → 3.87 | 3.95 → 4.14 | 44 → 45 | 72 → 71 |
| Tombworld Wake-up Call | 298.8 → 292.1 | 3.85 → 4.30 | 4.60 → 4.78 | 28 → 28 | 74 → 77 |
| Spiritstone Gardens | 304.9 → 301.1 | 3.55 → 3.64 | 3.82 → 4.06 | 27 → 27 | 75 → 75 |
| Last Ration Depot | 276.7 → 286.6 | 4.46 → 4.10 | 4.89 → 4.45 | 30 → 26 | 74 → 76 |
| Greater Good Spaceport | 229.9 → 218.7 | 5.48 → 5.58 | 5.95 → 6.07 | 30 → 34 | 75 → 74 |
| Warpforge Wrong Turn | 286.0 → 291.7 | 4.15 → 4.17 | 5.04 → 4.82 | 27 → 25 | 76 → 76 |
| Saint Celestine’s School Run | 201.4 → 198.4 | 5.86 → 5.95 | 6.16 → 6.33 | 31 → 30 | 74 → 75 |

## Eight karts

| Circuit | FPS | p95 | p99 | CPU % | GPU % |
| --- | --- | --- | --- | --- | --- |
| Macragge Motor Pool | 216.2 → 220.4 | 5.75 → 5.12 | 6.34 → 5.33 | 41 → 39 | 77 → 78 |
| Da Scrap Speedway | 273.9 → 273.0 | 4.11 → 4.05 | 4.51 → 4.28 | 51 → 52 | 72 → 72 |
| Tombworld Wake-up Call | 269.7 → 242.9 | 3.96 → 5.42 | 4.26 → 5.88 | 34 → 50 | 75 → 74 |
| Spiritstone Gardens | 269.2 → 266.7 | 4.31 → 4.68 | 4.67 → 4.81 | 36 → 34 | 75 → 74 |
| Last Ration Depot | 242.5 → 256.2 | 5.18 → 4.29 | 5.60 → 5.19 | 46 → 43 | 75 → 78 |
| Greater Good Spaceport | 214.6 → 209.8 | 5.26 → 5.58 | 6.37 → 5.90 | 41 → 46 | 75 → 76 |
| Warpforge Wrong Turn | 257.6 → 251.4 | 4.30 → 5.00 | 5.20 → 6.16 | 42 → 39 | 77 → 75 |
| Saint Celestine’s School Run | 190.1 → 196.1 | 6.39 → 5.65 | 6.70 → 6.42 | 64 → 64 | 78 → 79 |

## Two viewports, eight karts

| Circuit | FPS | p95 | p99 | CPU % | GPU % |
| --- | --- | --- | --- | --- | --- |
| Macragge Motor Pool | 141.4 → 143.6 | 7.72 → 7.47 | 7.95 → 8.38 | 34 → 33 | 76 → 76 |
| Da Scrap Speedway | 226.0 → 220.8 | 5.07 → 4.95 | 5.62 → 5.19 | 38 → 39 | 70 → 70 |
| Tombworld Wake-up Call | 153.4 → 158.9 | 7.88 → 7.26 | 8.29 → 7.59 | 38 → 35 | 74 → 72 |
| Spiritstone Gardens | 171.3 → 172.7 | 6.52 → 6.29 | 6.90 → 6.98 | 34 → 35 | 71 → 71 |
| Last Ration Depot | 152.8 → 160.7 | 7.36 → 7.10 | 8.00 → 7.77 | 37 → 36 | 73 → 74 |
| Greater Good Spaceport | 141.9 → 140.0 | 7.78 → 8.11 | 8.28 → 8.76 | 37 → 34 | 72 → 72 |
| Warpforge Wrong Turn | 158.9 → 153.9 | 7.08 → 7.36 | 7.47 → 7.62 | 35 → 34 | 74 → 73 |
| Saint Celestine’s School Run | 123.1 → 127.6 | 8.77 → 8.23 | 9.23 → 8.85 | 38 → 40 | 76 → 75 |

## Loopback LAN

| Circuit | FPS | p95 | p99 | CPU % | GPU % |
| --- | --- | --- | --- | --- | --- |
| Macragge Motor Pool | 230.7 → 237.8 | 5.06 → 4.98 | 5.37 → 5.38 | 43 → 35 | 82 → 85 |
| Da Scrap Speedway | 243.9 → 257.1 | 5.17 → 4.92 | 5.73 → 5.54 | 58 → 55 | 76 → 77 |
| Tombworld Wake-up Call | 248.5 → 269.1 | 5.01 → 4.03 | 5.32 → 4.27 | 40 → 41 | 84 → 82 |
| Spiritstone Gardens | 268.0 → 231.0 | 4.66 → 5.76 | 5.38 → 6.29 | 46 → 51 | 82 → 80 |
| Last Ration Depot | 251.1 → 271.2 | 5.59 → 4.89 | 7.18 → 5.43 | 46 → 46 | 80 → 80 |
| Greater Good Spaceport | 216.7 → 226.2 | 5.87 → 5.41 | 6.21 → 5.79 | 48 → 46 | 82 → 82 |
| Warpforge Wrong Turn | 228.0 → 248.6 | 5.85 → 5.16 | 6.63 → 5.67 | 46 → 52 | 82 → 81 |
| Saint Celestine’s School Run | 195.3 → 202.0 | 6.41 → 5.40 | 8.51 → 5.84 | 54 → 48 | 81 → 82 |

## Tombworld sensitivity checks

The one-variable trials use the revised client with eight racers. The cold runs use isolated cache directories. Launch time includes startup and the two-second simulation.

| Trial | FPS | p95 | p99 | CPU % | GPU % | Launch to last swap (s) |
| --- | --- | --- | --- | --- | --- | --- |
| Reference | 242.92 | 5.42 | 5.88 | 49.73 | 74.40 | 2.61 |
| 75% RTT | 350.56 | 3.37 | 3.89 | 37.05 | 73.95 | 2.60 |
| Shadows off | 358.54 | 3.27 | 3.66 | 42.89 | 73.30 | 2.60 |
| Important particles | 263.20 | 4.39 | 4.98 | 30.99 | 75.20 | 2.60 |
| Geometry 2 | 264.88 | 4.33 | 4.87 | 33.80 | 76.15 | 2.62 |
| Timing on | 265.34 | 4.38 | 5.08 | 30.20 | 75.80 | 2.61 |
| Isolated caches | 263.30 | 4.46 | 4.96 | 35.09 | 69.65 | 3.19 |
