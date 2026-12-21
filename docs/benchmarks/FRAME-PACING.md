# Frame pacing on the performance branch

[Benchmark report](frame-pacing/README.md) · [Course tables](frame-pacing/tables.md) · [Run data](frame-pacing/measurements.csv)

The original experiment is preserved at [1ab7103](https://github.com/sthuizen/40kart/blob/1ab7103/docs/benchmarks/FRAME-PACING.md).
The revised client retains opt-in timing. **FORTYKART_FRAME_CAP has been removed.**
Use the existing video menu to select VSync or a fixed rate. On desktop the
list includes detected monitor refresh rates. There is no new default, saved
option, online mode or automatic graphics change.

## Record a race

On Linux, use a built checkout and exit normally after racing.

```sh
FORTYKART_FRAME_TIMING=1 ./tools/mod/play.sh --classic
```

In Windows PowerShell, start the installed executable from its own folder.
The separate private test launcher already sets this variable.

```powershell
$env:FORTYKART_FRAME_TIMING = '1'
try {
    Start-Process .\supertuxkart.exe -Wait
} finally {
    Remove-Item Env:FORTYKART_FRAME_TIMING
}
```

Search the game log for **FrameTiming**. Only the literal value `1` enables
logging. One line on normal loop exit aggregates eligible intervals across
races. Headless and server-only processes emit no summary. No per-frame file,
network upload or persistent profile option is added.

The steady clock measures consecutive main-loop starts in an active race
from GO to the delay before finish. Loading flags, inactive phases and a
paused loop interrupt the sample chain. Long stalls between two active starts
still count. A loop iteration can include multiple simulation steps. This
does not measure display presentation, GPU execution or input-to-photon delay.

- `intervals` counts positive sampled intervals. Average FPS divides that
  count by their combined duration.
- `p50_ms`, `p95_ms` and `p99_ms` are nearest-rank upper bounds rounded up
  to 0.1 ms. A value of -1 means that percentile exceeds 1,000 ms.
- `over_50ms` counts intervals strictly longer than 50 ms, with a percentage
  in `over_50ms_pct`. Enablement costs about 78 KiB for the histogram.

## Validation protocol

Use matched assets, drivers, monitor modes and configurations for both
clients. Run three or more alternating trials, separate cold and warm caches,
and compare the one-kart, eight-kart, split-screen and LAN cases. Keep the
AI rescue benchmark separate. Its simulation results cannot establish FPS.

For a 60 FPS target, check p95 at or below 20 ms, p99 at or below 33.3 ms and
fewer than 1% of intervals above 50 ms. A short offscreen run alone cannot
establish those targets on a physical display. Record external presentation
timestamps alongside the log on Windows (for example with PresentMon).
At 60, 120 and 144 Hz compare VSync on, VSync off with a high ceiling, and
the existing menu's 60 and 120 settings. Record VRR and compositor state.
Use a latency sensor or high-speed input/display capture for latency claims.
Avoid changing resolution, shadows, geometry and particles together.

Run the boundary checks from the repository root.

```sh
c++ -std=c++11 -Isrc tools/mod/tests/frame_timing.cpp -o /tmp/40kart-timing-test
/tmp/40kart-timing-test
```

This branch is a private test candidate. No merge or release has been
approved. The [existing asset and voice restrictions](../../THIRD_PARTY_NOTICES.md)
still apply.
