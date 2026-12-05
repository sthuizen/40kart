# Ultramarine combat trike

A very serious, full-sized Space Marine on an absurdly undersized three-wheeler.
This is the first playable character for the light-hearted Warhammer kart mod.

![Ultramarine on his tiny combat trike](previews/ultramarine-trike.png)

## Play

From the repository root:

```bash
./tools/mod/play.sh --kart=ultramarine_trike --track=lighthouse --race-now
```

Alternatively, start `play.sh` normally and select **Ultramarine** from the
standard or **warhammer** kart group. The kart uses the existing heavy class,
with a small engine sound. The standard weapons and tracks still apply.

The design includes blue power armour, gold shoulder trim, raised chapter and
tactical markings, a backpack, red eye slits, chunky boots, a little saddle,
bicycle bell, three independently rotating wheels, and soft exhaust puffs.
Steering leans, a victory arm raise, a disappointed nod and a jump pose are rigged.
The trike uses the game's existing four-contact physics with three visible wheels.

## Edit or regenerate

The editable, packed Blender source is
[`source/ultramarine_trike.blend`](source/ultramarine_trike.blend).
Open it with the project launcher to enable the STK export tools:

```bash
./tools/mod/blender.sh mods/source/ultramarine_trike.blend
```

The source scene includes the labelled armour pieces, a seven-bone rig,
animation markers, palette materials and a studio lighting setup. The floor,
camera and lights are presentation objects and should not be exported as kart parts.

The generator is also versioned, so the whole asset can be recreated:

```bash
./tools/mod/blender.sh --background --factory-startup --python-exit-code 1 \
  --python tools/mod/create_ultramarine.py
```

This overwrites the generated runtime files, source .blend and previews. Save
manual Blender edits separately before regenerating. Meshes, texture pixels,
icons and shadows are built from scratch by the generator; no downloaded models
or third-party texture packs are used. Warhammer and Ultramarines are Games
Workshop properties; this is an unofficial fan-made character.

The runtime asset lives in `data/karts/ultramarine_trike/`, where the game's normal
kart and themed-icon lookup can find it. Its exhaust definition lives in
`data/gfx/ultramarine_trike_exhaust.xml`. Only this mod's kart is exempted from
the upstream ignore rule for downloaded kart assets.

## Verification

Verified on 5 December 2026 using Blender 5.3.0 and the native game build:

- Source generator and official SPM exporter completed successfully.
- Front and rear renders inspected for silhouette, materials and proportions.
- Kart selected by ID in a graphical four-kart Lighthouse race; it appeared in
  the profiling results and the run exited successfully.
- No custom-kart mesh, material, icon or exhaust loading errors in the final run.
- Shell syntax, Python compilation and Git whitespace checks passed.

The race check uses `STK_CONFIG_HOME` to keep test preferences separate from the
normal project player profile. Logs are local in `../logs/ultramarine-*.log`.
