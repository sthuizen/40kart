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

These are application swap-return intervals. Across all 192 Linux trials,
none of the 99,270 intervals in the selected windows exceeded 50 ms. They cannot tell how many frames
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

Three paired loopback sessions per course used a main server, a headless
main peer and one rendered client. The first session ran on Linux 7.3.8,
the remaining two on 7.3.10. Each pair used one kernel and identical assets.
Median FPS moved from 246.0 to 241.7. Median p95 went from 5.0 to 5.1 ms
and p99 held at 5.6 ms. These 4.5-second samples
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
The final sampled view submitted 220,793 triangles on Speedway and
1,594,686 at Saint Celestine’s. Tracked image levels ranged from 129.6 MiB
on Tombworld to 153.1 MiB at the Spaceport. The course with the most
triangles was different from the course with the largest texture footprint.
The data does not justify a new shader cache or reducing mesh detail.

Across paired launches, median device busy time was 74.7% solo, 75.3% with
eight karts and 73.4% with two views. Median process CPU usage in the same
order was 29.1%, 42.1% and 36.1% of one logical core. In split-screen the
client produced fewer frames per second even with similar device busy time.
The RTT and shadow experiments are useful settings for a player to try
on a constrained GPU. No visual settings were changed for players.

## Windowed timing on the laptop

[Ordinary race measurements](display.csv) used the same Tombworld grid
at 1024 × 768 under Xwayland on Linux 7.3.10 and Mesa 26.3.1. Each run
used a 1,000 FPS menu ceiling, one process and the last three seconds of
a five-second trace. The timing flag was enabled. Main ignores it.
The previous PR is labelled `pr` and the revised client `fixed`.
Requested VSync selected adaptive swap interval −1. With VSync disabled
the experimental 60 and 120 caps reached 59.80 and 119.20 FPS.
The first uncapped main run was slower than the subsequent warm launches,
so these single trials should not be used to claim throughput gains.

| Adaptive VSync, 59.93 Hz | FPS | p95 ms | p99 ms | Mean swap call ms |
| --- | --- | --- | --- | --- |
| Main | 59.89 | 17.13 | 17.45 | 15.02 |
| Original PR, cap disabled | 59.88 | 17.00 | 17.16 | 15.08 |
| Original PR, 60 cap | 59.88 | 16.89 | 17.15 | 2.99 |
| Original PR, 120 cap | 59.88 | 16.94 | 17.03 | 15.05 |
| Revised | 59.89 | 16.95 | 17.42 | 15.04 |

The 60 cap shifted waiting outside the swap call with no throughput gain.
There was no observed stutter in this short sample. The recording and menu
conflicts and the redundancy with existing controls justify removing the
override. At fixed 144 Hz, 60 FPS requires 2.4 refresh periods per frame
and 120 FPS requires 1.2. Neither divides evenly. This arithmetic describes
a pacing risk, not an observed latency measurement.

## Gameplay and diagnostic validation

The original 60 cap delivered about 59 loop FPS with either requested swap
setting on Tombworld. Offscreen swaps returned immediately. A 144 Hz panel
cannot evenly divide its refreshes into 60 or 120 FPS without variable
refresh. Physical high-refresh pacing and input latency remain unmeasured.
The revised build emitted summaries only for literal 1 across nine flag
combinations. The server-only Release build succeeded. Asset, roster, motion and track
checks passed. In 32 one-lap headless races across the eight courses, both
directions and both handling modes, 256 karts finished with 80 rescues.
No headless timing summaries appeared. Three repeat Speedway races per
binary varied in finish statistics within each build even with seed 17.
Exact simulation equivalence cannot be inferred from those times. The
throttle, physics and AI paths are unchanged in the diff.

## Windows validation

The [native Windows Server 2022 run](https://github.com/sthuizen/40kart/actions/runs/50921458884)
passed MSVC x64 Release compilation, timing boundary tests, a Macragge LAN
race with two clients and Tombworld graphics checks with timing off and on.
The job includes OpenAL’s LLVM runtime and verifies upstream asset paths
and bytes against revision 18627. It uses the existing Linux package only
as a source for that data. The client and faction content come from this PR.

**The hosted Windows runner did not meet the 60 FPS target.** It used
llvmpipe software rendering at 800 × 600, preset 2. Timing enabled recorded
61 active intervals, 16.30 FPS, p95 66.6 ms and p99 96.1 ms. All 61 were
over 50 ms. Timing disabled produced no summary. The built-in profile
summary counted 362 updates in both trials, including multiple simulation
updates per frame. Its apparent 72–74 FPS cannot be used as display FPS.
This smoke test cannot establish a Windows GPU performance change.

### Private test installer

The local x64 installer uses LLVM-MinGW Release and the pinned
runtime. A silent Wine installation and headless race passed on Linux.
The installed Start-menu launcher also completed a graphical eight-kart
Tombworld run under Wine 11 using Radeon OpenGL. Its 182 active intervals
averaged 60.02 FPS with p95 17.2 ms and p99 17.4 ms. This is a compatibility
check, separate from the performance matrix.
No native Windows presentation timings were captured. Do not treat the
offscreen numbers as Windows results or as approval to merge or release.

The test installer is intentionally absent from GitHub. Its executable
matches the game code at `27e2c9d`. Later changes affect validation,
packaging and documentation. The local package uses a separate per-user
directory, profile and Start shortcut, without adding firewall rules.
Launch **40-Kart Frame Test 27e2c9d**, race, exit normally, then open
`%LOCALAPPDATA%\40Kart-FrameTest-27e2c9d\profile\stdout.log`.
Search for `FrameTiming`. To remove the test, delete the shortcut and
that versioned folder after saving any logs you need.

SHA-256 of the local installer is
`82e5e65fd250fa6ba5e3d2e84c8230e2a049f37bf1cec5589a29171785bd824c`.
