# Linux installation packages

The `40kart-linux.yml` workflow builds full-game **DEB and RPM** packages for
**amd64/x86_64** and **arm64/aarch64**. Large package files belong in GitHub Releases,
not in Git source history. The repository retains the complete packaging recipe.

These are unofficial hobby-project test packages. They are not a promise that
every historical/future derivative or CPU type is supported. The release notes
state the actual test matrix and requirements; binary architecture must match
the target machine. See the project's `LICENSE.md`, `IP_NOTICE.md` and
`THIRD_PARTY_NOTICES.md` for mixed licensing and unresolved third-party permissions.

## Build and publish

On a GitHub-authenticated build machine:

```bash
gh workflow run 40kart-linux.yml --repo sthuizen/40kart --ref main -f version=0.1.1
```

Use a **new version** after a release has been published. A failed workflow can
resume its own unpublished draft; published packages are not silently replaced.
The draft is made public only after every verification job passes. Checksums are
published beside the packages. Failed candidates remain unpublished.

The workflow uses native x86_64 and ARM64 runners, with AlmaLinux 8 build
containers as the glibc 2.28 baseline. No build dependencies are installed on the
maintainer's Omarchy desktop. CMake builds the game with networking and OpenGL;
Vulkan, video recording and Wii Remote support are disabled in these portable
builds. Each format is created directly with CPack using gzip payloads for broad package-manager compatibility.
The game binary is stripped before RUNPATH preparation; RPM build-time rewriting
is disabled to preserve those ELF files and their recorded hashes. Runtime data
and notices are installed without executable bits.

`install_build_deps.sh`, `build.sh` and `package.py` can also be run in a matching
**disposable AlmaLinux 8 container** on a Docker-enabled build host. They are not
host setup scripts. The workflow shows the exact mounts, environment, source
revision and pinned asset export command.

## Runtime and installation layout

- `/opt/40kart/`: private game executable, complete data and application libraries.
- `/usr/bin/40kart`: launcher; it respects explicit asset-directory overrides.
- `/usr/share/applications/40kart.desktop`: the single main game menu entry.
- `/usr/share/icons/hicolor/`: game icons.
- `/usr/share/doc/40kart/` and `/opt/40kart/source-and-licenses/`: licence notices.

System SuperTuxKart files are not replaced. Package installation does not change
the user's firewall or saved controls/voice settings. User data stays outside
the package and survives removal. GPU drivers, glibc, the C++ runtime and platform
integration libraries remain native and are declared as package dependencies.
Application libraries use private ELF RUNPATHs rather than exporting a global
`LD_LIBRARY_PATH`. Their exact RPM origins, licence/source fields and notices
are recorded in `source-and-licenses/linux-runtime.json` and `linux-runtime/`.

## Verification

`verify.sh` runs only in a fresh target-distribution container. It uses the
native package manager, checks shared-library resolution, confirms the source
revision, completes a two-client LAN race, renders the real main menu with
Mesa/Xvfb and checks that the notice bundle and single launcher are installed.
Screenshots, OS release information and logs are retained as verification
artifacts. These container checks do not certify every hardware GPU/audio device
or internet-hosting configuration.

The separate `40kart-linux-verify.yml` workflow can retest published packages
without rebuilding them. Supply the package version, CPU
architecture and full source revision recorded in `build-info.json`. This
diagnostic workflow uses a read-only repository token and never publishes or
replaces packages. Unpublished candidates are verified by the main build workflow.

The intended matrix is Debian 12/13, Ubuntu 22.04/24.04, AlmaLinux 8/9, Fedora and
openSUSE Tumbleweed on both supported architectures. The workflow's successful
jobs and release notes, rather than file-extension compatibility alone, are the
evidence for a published package's supported baseline.
