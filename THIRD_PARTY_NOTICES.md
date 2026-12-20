# Third-party credits, provenance and redistribution notes

Source inventory refreshed **20 December 2026**. This is a source/notice inventory, not a legal
clearance certificate. [LICENSE.md](LICENSE.md) defines the licence scope;
[IP_NOTICE.md](IP_NOTICE.md) covers Warhammer IP and hobby intent. Original
file-level notices and exceptions take precedence over the summaries below.

## SuperTuxKart and its contributors

40-K(art) is a modified fork of [SuperTuxKart](https://github.com/supertuxkart/stk-code),
not an independently written replacement engine. The engine, physics, race rules,
networking, UI framework and build system come from STK and its contributors.
See the full [upstream credits](data/CREDITS), copyright headers, Git history and
[GPL version 3 or later](COPYING). This project adds the faction roster,
procedural art, track variants, voices integration and volume control,
soundtrack, interface, ceremonies, packaging and audit tooling.

Runtime base assets come from
[stk-assets, SVN revision 18627](https://svn.code.sf.net/p/supertuxkart/code/stk-assets/).
The official [STK Blender exporters](https://github.com/supertuxkart/stk-blender)
were used for authoring/export. The exporters are separate tooling; their
license is not a blanket licence for exported art. Blender, Inkscape, FFmpeg,
Python and other locally installed tools retain their own terms; their
executables are not included merely because this project uses them to author assets.

## December 2026 preview

The 40-K(art) project is maintained by [sthuizen](https://github.com/sthuizen).
The faction tuning, Training Cup, Speedway driving guidance, benchmark tooling
and game-name edits were developed with assistance from OpenAI Codex.
These changes belong to this fork. The original contributors listed in
[data/CREDITS](data/CREDITS) created the underlying game and its systems.

- **Driving and map data.** The [Speedway comparison](docs/benchmarks/README.md)
  uses road geometry from Old Mine by Ivar ten Cate, Marianne Gagnon and
  Jean-Manuel Clémençon. The plotted rescue positions come from simulated
  races in this fork. The table below credits all three Training Cup courses.
- **Translations.** The [catalogs](data/po) retain the upstream translators'
  work, language-team records and translator credits. The project changed
  game names and related labels. Those edits have not received a full
  linguistic review by each translation team.
- **Track names.** The base track displayed as 40-K(art) Enterprise retains
  the original STK Enterprise assets and credits. Greater Good Spaceport is
  a separate adaptation of that track.

The preview adds no new voice recordings. The [source inventory](licenses/provenance.json)
and the permission limitations below still apply.

## Grid and circuit art

The December visual update was developed for [sthuizen](https://github.com/sthuizen)'s
40-K(art) project with OpenAI Codex assistance. The [gallery](docs/visual-update/README.md)
links each of the eight racers and eight tracks to its individual notice.

- [Trike materials](tools/mod/trike_finish.py), [companion racer details](tools/mod/grid_details.py)
  and the [menu lineup](tools/mod/create_interface_lineup.py) use the project's
  procedural models. The editable files are in [mods/source](mods/source).
- The [Macragge deck](tools/mod/outpost_deck.py), hand-authored SVG road
  patterns and [course lighting maps](tools/mod/raceways.py) use the original
  courses' mesh layouts and texture coordinates. The table below identifies
  their designers. The in-game captures show both upstream and project art.
- Blender, Inkscape, librsvg and FFmpeg support the authoring workflow.
  The [licence scope](LICENSE.md) and [Games Workshop IP notice](IP_NOTICE.md)
  apply throughout. This update adds no recordings and changes no permissions.

## Track adaptations

| 40-K(art) track | STK base track | Principal upstream credit from retained notices |
| --- | --- | --- |
| Macragge Motor Pool | Lighthouse | Jean-Manuel “samuncle” Clémençon, Marianne “Auria” Gagnon; Matthew Trescott and other file-level contributors |
| Da Scrap Speedway | Old Mine / mines | Ivar ten Cate; Marianne Gagnon and Jean-Manuel Clémençon |
| Spiritstone Gardens | Zen Garden | Jean-Manuel Clémençon; QwertyChouskie and other file-level contributors |
| Tombworld Wake-up Call | Shifting Sands / sandtrack | ctdabomb; KartOym, Benau and other file-level contributors |
| Warpforge Wrong Turn | Fort Magma | Jean-Manuel Clémençon and listed asset contributors |
| Greater Good Spaceport | STK Enterprise | rubberduck, Jean-Manuel Clémençon and listed asset contributors |
| Last Ration Depot | Hacienda | Jean-Manuel Clémençon and listed asset contributors |
| Saint Celestine's School Run | Ravenbridge Mansion | Jean-Manuel Clémençon and listed asset contributors |

The variants retain original road geometry, driveline/checkpoint data and parts
of the scenery/library assets. Changes include procedural faction scenery,
textures, materials, props, lighting and presentation. Each variant's
`MOD-CREDITS.txt`, original `License.txt`/`licenses.txt`,
`SHARED-TEXTURES-LICENSES.txt`, `SHARED-TEXTURES-LEGACY-LICENSE.txt` where present,
and `library/*/licenses.txt` remain alongside the assets.

**These tracks have mixed per-file licences.** Original notices include CC BY-SA
3.0, CC BY-SA 4.0, CC0/public-domain and GPL exceptions. Authors and source credits
such as Burningwell, NASA and individual texture artists remain in those files.
New project contributions are offered under CC BY-SA 4.0 only to the extent the
project can grant those rights. That does not relicense unchanged source assets
or grant Games Workshop rights.

The GP win/loss scenes adapt STK camera motion and podium positions. Retained
credits identify QwertyChouskie and Jean-Manuel Clémençon for `gpwin`, and mmg
for `gplose`. Their original license files are preserved in
`data/warhammer/cinematics/`. Newly authored stages, trophies and the servo-skull
marshal are documented in their `MOD-CREDITS.txt` / `CEREMONY-CREDITS.txt`.

## Racers, interface and fonts

The eight project racers, rigs, vehicles, vector portraits and new arsenal art
were procedurally authored for 40-K(art), with editable `.blend`/SVG sources and
generators in `mods/source/` and `tools/mod/`. Project contribution notices are
CC BY-SA 4.0, qualified by [IP_NOTICE.md](IP_NOTICE.md). These are not claims to
own Games Workshop's character designs, symbols or setting.

The Command Deck skin adapts STK Classic by **Dakal and Marianne Gagnon**
(CC BY-SA 3.0 or later as recorded in the preserved notice). HUD silhouettes
adapt existing STK GUI art: `data/gui/icons/licenses.txt` identifies the
individual artists/licenses. Original STK GUI and common-skin notices remain in
`data/skins/` and `data/gui/`; modified icons are not attributed solely to this project.

**Liberation Sans**: digitized data © 2010 Google Corporation; © 2012 Red Hat,
Inc.; SIL Open Font License 1.1, with the recorded reserved names. Its actual
notice is `data/skins/40kart/data/ttf/LICENSE`. Other STK fonts keep
`data/ttf/LICENSE` and `data/ttf/SIL Open Font License.txt`, including the listed
Noto, Cantarell, SigmarOne and WenQuanYi authors, OFL terms, Apache-2.0 terms and
GPL font-embedding exception where specified. Font licences are not replaced by
the art or code licence.

## Music, instrument samples and procedural audio

Project MIDI scores, arrangements, rendered original scores, finish cues and
procedural engine/skid sounds: **sthuizen / 40-K(art), CC BY 4.0** for the
project's own contributions. See `data/warhammer/music/MUSIC-CREDITS.txt`,
`mods/source/race-audio/CREDITS.txt`, MIDI/event sources and the score manifests.
Commercial soundtrack titles in `mods/source/music/references.json` are listening
references; no permission to copy those compositions or recordings is claimed.

- **GeneralUser GS 2.0.3**, by **S. Christian Collins**: instrument samples used
  for rendering. The author's custom GeneralUser GS License v2.0 is retained in
  `mods/source/music/GeneralUser-GS-LICENSE.txt`; it allows music production and
  includes the author's own sample-provenance qualification. It is not silently
  relabelled as GPL or Creative Commons. [Author's site](https://www.schristiancollins.com/generaluser.php).
- **TinySoundFont / TinyMidiLoader**, by **Bernhard Schelling**, based on
  **Steve Folta's SFZero**: MIT licence; the full retained notice is
  `mods/source/music/TinySoundFont-LICENSE.txt`.
- Stock STK music/sounds that remain in the base assets retain their own credits
  and licences, even where normal gameplay selects the project's replacements.

## Dawn of War recordings: permission unresolved

The faction voices are commercial **Warhammer 40,000: Dawn of War** game
recordings, developed by **Relic Entertainment**, obtained from the
[RTS Museum](https://www.rtsmuseum.com/) unit-response catalog. Games Workshop
Limited owns the underlying Warhammer IP; recordings/performances may involve
other rights holders. No actor names or current recording-ownership transfers
are inferred where the source record does not establish them.

| Kart | Catalog unit |
| --- | --- |
| Ultramarine Trike | Space Marine Sergeant |
| Ork Scrapbuggy | Ork Warboss |
| Eldar Gravbike | Eldar Farseer |
| Necron Skimmer | Necron Lord, non-verbal mechanical responses |
| Chaos Minidozer | Chaos Lord |
| Tau Monowheel | Tau Commander |
| Guard Scoutwalker | Imperial Guard Commissar |
| Sisters Sidecar | Sisters of Battle Canoness |

Every recording's catalog page, direct source URL, original download SHA-256,
processing and event-bank mapping are in `data/karts/*/voice-sources.json`.
Processing includes silence trimming, mono 44.1 kHz Vorbis conversion and level
normalisation; these are recordings, not voice clones. The consolidated inventory
also hashes the distributed Ogg files.

**No redistribution licence or permission is documented for these recordings.**
They are excluded from all GPL/CC grants in this repository. Museum/wiki hosting,
credit, personal use or free distribution does not establish permission. Obtain
applicable permission or remove/replace them before a distribution that depends
on such permission. No fair-use/fair-dealing conclusion is made by this audit.
The same unresolved underlying Warhammer-IP permission is described in
[IP_NOTICE.md](IP_NOTICE.md).

## Libraries included in the source tree

| Component / authors | Retained licence evidence |
| --- | --- |
| AngelScript — Andreas Jonsson | zlib-style notice in `lib/angelscript/include/angelscript.h` |
| Bullet — Erwin Coumans and contributors | zlib-style `lib/bullet/LICENSE`, `BulletLicense.txt`; individual exceptions retained |
| DNS resolver — William Ahern | MIT, `lib/dnsc/LICENSE` |
| ENet — Lee Salzman and contributors | MIT, `lib/enet/LICENSE` |
| Irrlicht — Nikolaus Gebhardt and contributors | zlib-style notice and embedded library notices in `lib/irrlicht/doc/`; includes acknowledgment of the Independent JPEG Group |
| libsquish — Simon Brown and contributors | MIT-style `lib/libsquish/LICENSE.txt` |
| mcpp — Kiyoshi Matsui, with Martin Minow/DECUS origins | BSD-style notices in `lib/mcpp/system.H` and the other source headers |
| MojoAL — Ryan C. Gordon | zlib-style `lib/mojoal/LICENSE.txt` |
| SheenBidi — Tehreer / project contributors | Apache-2.0, `lib/sheenbidi/LICENSE`, source notices |
| SIMDe — Evan Nemerson and contributors | MIT, `lib/simd_wrapper/simde/COPYING`; source exceptions retained |
| tinygettext — listed authors | zlib-style `lib/tinygettext/LICENSE.md` |
| WiiUse — Michael Laforest and contributors | GPL-3.0-or-later, `lib/wiiuse/LICENSE`, `README.mkd` and source notices |
| Graphics image resizing — Alexis Naveros / SURVICE | zlib-style source notice in `lib/graphics_utils/mipmap/imgresize.c` |

Embedded utilities and third-party portions retain their file-header notices,
including bundled image/compression code. The list is an index, not a replacement
for individual files' terms. Headers used as notices are copied into the
supplemental notices bundle along with the original named licence files.

## Windows DLLs and toolchain runtime

The installer uses the STK dependencies Windows x64 archive pinned by SHA-256
`f7edd77761130019d113c829492af23a63140d71f9944a7758f8515a4ca05b2b`.
The audit matched its release upload to the successful
[upstream Windows build](https://github.com/supertuxkart/dependencies/actions/runs/33663111596)
at dependencies commit `bce4986ff1280bbef142bd8d73cf125a7b7e4ef1`.
Do not use the old `preview` **Git tag** as the corresponding source: that tag
points to an older commit even though the release assets have been updated.

[Runtime source records](licenses/runtime-sources.json) identify the component
commits, upstream source URLs and copied licence texts under `licenses/runtime/`.

| Library family | Licence / attribution summary |
| --- | --- |
| SDL2 | zlib; Sam Lantinga and contributors |
| OpenAL Soft | LGPL-2.0-or-later, per retained COPYING/source; OpenAL Soft contributors |
| curl | curl licence; Daniel Stenberg and contributors |
| Mbed TLS | Apache-2.0 OR GPL-2.0-or-later, per retained dual notice |
| FreeType | FreeType Project License (FTL option); David Turner, Robert Wilhelm, Werner Lemberg and contributors |
| HarfBuzz | MIT-style notices for its listed contributors |
| libogg / libvorbis | BSD-style notices, Xiph.Org Foundation and contributors |
| libjpeg-turbo / IJG | IJG, modified BSD and zlib terms by file; **this software is based in part on the work of the Independent JPEG Group** |
| libpng / zlib | libpng and zlib licence notices and their listed contributors |
| SQLite | Public-domain dedication in the source header; wrapper/build files can have their own terms |
| libvpx | BSD-style licence plus PATENTS grant; WebM project and contributors |
| libsamplerate | BSD-style licence; Erik de Castro Lopo and contributors |
| libopenglrecorder | BSD-3-Clause; its contributors |
| astc-encoder | Apache-2.0; Arm and contributors |
| shaderc and nested glslang, SPIRV-Tools, SPIRV-Headers, Abseil, effcee, RE2 | Their retained Apache/BSD/MIT notices and exceptions; the pinned shaderc DEPS records component revisions |
| LLVM libc++ / libunwind | LLVM licence, Apache-2.0 with LLVM exceptions and retained legacy notices; LLVM contributors |
| MinGW-w64 runtime/headers | ZPL-2.1 and marked exceptions; see retained COPYING and source notices |

LLVM/MinGW release `20260616` is pinned by archive digest; its build scripts
identify LLVM `llvmorg-22.1.8` and MinGW-w64 commit
`c28e9555bb8800c53449f42a465ad9a5676fce88`. Build tooling such as NSIS has its own
licence and is not relabelled as project code. Installer scripts are in
`tools/mod/windows/`.

**Redistribution obligations remain separate from this inventory.** Retain the
full notices, provide corresponding source/build information as the applicable
licences require, and preserve the ability to replace LGPL shared libraries.
The project does not claim that a homepage URL alone supplies every required
source/object or relinking material. Check the exact binary/source relationship
and the applicable licence before another distribution. OS-supplied Windows
system libraries are distinct from third-party DLLs distributed with the game.

## Inventory, existing release and corrections

`licenses/provenance.json` lists preserved notices and individual voice-file
sources/hashes. It is generated by `python tools/mod/update_attributions.py`.
It records provenance and unresolved permissions; presence in it is not a
licence grant. Full CC BY/CC BY-SA licence texts are retained in `licenses/`.

The Windows network-test v0.1.0 installer was built before this consolidated
notice audit. Its bytes and source tag are preserved; supplemental notices can
be distributed alongside it and its release notes point to this audit. The
supplement does not change the binary or retroactively authorise recordings or
Warhammer IP. Future packaging copies these notices and the applicable licence
texts into the installed game's `source-and-licenses/` directory.

For corrections or rights concerns, use the
[project issue tracker](https://github.com/sthuizen/40kart/issues). Preserve
upstream attribution rather than replacing it with only this project's name.
