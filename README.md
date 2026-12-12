# 40-K(art)

**Eight factions. Tiny wheels. Big galaxy.**

A lighthearted, unofficial Warhammer 40,000 fan kart racer by
[sthuizen](https://github.com/sthuizen), built on
[SuperTuxKart](https://supertuxkart.net/) and its contributors' work.
Oversized drivers squeeze onto absurdly small vehicles across eight faction
worlds, with themed pickups, weapons, menus, voices and an original soundtrack.

**This is a personal hobby project with no intention of monetisation.** It is
not an official Games Workshop product and is not affiliated with, endorsed,
sponsored or approved by Games Workshop, Relic Entertainment or the SuperTuxKart
team. Warhammer 40,000 and the associated setting, factions, characters, names,
insignia and other underlying intellectual property belong to Games Workshop
Limited and their respective rights holders.

![40-K(art) main menu](mods/previews/interface/menu.png)

## Faction handling preview

On Linux, launch **40-K(art) Faction Preview** or run
`./tools/mod/play.sh --faction`. Pick **Training Cup** for three one-lap races.
For the standard handling classes use `./tools/mod/play.sh --classic`.
The two launch modes keep separate local settings and records. Network races
always use classic handling. The preview is local to this development branch.
The published installers below predate these changes.

[Driving guide and balance checks](mods/FACTION_PREVIEW.md)

## Play

- [Windows x64 test installer and checksums](https://github.com/sthuizen/40kart/releases/tag/40kart-network-test-v0.1.0).
- On the development laptop, open **40-K(art)** from the application launcher,
  or run `./tools/mod/play.sh` from the checkout.
- Choose **Race**, **Faction Circuit**, **Split-screen** or **Network**. Eight
  faction racers are available; the original mascot vehicles are excluded from
  selection and random AI grids.

On 7 December 2026 the maintainer confirmed a real LAN race hosted by Windows
and joined from an Omarchy Linux laptop. Automated server/two-client LAN races
also passed separately on Linux and Windows. Internet hosting/matchmaking has
not been established by that LAN test.

For a LAN game, use **Network → Local networking → Create Server** on Windows.
On the laptop, choose **Network → Enter server address** and use the Windows
computer's LAN IP. Use compatible game builds with matching faction roster/track data and a
private LAN/Wi-Fi network.

See the [mod guide](mods/README.md) for the roster, tracks, soundtrack, editable
sources, build commands and checks. [Development setup](MODDING.md) describes the
workspace; [upstream build instructions](INSTALL.md) describe the engine build.
The local directory may remain named `stk-code`; it need not match the GitHub
repository name.

## Linux installation packages

[Download the Linux DEB/RPM release and checksums](https://github.com/sthuizen/40kart/releases/tag/40kart-linux-v0.1.1).

| System family | Regular 64-bit PC | ARM64 |
| --- | --- | --- |
| Debian, Ubuntu and compatible derivatives | `40kart_0.1.1_amd64.deb` | `40kart_0.1.1_arm64.deb` |
| RPM-based systems | `40kart-0.1.1-1.x86_64.rpm` | `40kart-0.1.1-1.aarch64.rpm` |

Use your package manager to resolve the native dependencies:

```bash
sudo apt install ./40kart_0.1.1_amd64.deb          # Debian / Ubuntu family
sudo dnf install ./40kart-0.1.1-1.x86_64.rpm      # Fedora / RHEL family
sudo zypper install ./40kart-0.1.1-1.x86_64.rpm   # openSUSE
```

Use the ARM64 filename instead on ARM64 machines. The packages install the full
game and one **40-K(art)** menu entry, with a `40kart` command. They use a glibc
2.28 baseline and require working OpenGL 3.3+ graphics. They are test packages,
not a guarantee for every historical/future distribution or hardware setup.
The release notes list the actual verified systems and installation details.
Version 0.1.1 passed [16 clean-distribution install, LAN-race and menu-render checks](https://github.com/sthuizen/40kart/actions/runs/47931862199):
Debian 12/13, Ubuntu 22.04/24.04, AlmaLinux 8/9, Fedora and openSUSE Tumbleweed,
on both architectures. Compatible derivatives are not individually certified.
See [Linux packaging instructions](tools/mod/linux/README.md) to rebuild them.

## Attribution and licensing

This is a **mixed-license project**, not a blanket GPL license for every file:

| Component | License / rights status |
| --- | --- |
| SuperTuxKart engine and this fork's game-code changes | GNU GPL version 3 or later; [COPYING](COPYING), existing file headers and third-party exceptions apply |
| Upstream tracks, scenery, GUI, textures, fonts and sounds | Individual original licenses and authors retained beside the assets; see [third-party notices](THIRD_PARTY_NOTICES.md) |
| Newly authored project models, textures and interface art | CC BY-SA 4.0 for the project's own contributions, subject to underlying third-party rights |
| Original project MIDI compositions, rendered scores, procedural engines and skid sounds | CC BY 4.0 for the project's own contributions; sample-bank and renderer notices retained |
| Dawn of War voice recordings | Proprietary third-party recordings; **redistribution permission is not documented**; excluded from the GPL/CC grants |
| Warhammer setting, characters and marks | Games Workshop / other applicable rights holders; no ownership or licence grant claimed by this project |

Read [LICENSE.md](LICENSE.md), [IP_NOTICE.md](IP_NOTICE.md) and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before reusing or redistributing
content. Per-asset notices and the [provenance inventory](licenses/provenance.json)
identify sources, changes and unresolved permissions. The existing Windows test
installer predates this consolidated audit; its release includes a supplemental
notices ZIP and checksum, and the release notes identify that fact.

Non-commercial hobby intent and attribution do **not** by themselves grant
permission to use third-party IP or recordings. This project does not claim that
its fan-game content has been legally cleared. The maintainer's no-monetisation
intent does not add a non-commercial restriction to the GPL or other existing
open licenses. All original copyright and license notices remain in force.

## Credits and rights-holder contact

Thank you to the SuperTuxKart developers, artists, musicians, translators and
library authors. [The original credits](data/CREDITS), track/library license
files and [the detailed notices](THIRD_PARTY_NOTICES.md) identify their work.
This fork is a modified fan project; changes must not be attributed to upstream.

For a source correction, missing credit or rights concern, please
[open a project issue](https://github.com/sthuizen/40kart/issues) identifying the
file, relevant rights and supporting source. No permission is inferred from a
lack of objection. The maintainer can investigate, correct credits, or remove or
replace material where appropriate.
