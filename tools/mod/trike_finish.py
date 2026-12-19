"""Painted metal, rubber and fabric atlases for the faction racers. Blender Python."""

import bpy
import numpy as np


def paint(out, swatches, prefix="trike", *, panels=(), lamps=(), compact=False):
    rng = np.random.default_rng(4013)
    size = 512
    y, x = np.mgrid[-1:1:512j, -1:1:512j]
    edge = np.maximum(abs(x), abs(y))

    def grain(n):
        # Interpolate random samples without requiring artist-side libraries.
        grid = rng.normal(size=(n + 1, n + 1))
        t = np.arange(size) * n / size
        i = t.astype(int)
        f = t - i
        a = grid[:, i] * (1 - f) + grid[:, i + 1] * f
        return a[i] * (1 - f[:, None]) + a[i + 1] * f[:, None]

    colour = np.ones((2048, 2048, 4), np.float32)
    normal = np.ones((1024, 1024, 4), np.float32)
    gloss = normal.copy()
    for index, (name, rgb) in enumerate(swatches.items()):
        metal = name in ("gold", "gold_light", "steel", "dark_steel")
        armour = name.startswith("blue") or name in panels
        light = name in ("lamp", "eye") or name in lamps
        coarse, fine, fleck = grain(6), grain(45), grain(190)
        noise = rng.normal(size=x.shape)
        rim = np.exp(-(((edge - 0.897) / 0.039) ** 2))
        chips = np.clip((fine + 0.65 * fleck + 2.6 * rim - 2.75) * 2, 0, 1)
        wear = chips * (0.44 if armour else 0.16 if metal else 0.025)
        # Short, tapered scuffs with a brighter lower lip.
        scratches = np.zeros_like(x)
        if armour or metal:
            for _ in range(42):
                u, v = rng.integers(0, size, 2)
                length = rng.integers(6, 45)
                a = np.arange(length)
                b = np.rint(a * rng.uniform(-1, 1)).astype(int)
                scratches[(v + b) % size, (u + a) % size] = np.sin(np.pi * a / length)
        patina = 0.96 + 0.045 * coarse + 0.026 * fine + 0.018 * noise
        if armour or metal:
            patina += 0.14 * y - 0.12 * edge**3 + 0.17 * rim
        if metal:
            patina += rng.normal(0, 0.035, size=(size, 1))
        if light:
            patina = 1.26 - 0.46 * (x * x + y * y)
        base = np.array(rgb) * patina[..., None]
        wear += scratches * 0.42
        base = base * (1 - wear[..., None]) + np.array([0.78, 0.83, 0.89]) * wear[..., None]
        row, col = divmod(index, 4)
        colour[row * 512 : row * 512 + 512, col * 512 : col * 512 + 512, :3] = base
        tile = np.s_[row * 256 : row * 256 + 256, col * 256 : col * 256 + 256, :3]
        height = 0.12 * fine + 0.055 * fleck - 0.65 * wear + 0.35 * rim
        dy, dx = np.gradient(height[::2, ::2])
        n = np.stack([-dx, -dy, np.ones_like(dx)], axis=-1)
        normal[tile] = 0.5 + 0.5 * n / np.linalg.norm(n, axis=-1, keepdims=True)
        gloss[tile] = (
            0.48 if metal else 0.37 if armour else 0.15,
            0.11 if metal else 0.025 if armour else 0,
            0.54 if light else 0,
        )
        gloss[tile][:, :, 0] -= wear[::2, ::2] * 0.3

    def save(name, data):
        is_colour = data is colour
        if compact:
            # Filter in 2x2 blocks within each tile to keep the grid memory cost down.
            half = len(data) // 2
            data = data.reshape(half, 2, half, 2, 4).mean(axis=(1, 3))
        image = bpy.data.images.new(name, width=len(data), height=len(data))
        if not is_colour:
            image.colorspace_settings.name = "Non-Color"
        image.pixels.foreach_set(np.clip(data, 0, 1).ravel())
        image.filepath_raw = str(out / name)
        image.file_format = "PNG"
        image.save()
        image.pack()
        return image

    return (
        save(prefix + "_enamel.png", colour),
        save(prefix + "_normal.png", normal),
        save(prefix + "_gloss.png", gloss),
    )


def project(mesh, tile):
    """Project rigid armour panels onto shared swatches with mip-safe borders."""
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name="Enamel")
    coords = [v.co for v in mesh.vertices]
    lo = [min(v[i] for v in coords) for i in range(3)]
    span = [max(max(v[i] for v in coords) - lo[i], 1e-6) for i in range(3)]
    for face in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][axis]
        for idx in face.loop_indices:
            co = coords[mesh.loops[idx].vertex_index]
            u, v = ((co[i] - lo[i]) / span[i] for i in (a, b))
            uv.data[idx].uv = ((tile % 4 + 0.05 + 0.9 * u) / 4, (tile // 4 + 0.05 + 0.9 * v) / 4)
