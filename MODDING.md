# Warhammer kart development workspace

This fork is the starting point for a Warhammer-themed SuperTuxKart mod.
The first playable character is an oversized Ultramarine riding a tiny combat
trike. The mod uses Warhammer 40,000 as its starting setting, with a playful tone.
See [the trike guide](mods/README.md) for the asset, source file and regeneration commands.

## Workspace layout

Keep these directories next to each other:

```
warhammer-kart/
  stk-code/       Git fork: engine, game logic and configuration
  stk-assets/     Upstream runtime assets, checked out with SVN
  stk-blender/    Official Blender exporters, checked out with Git
  authoring/      New .blend files, textures and audio source files
  logs/          Local build and verification results
  .local/        Project-specific preferences and caches
```

Upstream URLs:

- Code: https://github.com/supertuxkart/stk-code
- Runtime assets: https://svn.code.sf.net/p/supertuxkart/code/stk-assets
- Exporters: https://github.com/supertuxkart/stk-blender
- Art tooling guide: https://supertuxkart.net/Installing_Tools

Do not commit downloaded runtime assets or build outputs to the code fork.
The small, self-contained trike source is versioned in `mods/source/`, with its
generator in `tools/mod/`. Use Git LFS or a separate art repository for larger
binary source files. Keep source and licence information with each asset.

## Tools

- GCC, CMake, Ninja and ccache: build the C++ game.
- GDB: debug the game; compilation generates a symbol-enabled build.
- clangd: C++ navigation and completion using `compile_commands.json`.
- Blender and the official STK add-ons: model, animate and export karts/tracks.
- GIMP: textures and image editing.
- Inkscape: vector emblems, signs and interface artwork.
- Audacity and FFmpeg: sound effects, music editing and audio conversion.
- Git/GitHub CLI, Git LFS and Subversion: source control and upstream assets.

The Linux library dependencies are listed in upstream `INSTALL.md`.
The local setup uses Arch/Omarchy packages.

To recreate this workspace on another Omarchy machine:

```bash
omarchy-pkg-add-curated github-cli
omarchy pkg add gcc clang cmake ninja make pkgconf git subversion ccache gdb \
  openal libogg libvorbis freetype2 harfbuzz curl bluez-libs openssl \
  libpng zlib libjpeg-turbo sdl2-compat shaderc \
  blender gimp inkscape audacity ffmpeg git-lfs
mkdir -p ~/Work/warhammer-kart
cd ~/Work/warhammer-kart
git clone https://github.com/sthuizen/stk-code.git
git -C stk-code remote add upstream https://github.com/supertuxkart/stk-code.git
git -C stk-code fetch origin mod/setup
git -C stk-code switch --track origin/mod/setup
git clone https://github.com/supertuxkart/stk-blender.git
svn checkout https://svn.code.sf.net/p/supertuxkart/code/stk-assets stk-assets
mkdir -p authoring logs
git -C stk-code lfs install --local
```

## Build and play

Run from `stk-code`:

```bash
./tools/mod/build.sh
./tools/mod/play.sh
```

The build uses four workers by default. Override with `BUILD_JOBS=2` if Blender
or other memory-intensive tools are open. Additional arguments to `build.sh`
are passed to CMake. In-game recording is disabled; use external screen capture.
Vulkan shader compilation uses the installed shaderc library.

`play.sh` keeps saves, preferences and caches inside this workspace. It does not
use a separately installed SuperTuxKart's player profile.

## Create assets

```bash
./tools/mod/blender.sh
```

This launcher enables the SPM and SuperTuxKart exporter add-ons and points them
at `stk-assets`. Preferences stay inside the workspace. Save source work in
`../authoring/`, then export runtime files into the appropriate mod asset folder.
Blender's File > Export menu contains SPM, STK Kart, STK Track and STK Materials.

Check the mesh export/import pipeline without opening a window:

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/check_blender.py
```

## Upstream updates

```bash
git fetch upstream
svn update ../stk-assets
git -C ../stk-blender pull --ff-only
```

Review upstream changes before merging into the mod branch, then rebuild and
repeat the export and game checks. Runtime assets and exporter versions used in
the initial verification are recorded in [the verification notes](docs/mod-setup-verification.md).
