# Initial Linux workspace verification

Verified on 5 December 2026, on Omarchy 4.6.0.

## Source versions

- Engine baseline: `b2a9f223326422aa2dd4eea28319b0c5115fde03`
- Runtime assets: SVN revision `18627`, clean checkout
- Official STK Blender scripts: `df1612d5238dd4cb7c72175400c4b4f130101fa1`

## Installed tooling

GCC 16.2.1, CMake 4.5.1, Ninja 1.13.2, ccache 4.14.1, GDB 18.1,
clangd (Clang 23.1.5), Blender 5.3.0, GIMP 3.2.8, Inkscape 1.4.4,
Audacity 3.7.9, FFmpeg, Git, GitHub CLI 2.106.0, Git LFS 3.8.1 and
Subversion 1.14.5. Linux build libraries were resolved successfully by CMake.

## Checks passed

- `tools/mod/build.sh`: full native game build, then a successful incremental build.
- `tools/mod/play.sh --version`: executable launches successfully.
- Native Blender background check: official add-ons enabled, cube exported to
  SPM and imported again with non-empty mesh geometry; clean exit.
- Graphical automated race: Lighthouse, four karts, five-second profiling run;
  clean exit using OpenGL 4.6 on AMD Radeon 760M graphics.
- Shell syntax, Python compilation and Git whitespace checks.

Race command, run from `stk-code`:

```bash
./tools/mod/play.sh --windowed --screensize=960x540 --no-sound \
  --race-now --track=lighthouse --numkarts=4 --profile-time=5 --seed=1
```

Detailed build, asset checkout, Blender and race output is stored locally in
`../logs/`. Checks that access the display or audio services must run outside a
restrictive filesystem sandbox; the Blender export itself also worked inside
the sandbox, but its audio shutdown stalled there.

## Baseline limitations

The build disables the optional in-game recorder. Optional ASTC texture encoding
is not installed. Vulkan shaderc support is compiled in; the graphical smoke
check exercised OpenGL. Upstream asset warnings about texture compression and
kartDirt shader fallbacks were logged during the race.

This setup does not yet add Warhammer vehicles, weapons or levels.
