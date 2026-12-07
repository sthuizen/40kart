<!-- 40kart-linux-package-workflow -->
40-K(art) Linux packages for **64-bit x86 PCs (amd64/x86_64)** and **ARM64 (arm64/aarch64)**. Both Debian DEB and RPM formats contain the full game, faction assets, original scores, voices and consolidated attribution/licence notices. Networking is enabled. Only the main **40-K(art)** app launcher is installed.

These are broad-compatibility **test packages**, not official Debian, Ubuntu, Fedora or other distribution packages. They are built on an AlmaLinux 8 / glibc 2.28 baseline, with private application libraries; the host supplies its native graphics drivers and platform integration. OpenGL is enabled; Vulkan and the optional video recorder are disabled in these portable Linux builds. A desktop, working OpenGL 3.3+ graphics and the correct CPU architecture are required. 32-bit x86, ARMv7, non-glibc systems, immutable-system installation policies and every historical or future derivative are not covered by a promise of universal support.

The release is published only after clean install, dependency resolution, a two-client LAN race and a software-rendered main-menu check pass on **Debian 12/13, Ubuntu 22.04/24.04, AlmaLinux 8/9, Fedora and openSUSE Tumbleweed**, on each architecture. Test image versions are captured in the workflow's verification artifacts. Compatible derivatives such as Mint, Pop!_OS, Rocky and other RPM families are expected to work where they supply the declared dependencies; they are not individually certified by those base-system tests. Debian-format and RPM-format packages are built directly, not converted with alien.

## Install

Choose the CPU-matching file and install it with the distribution's package manager so native dependencies are resolved:

- Debian/Ubuntu/Mint: `sudo apt install ./40kart_0.1.1_amd64.deb` (use the `arm64` file for ARM64).
- Fedora/RHEL-family: `sudo dnf install ./40kart-0.1.1-1.x86_64.rpm` (use the `aarch64` file for ARM64).
- openSUSE: `sudo zypper install ./40kart-0.1.1-1.x86_64.rpm` (use `aarch64` for ARM64).

These personal-project packages are unsigned; verify the download against `SHA256SUMS.txt`. A package manager may ask you to accept the local package. Do not disable signature checks globally. The game starts with `40kart` or from the application menu. It installs under `/opt/40kart`, with a separate `/usr/bin/40kart` entry, and does not replace the system's SuperTuxKart executable. Uninstall using `sudo apt remove 40kart`, `sudo dnf remove 40kart` or `sudo zypper remove 40kart`; user saves/configuration are retained.

For LAN play, all machines should have this game's matching roster/assets. Windows-host / Omarchy-client play was confirmed by the maintainer on 7 December 2026. A Linux firewall may need UDP 2757 (discovery) and UDP 2759 (hosting); installing the package does not disable or reconfigure your firewall. Internet hosting is separate and may require an account, server configuration and router port forwarding.

## Credits and permission status

This is an unofficial, personal hobby project by sthuizen, based on **SuperTuxKart**. No monetisation is intended. Warhammer 40,000 and associated underlying IP belong to **Games Workshop Limited** and applicable rights holders. This is not an official or endorsed Games Workshop, Relic or SuperTuxKart product.

Engine code follows GPL-3.0-or-later; art, original music, fonts, upstream assets and libraries retain their individual terms. **Dawn of War voice recordings and underlying Warhammer-IP permissions are not documented as cleared.** They are not relicensed as GPL/CC material; attribution and free distribution do not themselves grant permission. See the installed `/opt/40kart/source-and-licenses/` notices and the repository's [LICENSE.md](https://github.com/sthuizen/40kart/blob/main/LICENSE.md), [IP_NOTICE.md](https://github.com/sthuizen/40kart/blob/main/IP_NOTICE.md) and [THIRD_PARTY_NOTICES.md](https://github.com/sthuizen/40kart/blob/main/THIRD_PARTY_NOTICES.md).

The release tag identifies the exact corresponding game source and packaging scripts. Base assets are SVN revision 18627. Private Linux library origins, source RPM names, hashes and notices are recorded in `source-and-licenses/linux-runtime.json` and `source-and-licenses/linux-runtime/`. Host-system libraries remain managed by the distribution.
