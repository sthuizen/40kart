"""Build, rig, export and photograph the original Ultramarine combat trike.

Run through Blender, not system Python. All meshes and texture pixels are
constructed here; the .blend is also saved for direct editing by an artist.
Blender coordinates: +Y forwards, +Z up. STK export maps those to +Z and +Y.
"""
from pathlib import Path
import math
import runpy
import subprocess
import xml.etree.ElementTree as ET

import bpy
from mathutils import Vector

CODE = Path(__file__).resolve().parents[2]
OUT = CODE / "data/karts/ultramarine_trike"
PREVIEW = CODE / "mods/previews"
SOURCE = CODE / "mods/source/ultramarine_trike.blend"
ASSET_SCALE = 0.45  # Helmet top 0.93, comparable to the existing driver roster.
for directory in (OUT, PREVIEW, SOURCE.parent):
    directory.mkdir(parents=True, exist_ok=True)
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, 240
scene.render.fps = 25

# One tiny palette texture means one texture bind for the whole kart in-game.
SWATCHES = {
    "blue": (0.035, 0.19, 0.60), "blue_light": (0.075, 0.32, 0.84),
    "blue_dark": (0.018, 0.055, 0.17), "gold": (0.88, 0.57, 0.16),
    "gold_light": (1.0, 0.77, 0.33), "white": (0.91, 0.94, 0.96),
    "rubber": (0.025, 0.032, 0.045), "tread": (0.075, 0.09, 0.12),
    "steel": (0.31, 0.39, 0.48), "dark_steel": (0.11, 0.15, 0.20),
    "red": (0.72, 0.035, 0.035), "eye": (1.0, 0.12, 0.055),
    "leather": (0.20, 0.07, 0.035), "parchment": (0.87, 0.73, 0.46),
    "lamp": (1.0, 0.89, 0.57), "black": (0.008, 0.012, 0.022),
}
palette = bpy.data.images.new("trike_palette.png", width=128, height=128)
pixels = []
colors = list(SWATCHES.values())
for y in range(128):
    for x in range(128):
        rgb = colors[(y // 32) * 4 + x // 32]
        pixels.extend((*rgb, 1.0))
palette.pixels.foreach_set(pixels)
palette.filepath_raw = str(OUT / "trike_palette.png")
palette.file_format = "PNG"
palette.save()
materials = {}
for index, (name, color) in enumerate(SWATCHES.items()):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    texture = mat.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = palette
    texture.interpolation = "Closest"
    mat.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = 0.34 if "gold" in name else 0.48
    shader.inputs["Metallic"].default_value = 0.65 if name in ("gold", "gold_light", "steel", "dark_steel") else 0.12
    if name in ("eye", "lamp"):
        shader.inputs["Emission Color"].default_value = (*color, 1)
        shader.inputs["Emission Strength"].default_value = 0.7
    materials[name] = (mat, index)

parts = []
wheel_parts = {name: [] for name in ("front", "rear_left", "rear_right")}
bucket = parts


def finish(obj, name, color, bone="Rider", bevel=0.0, smooth=False):
    obj.name = name
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("Soft armour edges", "BEVEL")
        mod.width, mod.segments = bevel, 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
        normal = obj.modifiers.new("Weighted highlights", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier=normal.name)
    mat, tile = materials[color]
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    uv = obj.data.uv_layers.active or obj.data.uv_layers.new(name="Palette")
    for loop in uv.data:
        loop.uv = ((tile % 4 + 0.5) / 4, (tile // 4 + 0.5) / 4)
    if smooth:
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
    if bone:
        group = obj.vertex_groups.new(name=bone)
        group.add(list(range(len(obj.data.vertices))), 1, "REPLACE")
    bucket.append(obj)
    return obj


def box(name, location, size, color, bone="Rider", bevel=0.025, rotation=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.scale = size
    if rotation:
        obj.rotation_euler = rotation
    return finish(obj, name, color, bone, min(bevel, min(size) * 0.4))


def ellipsoid(name, location, size, color, bone="Rider"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=location)
    obj = bpy.context.object
    obj.scale = size
    return finish(obj, name, color, bone, smooth=True)


def cylinder(name, location, radius, depth, color, bone="Rider", axis=(0, 0, 1), vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
    return finish(obj, name, color, bone, bevel=min(0.012, depth * 0.18), smooth=True)


def rod(name, a, b, radius, color, bone="Rider"):
    delta = Vector(b) - Vector(a)
    return cylinder(name, (Vector(a) + Vector(b)) / 2, radius, delta.length, color, bone, delta)


def plate(name, points, color, bone="Rider", thickness=0.008):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [list(range(len(points)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    solid = obj.modifiers.new("Raised insignia", "SOLIDIFY")
    solid.thickness = thickness
    bpy.ops.object.modifier_apply(modifier=solid.name)
    return finish(obj, name, color, bone)


def line(name, points, width, color, bone="Rider"):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth, curve.bevel_resolution = width, 1
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for p, co in zip(spline.points, points):
        p.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    return finish(bpy.context.object, name, color, bone)


# Tiny trike: a saddle, little armoured bonnet, very small wheels and a bell.
box("Toy-sized chassis", (0, -0.03, 0.34), (0.43, 0.87, 0.16), "blue", "Chassis", 0.06)
box("Gold chassis seam", (0, 0.02, 0.43), (0.40, 0.76, 0.025), "gold", "Chassis", 0.01)
box("Rounded front bonnet", (0, 0.33, 0.49), (0.31, 0.37, 0.20), "blue_light", "Chassis", 0.055)
box("Bonnet white racing stripe", (0, 0.34, 0.596), (0.055, 0.30, 0.007), "white", "Chassis", 0.002)
box("Front gold bumper", (0, 0.55, 0.39), (0.39, 0.065, 0.065), "gold", "Chassis")
box("Rear engine casing", (0, -0.41, 0.43), (0.37, 0.26, 0.24), "blue", "Chassis", 0.04)
for side in (-1, 1):
    for n in range(3):
        box("Engine cooling slot", (side * 0.19, -0.48 + n * 0.065, 0.46), (0.012, 0.035, 0.10), "blue_dark", "Chassis", 0.003)
rod("Rear axle", (-0.42, -0.37, 0.205), (0.42, -0.37, 0.205), 0.045, "steel", "Chassis")
box("Absurdly small saddle", (0, -0.19, 0.65), (0.31, 0.33, 0.09), "leather", "Chassis", 0.035)
rod("Saddle post", (0, -0.19, 0.42), (0, -0.19, 0.64), 0.037, "steel", "Chassis")
rod("Steering stem", (0, 0.44, 0.43), (0, 0.27, 0.87), 0.035, "steel", "Chassis")
rod("Handlebars", (-0.28, 0.30, 0.87), (0.28, 0.30, 0.87), 0.027, "steel", "Chassis")
for side in (-1, 1):
    rod("Handle grip", (side * 0.21, 0.30, 0.87), (side * 0.30, 0.30, 0.87), 0.037, "rubber", "Chassis")
    box("Tiny footboard", (side * 0.43, 0.28, 0.20), (0.19, 0.28, 0.04), "gold", "Chassis", 0.012)
    rod("Footboard strut", (side * 0.15, 0.18, 0.31), (side * 0.43, 0.25, 0.20), 0.023, "dark_steel", "Chassis")
    rod("Front fork", (side * 0.115, 0.48, 0.24), (side * 0.115, 0.38, 0.52), 0.021, "gold", "Chassis")
cylinder("Bicycle bell", (-0.12, 0.30, 0.91), 0.042, 0.026, "gold_light", "Chassis")
rod("Bell striker", (-0.15, 0.29, 0.92), (-0.18, 0.28, 0.94), 0.009, "steel", "Chassis")
cylinder("Headlamp gold rim", (0, 0.54, 0.51), 0.071, 0.04, "gold", "Chassis", (0, 1, 0))
cylinder("Warm little headlamp", (0, 0.565, 0.51), 0.055, 0.012, "lamp", "Chassis", (0, 1, 0))
# Oversized exhaust with a dark hollow opening, behind the left rear wheel.
rod("Exhaust riser", (-0.25, -0.38, 0.38), (-0.27, -0.57, 0.62), 0.067, "steel", "Chassis")
cylinder("Exhaust collar", (-0.27, -0.60, 0.64), 0.088, 0.15, "gold", "Chassis", (0, -1, 0.1))
cylinder("Exhaust opening", (-0.27, -0.681, 0.648), 0.063, 0.008, "black", "Chassis", (0, -1, 0.1))
box("Tiny number plate", (0.14, -0.558, 0.45), (0.15, 0.015, 0.10), "white", "Chassis", 0.008)
for x in (0.115, 0.14, 0.165):
    box("Number XIII", (x, -0.57, 0.45), (0.01, 0.008, 0.06), "blue_dark", "Chassis", 0.002)

# Seated adult proportions, thick boots outside a vehicle narrower than his hips.
box("Armoured pelvis", (0, -0.16, 0.83), (0.48, 0.36, 0.23), "blue_dark", bevel=0.055)
box("Belt", (0, -0.13, 0.96), (0.48, 0.37, 0.09), "gold", bevel=0.025)
box("Belt buckle", (0, 0.075, 0.96), (0.12, 0.045, 0.10), "gold_light", bevel=0.02)
for side, label in ((-1, "Left"), (1, "Right")):
    hip = (side * 0.21, -0.15, 0.84)
    knee = (side * 0.48, 0.30, 0.67)
    ankle = (side * 0.48, 0.22, 0.36)
    rod(label + " thigh armour", hip, knee, 0.15, "blue")
    ellipsoid(label + " black knee joint", knee, (0.115, 0.12, 0.12), "rubber")
    box(label + " proud kneecap", (side * 0.48, 0.40, 0.66), (0.245, 0.14, 0.23), "blue_light", bevel=0.055)
    rod(label + " shin armour", knee, ankle, 0.13, "blue")
    box(label + " enormous boot", (side * 0.48, 0.32, 0.31), (0.28, 0.43, 0.24), "blue", bevel=0.055)
    box(label + " boot sole", (side * 0.48, 0.32, 0.205), (0.29, 0.44, 0.055), "dark_steel", bevel=0.014)
    for n in range(3):
        box(label + " boot tread", (side * 0.48, 0.19 + n * 0.115, 0.18), (0.26, 0.035, 0.015), "rubber", bevel=0.003)
    box(label + " gold ankle trim", (side * 0.48, 0.50, 0.38), (0.23, 0.018, 0.035), "gold", bevel=0.006)

# Tapered, layered torso and a cheerful, very solemn chest eagle.
ellipsoid("Undersuit torso", (0, -0.13, 1.20), (0.31, 0.22, 0.34), "rubber")
box("Broad breastplate", (0, -0.07, 1.34), (0.66, 0.40, 0.40), "blue", bevel=0.095)
box("Lower chest plate", (0, 0.03, 1.12), (0.45, 0.26, 0.16), "blue_light", bevel=0.045)
for z in (1.04, 1.105, 1.17):
    box("Abdominal armour rib", (0, 0.172, z), (0.29, 0.025, 0.035), "blue_dark", bevel=0.008)
for side in (-1, 1):
    for n in range(4):
        x = side * (0.075 + 0.044 * n)
        feather = box("Gold chest eagle feather", (x, 0.148, 1.37 - n * 0.019), (0.075, 0.025, 0.045 + n * 0.012), "gold_light", bevel=0.009)
        feather.rotation_euler.y = side * -0.25
ellipsoid("Chest eagle skull", (0, 0.172, 1.36), (0.046, 0.027, 0.052), "gold_light")
for side in (-1, 1):
    ellipsoid("Skull eye", (side * 0.019, 0.197, 1.37), (0.01, 0.005, 0.008), "blue_dark")

# Massive gold-edged pauldrons. The chapter U is real raised geometry.
for side in (-1, 1):
    box("Gold pauldron rim", (side * 0.46, -0.10, 1.48), (0.47, 0.51, 0.42), "gold", bevel=0.13)
    box("Blue pauldron shell", (side * 0.48, -0.10, 1.48), (0.45, 0.58, 0.34), "blue", bevel=0.10)
    # Shoulder studs catch light without adding noisy texture detail.
    for y in (-0.22, -0.10, 0.02):
        ellipsoid("Pauldron gold stud", (side * 0.703, y, 1.42), (0.018, 0.018, 0.018), "gold_light")
    if side == -1:
        points = [(side * 0.714, 0.005, 1.61), (side * 0.714, 0.005, 1.50)]
        points += [(side * 0.714, -0.095 + 0.10 * math.cos(t), 1.50 - 0.10 * math.sin(t)) for t in [i * math.pi / 12 for i in range(13)]]
        points += [(side * 0.714, -0.195, 1.61)]
        line("White Ultramarines chapter U", points, 0.022, "white")
        for y in (-0.195, 0.005):
            box("Chapter U upper serif", (side * 0.714, y, 1.61), (0.018, 0.07, 0.037), "white", bevel=0.006)
    else:
        x = side * 0.714
        plate("White tactical arrow", [(x, -0.17, 1.44), (x, -0.17, 1.55), (x, -0.23, 1.55), (x, -0.10, 1.66), (x, 0.03, 1.55), (x, -0.03, 1.55), (x, -0.03, 1.44)], "white")

# Arms reach down to the comically low handlebars.
for side, label in ((-1, "Left"), (1, "Right")):
    upper_bone, lower_bone = label + "Arm", label + "Forearm"
    shoulder, elbow, hand = (side * 0.43, -0.06, 1.40), (side * 0.58, 0.12, 1.10), (side * 0.25, 0.30, 0.89)
    rod(label + " upper arm", shoulder, elbow, 0.115, "blue", upper_bone)
    ellipsoid(label + " elbow seal", elbow, (0.12, 0.11, 0.11), "rubber", lower_bone)
    rod(label + " gauntlet", elbow, hand, 0.125, "blue_light", lower_bone)
    ellipsoid(label + " fist", hand, (0.095, 0.105, 0.10), "blue", lower_bone)
    for n in range(3):
        box(label + " knuckle", (side * 0.25 + (n - 1) * 0.045, 0.385, 0.90), (0.035, 0.025, 0.045), "gold", lower_bone, 0.007)
    rod(label + " wrist cuff", Vector(hand) + Vector((0, -0.015, 0.05)), Vector(hand) + Vector((0, 0.015, 0.025)), 0.13, "blue_dark", lower_bone)

# Backpack with twin vents, which remains readable from the racing camera.
box("Power backpack", (0, -0.44, 1.34), (0.46, 0.28, 0.43), "blue", bevel=0.055)
box("Backpack upper plate", (0, -0.48, 1.58), (0.31, 0.22, 0.11), "blue_light", bevel=0.035)
for side in (-1, 1):
    ellipsoid("Backpack vent housing", (side * 0.30, -0.42, 1.48), (0.14, 0.15, 0.14), "blue_light")
    cylinder("Backpack vent rim", (side * 0.30, -0.56, 1.48), 0.105, 0.055, "steel", axis=(0, -1, 0))
    cylinder("Backpack vent darkness", (side * 0.30, -0.593, 1.48), 0.08, 0.014, "black", axis=(0, -1, 0))
    for n in range(3):
        box("Backpack vent grille", (side * 0.30, -0.605, 1.43 + n * 0.05), (0.13, 0.012, 0.015), "steel", bevel=0.003)
box("Backpack chapter stripe", (0, -0.59, 1.33), (0.06, 0.015, 0.28), "white", bevel=0.005)

# Helmet: dome, fierce brow, red eye slits and a compact respirator grille.
cylinder("Neck seal", (0, -0.10, 1.59), 0.14, 0.12, "rubber", "Head")
ellipsoid("Helmet dome", (0, -0.09, 1.79), (0.215, 0.225, 0.245), "blue", "Head")
box("Helmet jaw", (0, 0.035, 1.70), (0.33, 0.24, 0.19), "blue", "Head", 0.055)
box("Black recessed visor", (0, 0.114, 1.81), (0.34, 0.075, 0.080), "blue_dark", "Head", 0.022)
for side in (-1, 1):
    plate("Angular red eye", [(side * 0.025, 0.159, 1.817), (side * 0.155, 0.145, 1.835), (side * 0.145, 0.158, 1.803), (side * 0.045, 0.17, 1.792)], "eye", "Head")
    box("Heavy helmet brow", (side * 0.099, 0.137, 1.862), (0.18, 0.068, 0.037), "blue_light", "Head", 0.011, (0, side * 0.10, 0))
    box("Cheek guard", (side * 0.153, 0.119, 1.71), (0.084, 0.125, 0.13), "blue_light", "Head", 0.025)
    cylinder("Helmet ear disc", (side * 0.208, -0.055, 1.76), 0.071, 0.04, "blue_dark", "Head", (1, 0, 0))
    cylinder("Helmet ear cap", (side * 0.23, -0.055, 1.76), 0.042, 0.01, "steel", "Head", (1, 0, 0))
box("Respirator housing", (0, 0.19, 1.705), (0.18, 0.12, 0.13), "dark_steel", "Head", 0.025)
for n in range(3):
    box("Respirator silver grille", (0, 0.257, 1.67 + n * 0.036), (0.13, 0.012, 0.012), "steel", "Head", 0.003)
line("White helmet crest", [(0, 0.05, 2.004), (0, -0.08, 2.035), (0, -0.20, 2.005), (0, -0.29, 1.94)], 0.026, "white", "Head")
ellipsoid("Helmet forehead stud", (0, 0.108, 1.94), (0.028, 0.012, 0.031), "gold_light", "Head")

# A wax purity seal with tiny illegible lines, on the right breastplate.
box("Purity parchment", (0.23, 0.155, 1.24), (0.075, 0.014, 0.15), "parchment", bevel=0.004, rotation=(0, 0.12, -0.10))
cylinder("Red wax seal", (0.23, 0.173, 1.33), 0.042, 0.018, "red", axis=(0, 1, 0))
for n in range(4):
    box("Parchment tiny writing", (0.23, 0.169, 1.20 + n * 0.025), (0.045, 0.004, 0.005), "leather", bevel=0.001)


def make_wheel(name, center, radius, width):
    global bucket
    bucket = wheel_parts[name]
    cylinder(name + " fat tyre", center, radius, width, "rubber", None, (1, 0, 0), 24)
    for side in (-1, 1):
        x = center[0] + side * (width / 2 + 0.006)
        cylinder(name + " sidewall", (x, center[1], center[2]), radius * 0.79, 0.014, "tread", None, (1, 0, 0), 24)
        cylinder(name + " gold hub rim", (x + side * 0.01, center[1], center[2]), radius * 0.53, 0.019, "gold", None, (1, 0, 0))
        cylinder(name + " blue hub", (x + side * 0.022, center[1], center[2]), radius * 0.36, 0.02, "blue_light", None, (1, 0, 0))
        cylinder(name + " axle bolt", (x + side * 0.038, center[1], center[2]), radius * 0.12, 0.018, "steel", None, (1, 0, 0), 6)
        for angle in [i * math.tau / 5 for i in range(5)]:
            ellipsoid(name + " hub rivet", (x + side * 0.035, center[1] + radius * 0.42 * math.cos(angle), center[2] + radius * 0.42 * math.sin(angle)), (0.008, 0.008, 0.008), "gold_light", None)
    for i in range(20):
        a = i * math.tau / 20
        obj = box(name + " tyre tread", (center[0], center[1] + radius * math.sin(a), center[2] + radius * math.cos(a)), (width * 0.88, 0.045, 0.018), "tread", None, 0.004)
        obj.rotation_euler.x = -a
    bucket = parts


centers = {"front": (0, 0.49, 0.22), "rear_left": (-0.36, -0.37, 0.205), "rear_right": (0.36, -0.37, 0.205)}
for name, center in centers.items():
    make_wheel(name, center, 0.22 if name == "front" else 0.205, 0.16 if name == "front" else 0.15)

# Rigid armour pieces are skinned to a small, editable skeleton.
arm_data = bpy.data.armatures.new("Combat trike skeleton")
rig = bpy.data.objects.new("Combat trike rig", arm_data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = {
    "Chassis": ((0, 0, 0.25), (0, 0, 0.65), None),
    "Rider": ((0, -0.15, 0.80), (0, -0.15, 1.55), "Chassis"),
    "Head": ((0, -0.10, 1.56), (0, -0.10, 1.98), "Rider"),
}
for side, label in ((-1, "Left"), (1, "Right")):
    bones[label + "Arm"] = ((side * 0.43, -0.06, 1.40), (side * 0.58, 0.12, 1.10), "Rider")
    bones[label + "Forearm"] = ((side * 0.58, 0.12, 1.10), (side * 0.25, 0.30, 0.89), label + "Arm")
for name, (head, tail, parent) in bones.items():
    bone = arm_data.edit_bones.new(name)
    bone.head, bone.tail = head, tail
    if parent:
        bone.parent = arm_data.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
for obj in parts:
    mod = obj.modifiers.new("Armour rig", "ARMATURE")
    mod.object = rig
    obj.parent = rig


def pose(frame, lean=0, bounce=0, nod=0, salute=0, wheelie=0):
    scene.frame_set(frame)
    for bone in rig.pose.bones:
        bone.rotation_mode = "XYZ"
        bone.rotation_euler = (0, 0, 0)
        bone.location = (0, 0, 0)
    rig.pose.bones["Rider"].rotation_euler.z = lean
    # Bone local Y follows the spine, so this creates a small vertical bounce.
    rig.pose.bones["Rider"].location.y = bounce
    rig.pose.bones["Head"].rotation_euler.x = nod
    rig.pose.bones["RightArm"].rotation_euler.x = salute
    rig.pose.bones["RightForearm"].rotation_euler.z = salute * 0.48
    rig.pose.bones["Chassis"].rotation_euler.x = wheelie
    for bone in rig.pose.bones:
        bone.keyframe_insert(data_path="rotation_euler", frame=frame)
        bone.keyframe_insert(data_path="location", frame=frame)


for args in ((1, -0.10), (21, 0), (41, 0.10),
             (61, 0, 0, 0, 0), (76, -0.03, 0.025, -0.08, 1.6),
             (91, 0, 0.0, 0.04, 1.5), (106, -0.03, 0.025, -0.08, 1.6),
             (121, 0, 0, 0, 0), (141, 0), (156, 0, -0.03, 0.25),
             (171, 0, -0.01, 0.15), (181, 0, -0.03, 0.25),
             (201, 0, 0, -0.05, 0, 0.14), (216, 0, 0.04, -0.08, 0, 0.12),
             (231, 0), (240, 0)):
    pose(*args)
for name, frame in {"left": 1, "straight": 21, "right": 41, "start-winning": 61,
                    "start-winning-loop": 76, "end-winning": 106,
                    "end-winning-straight": 121, "start-losing": 141,
                    "start-losing-loop": 156, "end-losing": 181,
                    "start-jump": 201, "start-jump-loop": 216, "end-jump": 231}.items():
    scene.timeline_markers.new(name, frame=frame)
scene.frame_set(21)

# Keep the driver-to-trike joke, but fit the complete asset to the race roster.
rig.scale = (ASSET_SCALE,) * 3
for objects in wheel_parts.values():
    for obj in objects:
        obj.location *= ASSET_SCALE
        obj.scale *= ASSET_SCALE
centers = {name: tuple(v * ASSET_SCALE for v in center) for name, center in centers.items()}
bpy.context.view_layer.update()


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


select(parts)
bpy.ops.screen.spm_export(filepath=str(OUT / "ultramarine_trike.spm"), selection_type="selected", applymodifiers=False, export_tangent=False, static_mesh_frame=21)
for name, objects in wheel_parts.items():
    # Export wheels around their axle origins. Restore their display positions.
    for obj in objects:
        obj.location -= Vector(centers[name])
    select(objects)
    bpy.ops.screen.spm_export(filepath=str(OUT / ("wheel_" + name + ".spm")), selection_type="selected", export_tangent=False)
    for obj in objects:
        obj.location += Vector(centers[name])

OUT.joinpath("kart.xml").write_text('''<?xml version="1.0"?>
<kart name="Ultramarine" version="3" model-file="ultramarine_trike.spm"
      icon-file="icon.png" minimap-icon-file="minimap.png"
      shadow-file="shadow.png" type="heavy" groups="warhammer"
      rgb="0.08 0.25 0.80">
  <sounds engine="small"/>
  <voices file="voices.xml"/>
  <animations left="0" straight="20" right="40" speed="25"
      start-winning="60" start-winning-loop="75" end-winning="105" end-winning-straight="120"
      start-losing="140" start-losing-loop="155" end-losing="180"
      start-jump="200" start-jump-loop="215" end-jump="230"/>
  <wheels>
    <front-left position="0 0.22 0.49" model="wheel_front.spm"/>
    <front-right position="0 0.22 0.49"/>
    <rear-left position="-0.36 0.205 -0.37" model="wheel_rear_left.spm"/>
    <rear-right position="0.36 0.205 -0.37" model="wheel_rear_right.spm"/>
  </wheels>
  <nitro-emitter>
    <nitro-emitter-a position="-0.27 0.64 -0.68"/>
    <nitro-emitter-b position="0.16 0.33 -0.55"/>
  </nitro-emitter>
  <exhaust file="ultramarine_trike_exhaust.xml"/>
</kart>
''')
kart_tree = ET.parse(OUT / "kart.xml")
for node in kart_tree.iter():
    if "position" in node.attrib:
        node.set("position", " ".join(f"{float(v) * ASSET_SCALE:.6f}" for v in node.get("position").split()))
    if node.tag in ("front-left", "front-right", "rear-left", "rear-right"):
        node.set("min-suspension", f"{-0.07 * ASSET_SCALE:.6f}")
        node.set("max-suspension", f"{0.20 * ASSET_SCALE:.6f}")
kart_tree.write(OUT / "kart.xml", encoding="utf-8", xml_declaration=True)
OUT.joinpath("materials.xml").write_text('''<?xml version="1.0"?>
<materials>
  <material name="trike_palette.png" shader="solid"/>
</materials>
''')
(CODE / "data/gfx/ultramarine_trike_exhaust.xml").write_text('''<?xml version="1.0"?>
<particles emitter="box" box_x="0.025" box_y="0.025" box_z="0.04">
  <spreading angle="10"/>
  <velocity x="0" y="0.12" z="-0.18"/>
  <material file="smoke.png"/>
  <rate min="5" max="9"/>
  <lifetime min="180" max="320"/>
  <size min="0.025" max="0.045" x-increase-factor="2" y-increase-factor="2"/>
  <color min="130 145 165" max="205 215 230"/>
</particles>
''')

# Soft oval shadow, generated from an analytic falloff rather than a borrowed asset.
shadow = bpy.data.images.new("shadow.png", width=128, height=128, alpha=True)
shadow_pixels = []
for y in range(128):
    for x in range(128):
        d = ((x - 63.5) / 55) ** 2 + ((y - 63.5) / 57) ** 2
        shadow_pixels.extend((0.025, 0.035, 0.06, max(0, 1 - d) ** 2 * 0.6))
shadow.pixels.foreach_set(shadow_pixels)
shadow.filepath_raw = str(OUT / "shadow.png")
shadow.file_format = "PNG"
shadow.save()

# A studio preview is rendered from the actual game geometry.
scene.render.engine = "CYCLES"
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = "PNG"
scene.world.color = (0.22, 0.22, 0.22)
scene.view_settings.view_transform = "AgX"
scene.render.film_transparent = True
bpy.ops.object.camera_add(location=(-3.4, 5.5, 3.0))
camera = bpy.context.object
camera.name = "Portrait camera"
scene.camera = camera


def point_camera(location, target, size):
    camera.location = Vector(location) * ASSET_SCALE
    camera.rotation_euler = (Vector(target) * ASSET_SCALE - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = size * ASSET_SCALE


for name, location, energy, size, color in (
    ("Warm key", (-3, 4, 6), 550, 4, (1.0, 0.88, 0.72)),
    ("Cool fill", (4, 1, 3), 420, 3, (0.65, 0.80, 1.0)),
    ("Back rim", (1, -4, 4), 650, 3, (0.8, 0.9, 1.0)),
):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.object
    light.name = name
    light.data.energy, light.data.shape, light.data.size = energy, "DISK", size
    light.data.color = color
    light.rotation_euler = (Vector((0, 0, 1)) - light.location).to_track_quat("-Z", "Y").to_euler()
scene.render.resolution_percentage = 100
# The race HUD uses a flat illustrated head, not a full-kart studio photograph.
for filename in ("icon.png", "minimap.png"):
    subprocess.run(["inkscape", str(CODE / "mods/source/ultramarine-icon.svg"),
                    "--export-width=128", "--export-height=128",
                    "--export-filename=" + str(OUT / filename)], check=True)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.035 * ASSET_SCALE))
floor = bpy.context.object
floor.name = "Studio floor (not exported)"
floor_mat = bpy.data.materials.new("Studio warm grey")
floor_mat.diffuse_color = (0.33, 0.39, 0.47, 1)
floor.data.materials.append(floor_mat)
scene.render.film_transparent = False
scene.render.resolution_x, scene.render.resolution_y = 1440, 1280
point_camera((-3.7, 6, 3.05), (0, -0.02, 1.02), 2.65)
scene.render.filepath = str(PREVIEW / "ultramarine-trike.png")
bpy.ops.render.render(write_still=True)
# Keep a useful alternate view for reviewing the silhouette from behind.
point_camera((3.7, -6, 3.0), (0, -0.02, 1.02), 2.65)
scene.render.filepath = str(PREVIEW / "ultramarine-trike-rear.png")
bpy.ops.render.render(write_still=True)
point_camera((-3.7, 6, 3.05), (0, -0.02, 1.02), 2.65)
scene.render.filepath = str(PREVIEW / "ultramarine-trike.png")
select([rig])
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.region_3d.view_location = (0, 0, ASSET_SCALE)
            area.spaces.active.region_3d.view_distance = 4.5 * ASSET_SCALE
            area.spaces.active.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
palette.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
triangles = sum(len(obj.data.polygons) for obj in parts + sum(wheel_parts.values(), []))
print("ULTRAMARINE READY:", OUT, "source:", SOURCE, "polygons:", triangles)

(OUT / "ASSET-CREDITS.txt").write_text('Ultramarine on an undersized tricycle: procedural model, rig, texture palette and SVG portrait for sthuizen / 40-K(art).\nProject-authored visual contributions: CC BY-SA 4.0, to the extent the project holds those rights.\nUnderlying Warhammer, Space Marine and Ultramarines intellectual property belongs to Games Workshop Limited / applicable rights holders; no licence to those rights is granted here.\nThird-party Dawn of War recordings are documented separately in voice-sources.json. Redistribution permission is not documented; they are not GPL or CC audio.\nSee LICENSE.md, IP_NOTICE.md and THIRD_PARTY_NOTICES.md in the project root.\n')
