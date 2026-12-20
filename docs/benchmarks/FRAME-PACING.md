# Experimental frame pacing

This branch is not a release. Existing defaults, physics, AI, assets and networking are unchanged. The current published installers predate the latest source preview; compare builds from the same main revision and matching assets.

## What changed
- FORTYKART_FRAME_TIMING=1 enables an in-memory histogram of wall-clock intervals between consecutive main-loop starts while a World exists and graphics are enabled. On normal exit, search the game log for FrameTiming. Includes pauses, countdowns and loading transitions while World exists; not GPU-only or presentation timestamps. Percentiles are 1 ms bins (1000 means >=1000 ms); average FPS is frames / elapsed sampled time. No per-frame logging or upload.
- FORTYKART_FRAME_CAP=60 or 120 enables an experimental offline cap even with VSync enabled. Other values leave existing behaviour intact. Existing recording, profile, benchmark, throttle and networking rules take precedence. No saved configuration changes. VSync and software pacing can interact poorly, especially at 144 Hz; compare VSync off and on, and revert if pacing worsens.

Linux (from a built checkout):
```sh
FORTYKART_FRAME_TIMING=1 ./tools/mod/play.sh --classic
FORTYKART_FRAME_TIMING=1 FORTYKART_FRAME_CAP=60 ./tools/mod/play.sh --classic
```

Windows PowerShell (from the directory containing the actual game executable, adjust name if needed):
```powershell
$env:FORTYKART_FRAME_TIMING = '1'
$env:FORTYKART_FRAME_CAP = '60'
# Launch the built game executable here, play a race, then exit normally.
Remove-Item Env:FORTYKART_FRAME_CAP
Remove-Item Env:FORTYKART_FRAME_TIMING
```

## Graphics investigation
The engine already provides resolution, RTT scaling, dynamic lights, shadows, particles, texture compression, geometry and VSync settings. Do not add redundant presets before reviewing the existing graphics UI. Use the same settings and monitor mode for paired runs. Try 100% and 75% RTT scale, shadows off, important-only particles, then reduced geometry individually; preserve animated drivers and track visibility. Record actual configuration and GPU driver. Test all eight courses, particularly Tombworld, Macragge and Scrap Speedway, with one and eight karts, split-screen, and LAN separately. Compare cold and warm runs; repeat at least three times. Collect external presentation timing (e.g. PresentMon on Windows) alongside internal summaries. The existing AI rescue benchmark measures driving, not rendering.

## Validation gates for Codex
1. Review main-loop diff and build Release on Linux and Windows; verify compiler warnings, log formatting, normal exit, no-graphics and server-only builds. No compilation or runtime testing has been performed by the author.
2. Confirm diagnostics off by default, valid/invalid cap values, no saved setting changes, and unchanged network/recording/profile/benchmark behavior. Check VSync interactions and input latency. Check that explicit cap does not alter simulation results or network compatibility.
3. Compare baseline and branch with matched settings; target p95 <=20 ms, p99 <=33.3 ms, <1% intervals >50 ms on agreed reference hardware at 60 fps. These are proposed targets, not results. Test uncapped and capped configurations; remove cap experiment if it harms pacing.
4. Run existing faction, track and LAN checks. Investigate GPU/CPU bottlenecks before changing assets, physics or engine scheduling. Consider shader warm-up, texture/mesh budgets and existing profiler markers only if measurements justify them.
5. Build a private/local Windows test installer only after validation. Do not merge or publish without Neil's approval. README identifies unresolved third-party voice redistribution rights; do not publish additional assets without resolving permissions.
