# Frame pacing review · 40-K(art) PR #1

**Decision.** Keep the optional diagnostic and remove the experimental cap.
Use the existing graphics controls. The matched Linux samples show no
consistent throughput improvement that warrants changing the renderer,
simplifying meshes or dropping texture detail.

[All circuit comparisons](tables.md) · [Per-run data](measurements.csv) · [Timing instructions](../FRAME-PACING.md) · [Draft PR](https://github.com/sthuizen/40kart/pull/1)

## What changed in the review

The baseline was [54647e4](https://github.com/sthuizen/40kart/commit/54647e4).
The original [experiment](https://github.com/sthuizen/40kart/commit/1ab7103) introduced
two independently enabled environment variables. The
[revision under test](https://github.com/sthuizen/40kart/commit/27e2c9d) keeps only
`FORTYKART_FRAME_TIMING=1`. No assets, physics, AI, faction tuning or network
protocol files differ between those revisions.

1. **Pacing.** The proposed override applied in menus as well as races. It
   could sleep after a blocking swap when VSync was enabled. Its recording
   guard applied only when the separate recording limit was active. Profile
   mode and the built-in benchmark bypassed the experiment, so testing it
   only with `--profile-time` would have missed these issues. The entire
   throttle block now matches main. There is no second wait to tune.
2. **Measurement.** The original histogram truncated each millisecond.
   A 20.9 ms interval could appear as 20 ms and a 33.9 ms interval as 33 ms.
   A world pointer also counted loading, menus over a race and end sequences.
   The revised upper bounds use tenths of a millisecond, a distinct overflow
   result, and an active-phase check on both sides of each interval. The
   histogram is only allocated when enabled in a graphical process.
3. **Portability.** Timing is compiled out of server-only builds. Counts are
   formatted as strings to avoid differing 64-bit printf conventions. Tests
   cover disabled storage, exact 50 ms, fractional thresholds, discontinuities,
   overflow and average FPS. The original and revised Linux clients compiled.
   Neither the changed timing code nor the main-loop file produced compiler
   warnings in the local Release builds. The Windows cross-build did emit
   warnings in unrelated engine and third-party sources.

## Matched Linux results

These are application swap-return intervals. They cannot tell how many frames
a monitor displayed. Each FPS and percentile column below is the median of
the 24 runs per build for that workload, across the eight courses. The last
column gives each course equal weight by taking the median of the eight
per-course percentage changes. That statistic can differ in sign from the
change between pooled medians.

| Workload | FPS main → revised | p95 ms | p99 ms | Median course FPS change |
| --- | --- | --- | --- | --- |
| One kart | 278.3 → 282.2 | 4.4 → 4.4 | 4.9 → 4.8 | −1.36% |
| Eight karts | 243.4 → 242.5 | 5.0 → 5.2 | 5.4 → 5.6 | −0.62% |
| Two views, eight karts | 153.1 → 157.8 | 7.6 → 7.2 | 8.0 → 7.7 | +1.19% |

Across 23,967 baseline and 23,918 revised offline intervals, none exceeded
50 ms. The highest individual run p95 and p99 were 9.18 and 9.65 ms.
The sampled opening sections cleared the proposed 20 ms, 33.3 ms and 1%
thresholds. This does **not** certify full laps, cold starts or physical
display pacing. A second view cost far more than seven extra AI drivers.
A single short run should not be used to rank close results.

## Reproduction and interpretation

- Linux x86-64, Ryzen 5 7640U, Radeon 760M integrated graphics, Mesa 26.3.1
  radeonsi, OpenGL 4.6, SDL 2.32.74. Both local clients used the same
  CMake Release configuration with GCC 16.2.1 and `-O1 -DNDEBUG`. They read
  the same project data and sibling base asset directory (revision 18627).
- 1024 × 768, SDL offscreen OpenGL, VSync disabled, animated characters,
  dynamic lighting, 100% render target scale, 1024 shadows, full particles,
  geometry 4, MLAA, SSAO, anisotropy 16, high-definition textures and
  texture compression. Motion blur and PCSS were off. Separate scratch
  profiles kept personal settings untouched. No sound. Performance runs
  left the new diagnostic off unless marked `timing`.
- After initializing the graphics configuration at preset 6, use the same
  saved profile and seed with each binary. The eight-kart example is
  `--race-now --track=necron_tombway --kart=ultramarine_trike --numkarts=8 --no-sound --windowed --screensize=1024x768 --seed=17 --profile-time=2`.
  Use one kart for solo. Profile mode drives the karts automatically and
  bypasses normal pacing. It is a throughput experiment. The separate cap
  checks used ordinary race mode.
- For split-screen, a test-only replacement of the ProfileWorld translation
  unit set two local views via `setNumPlayers(0, 2)` and created cameras 0
  and 1 for the last two AI karts. Both builds used the same fixture. A
  screenshot confirmed distinct top and bottom views. This exercises the
  split renderer without testing two physical controllers.
- Each offline trial starts a new process. Build order alternates by course
  and repetition. A Linux SDL interposer recorded monotonic time and process
  CPU time on return from each swap, with the same logging cost on both
  builds. Results use the final 1.5 seconds per launch to exclude loading.
  Percentiles use nearest rank. Cold cache trials redirect XDG and Mesa
  caches without evicting OS file pages. Launch time includes loading and
  driving. The graphics settings trials vary one option at a time.
- CPU percentages divide process CPU time by elapsed time across the sample.
  AMD GPU busy, VRAM and GTT readings were polled about every 75 ms using
  Linux DRM sysfs. Busy time is averaged. Memory columns are device-wide
  peaks in MiB, including the desktop. This integrated GPU shares system
  RAM. A full-looking 512 MiB VRAM pool alone is insufficient evidence of
  texture pressure. Thread stalls and GPU occupancy need separate tracing.

## LAN, settings and graphics investigation

One paired loopback session per course used a main server, a headless main
peer and one rendered client. Median FPS moved from 237.3 to 243.2, p95
from 5.4 to 5.1 ms and p99 from 6.0 to 5.6 ms. These 4.5-second samples
after loading are exploratory. A separate full Macragge race completed
across versions. No physical network or internet latency was tested.

On Tombworld, reducing RTT to 75% raised median FPS from 243 to 351.
Disabling shadows reached 359. These results suggest a substantial pixel
and shadow workload. Neither change is applied by default. Isolating caches
added 0.58 seconds to median launch-to-final-swap time. That includes
texture preparation and driver work, so it cannot all be attributed to shaders.

[OpenGL observations](graphics.csv) cover the last swap of separate cold
and warm eight-kart trials. Triangles count indexed instanced GL_TRIANGLES
submissions across passes, including repeated instances. Texture bytes
estimate tracked GL_TEXTURE_2D image levels from upload formats and deletion
calls, excluding other allocations and implicit mip levels. Compile and
link times cover CPU API calls only. Deferred work can occur later.
The data does not justify a new shader cache or reducing mesh detail.

## Validation limits

The original 60 cap delivered about 59 loop FPS with either requested swap
setting on Tombworld. Offscreen swaps returned immediately. A 144 Hz panel
cannot evenly divide its refreshes into 60 or 120 FPS without variable
refresh. Physical high-refresh pacing and input latency remain unmeasured.
The revised build emitted summaries only for literal 1 across nine flag
combinations. Headless gameplay tests and asset checks ran separately.

MSVC Release and boundary tests passed on Windows Server 2022. Native LAN
initially failed with missing DLL status 0xc0000135. The retry includes the
LLVM runtime. The local x64 installer uses LLVM-MinGW Release and the pinned
runtime. A silent Wine installation and headless race passed on Linux.
No native Windows presentation timings were captured. Do not treat the
offscreen numbers as Windows results or as approval to merge or release.
