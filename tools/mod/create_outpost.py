"""Derive Macragge Motor Pool from Lighthouse; preserve the original race course.

Run with the project Blender launcher. Builds original props, SVG textures and
scene dressing; copies the licensed upstream track and retains its attribution.
"""
from pathlib import Path
import hashlib
import json
import math
import runpy
import shutil
import subprocess
import xml.etree.ElementTree as ET

import bpy
from mathutils import Vector

CODE = Path(__file__).resolve().parents[2]
BASE = CODE.parent / "stk-assets/tracks/lighthouse"
OUT = CODE / "data/tracks/macragge_outpost"
SOURCE = CODE / "mods/source/macragge-outpost"
OUT.mkdir(parents=True, exist_ok=True)
SOURCE.mkdir(parents=True, exist_ok=True)
for path in BASE.iterdir():
    if path.is_file():
        shutil.copy2(path, OUT / path.name)
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene

# SVGs are editable, original texture sources, not filters over upstream images.
def texture(name, body, size=512):
    svg = SOURCE / (name.replace(".", "_") + ".svg")
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512">{body}</svg>')
    png = OUT / name if name.endswith(".png") else SOURCE / (name + ".png")
    subprocess.run(["inkscape", str(svg), "--export-filename=" + str(png)], check=True)
    if not name.endswith(".png"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(png), "-q:v", "2", str(OUT / name)], check=True)
        png.unlink()


steel = '<rect width="512" height="512" fill="#4c5d6e"/>'
for y in (0, 128, 256, 384):
    steel += f'<rect x="4" y="{y+3}" width="504" height="122" rx="9" fill="#607384" stroke="#273646" stroke-width="5"/>'
    for x in (17, 495):
        for offset in (15, 110):
            steel += f'<circle cx="{x}" cy="{y+offset}" r="4" fill="#b4bfbd"/>'
    for x in range(40, 480, 40):
        steel += f'<path d="m{x} {y+44} 14 14m-14 10 14 14" stroke="#7c8d99" stroke-width="4"/>'
for name in ("trail_diff.png", "roadRoundBrick.jpg", "metaldirt_diff.png"):
    texture(name, steel)
armour = '<rect width="512" height="512" fill="#1f4b97"/><path d="M0 128h512M0 384h512M128 0v512M384 0v512" stroke="#10274f" stroke-width="9"/><path d="M0 143h512M0 399h512" stroke="#4f7ac3" stroke-width="5"/>'
armour += '<path d="M0 20h512M0 492h512" stroke="#d5ab49" stroke-width="18"/>'
armour += '<path d="M199 196v73q0 76 57 76t57-76v-73" fill="none" stroke="#edf2ec" stroke-width="25"/><path d="M180 198h38m76 0h38" stroke="#edf2ec" stroke-width="23"/>'
texture("lighthouseWall_diff.png", armour)
roof = '<rect width="512" height="512" fill="#183361"/>'
for y in range(0, 512, 64):
    roof += f'<path d="M0 {y}h512" stroke="#ca9b3d" stroke-width="10"/>'
texture("lighthouseRoof_diff.png", roof)
texture("crate1_diffuse.jpg", '<rect width="512" height="512" fill="#34577a"/><rect x="30" y="30" width="452" height="452" rx="18" fill="#49677c" stroke="#182c3d" stroke-width="30"/><path d="M30 90h452M30 422h452" stroke="#dcb342" stroke-width="30"/><path d="m60 90 50-50m50 50 50-50m50 50 50-50m50 50 50-50" stroke="#182c3d" stroke-width="25"/>')
# Matching flat faces avoid seams at the original cubemap's rotated edges.
sky = '<rect width="512" height="512" fill="#8eb9d3"/>'
for name in ("sky.jpg", "sky-m.jpg", "sky_top.jpg", "sky_ibl.jpg"):
    texture(name, sky)

COLORS = {
    "blue": (0.055, 0.20, 0.52), "bright_blue": (0.12, 0.34, 0.70),
    "navy": (0.025, 0.065, 0.14), "gold": (0.82, 0.56, 0.18),
    "white": (0.90, 0.93, 0.88), "steel": (0.24, 0.31, 0.36),
    "dark": (0.045, 0.06, 0.07), "yellow": (0.98, 0.66, 0.12),
    "stone": (0.35, 0.40, 0.43), "cyan": (0.15, 0.85, 0.95),
    "red": (0.67, 0.07, 0.055), "bone": (0.82, 0.75, 0.54),
}
colors = list(COLORS.values())
image = bpy.data.images.new("outpost_palette.png", width=64, height=48)
pixels = []
for y in range(48):
    for x in range(64):
        pixels.extend((*colors[(y // 16) * 4 + x // 16], 1))
image.pixels.foreach_set(pixels)
image.filepath_raw = str(OUT / "outpost_palette.png")
image.file_format = "PNG"
image.save()
materials = {}
for i, (name, color) in enumerate(COLORS.items()):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    node.interpolation = "Closest"
    mat.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = .45
    shader.inputs["Metallic"].default_value = .5 if name in ("gold", "steel") else .05
    materials[name] = (mat, i)

parts = []
models = {}


def finish(obj, name, color, bevel=0):
    obj.name = name
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("Friendly armour edges", "BEVEL")
        mod.width, mod.segments = bevel, 1
        bpy.ops.object.modifier_apply(modifier=mod.name)
        mod = obj.modifiers.new("Panel highlights", "WEIGHTED_NORMAL")
        bpy.ops.object.modifier_apply(modifier=mod.name)
    mat, tile = materials[color]
    obj.data.materials.append(mat)
    uv = obj.data.uv_layers.active or obj.data.uv_layers.new()
    for v in uv.data:
        v.uv = ((tile % 4 + .5) / 4, (tile // 4 + .5) / 3)
    parts.append(obj)
    return obj


def box(name, p, size, color, bevel=.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    obj = bpy.context.object
    obj.scale = size
    return finish(obj, name, color, min(bevel, min(size) * .25))


def cylinder(name, p, radius, depth, color, vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=p)
    return finish(bpy.context.object, name, color, .025)


def line(name, points, width, color):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_depth, curve.bevel_resolution = width, 1
    s = curve.splines.new("POLY")
    s.points.add(len(points) - 1)
    for p, v in zip(s.points, points):
        p.co = (*v, 1)
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    return finish(bpy.context.object, name, color)


def text(value, p, size, color="white", back=False):
    bpy.ops.object.text_add(location=p)
    obj = bpy.context.object
    obj.data.body = value
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.size = size
    obj.data.extrude = .008
    obj.data.resolution_u = 2
    obj.rotation_euler = (math.pi / 2, 0, math.pi if back else 0)
    bpy.ops.object.convert(target="MESH")
    return finish(bpy.context.object, value, color)


def chapter(p, radius=.6, back=False):
    x, y, z = p
    pts = [(x-radius, y, z+radius*.65), (x-radius, y, z-radius*.1)]
    pts += [(x-radius*math.cos(t), y, z-radius*.1-radius*math.sin(t)) for t in [i*math.pi/16 for i in range(17)]]
    pts += [(x+radius, y, z+radius*.65)]
    line("Raised chapter U", pts, radius*.17, "white")
    for side in (-1, 1):
        box("Chapter serif", (x+side*radius, y, z+radius*.65), (radius*.65, .06, radius*.27), "white", .01)


def export(name):
    global parts
    bpy.ops.object.select_all(action="DESELECT")
    for obj in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.screen.spm_export(filepath=str(OUT / (name + ".spm")), selection_type="selected", export_tangent=False)
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    for obj in parts:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    models[name] = parts
    parts = []


def make_gate(name, title, subtitle):
    # Inner opening is 13.7m wide; original road is 11.35m wide.
    for side in (-1, 1):
        box("Deep stone footing", (side*8, 0, .1), (2.2, 2.2, 2.2), "stone", .2)
        box("Blue gate pillar", (side*8, 0, 3.4), (1.8, 1.5, 6.4), "blue", .2)
        box("Gold pillar capital", (side*8, 0, 6.5), (2.15, 1.8, .35), "gold")
        for y in (-.8, .8):
            box("Pillar gold spine", (side*8, y, 3.3), (.14, .08, 5.6), "gold", .02)
            chapter((side*8, y*1.02, 4.8), .43)
        for z in (.75, 1.15, 1.55):
            box("Hazard pillar band", (side*8, -.81, z), (1.6, .07, .13), "yellow", .015)
        cylinder("Cap beacon", (side*8, 0, 6.95), .27, .45, "cyan")
        box("Pillar wing buttress", (side*9.1, .1, 2.0), (.65, 1.8, 3.4), "navy", .1)
    box("Overhead armoured lintel", (0, 0, 6.6), (16, 1.2, 1.35), "navy", .15)
    box("Gold lintel top", (0, 0, 7.32), (16.5, 1.35, .18), "gold", .04)
    for back in (False, True):
        sign = 1 if back else -1
        box("Blue sign face", (0, sign*.64, 6.6), (12.2, .08, 1.12), "blue")
        text(title, (0, sign*.70, 6.85), .61, back=back)
        text(subtitle, (0, sign*.70, 6.30), .28, "gold", back)
        for x in (-6.95, 6.95):
            chapter((x, sign*.72, 6.68), .34)
    export(name)


make_gate("outpost_gate_start", "MACRAGGE MOTOR POOL", "COURAGE. HONOUR. TINY WHEELS.")
make_gate("outpost_gate_corners", "COURAGE & CORNERS", "MIND THE PAULDRONS")
make_gate("outpost_gate_purity", "PURITY INSPECTION", "NO HERESY IN THE PIT LANE")
make_gate("outpost_gate_apex", "HONOUR THE APEX", "THE EMPEROR APPROVES OF BRAKING")

box("Banner foundation", (0, 0, -.4), (1.4, 1.1, 1.5), "stone")
cylinder("Banner mast", (0, 0, 2.8), .10, 6.2, "gold")
box("Banner gold edging", (0, -.09, 3.65), (2.15, .12, 3.2), "gold")
box("Blue pennant", (0, -.17, 3.7), (1.94, .12, 2.92), "blue")
box("Blue pennant reverse", (0, .01, 3.7), (1.94, .06, 2.92), "blue")
for back in (False, True):
    sign = 1 if back else -1
    chapter((0, .09 if back else -.25, 3.85), .52)
    text("XIII", (0, .10 if back else -.26, 2.65), .31, "gold", back)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.25, location=(0, 0, 6.05))
finish(bpy.context.object, "Banner finial", "gold")
export("outpost_banner")

box("Barrier foot", (0, 0, -.25), (3.8, 1.0, 1.0), "stone")
box("Low armoured barrier", (0, 0, .65), (3.7, .7, 1.3), "blue")
box("Barrier top cap", (0, 0, 1.35), (3.9, .85, .15), "gold")
for y in (-.37, .37):
    box("Yellow safety strip", (0, y, .6), (3.5, .03, .34), "yellow", .01)
    for x in (-1.5, -.9, -.3, .3, .9, 1.5):
        obj = box("Diagonal hazard stripe", (x, y*1.05, .6), (.22, .03, .36), "dark", .005)
        obj.rotation_euler.y = -.42
export("outpost_barrier")

box("Supply crate", (0, 0, .65), (1.4, 1.2, 1.3), "blue")
for side in (-1, 1):
    box("Crate band", (side*.48, 0, .65), (.12, 1.26, 1.36), "gold", .02)
for y in (-.63, .63):
    chapter((0, y, .78), .23)
box("Crate lid", (0, 0, 1.36), (1.48, 1.28, .13), "steel")
export("outpost_crate")

box("Bunker footing", (0, 0, -1), (7.8, 5.8, 3), "stone", .25)
box("Bunker walls", (0, 0, 2), (7.2, 5.2, 4), "blue", .25)
box("Bunker roof rim", (0, 0, 4.2), (8.0, 5.8, .45), "gold", .1)
box("Bunker flat roof", (0, 0, 4.5), (7.6, 5.5, .3), "navy")
for x in (-2.5, 0, 2.5):
    box("Recessed bunker view slit", (x, -2.65, 2.4), (1.7, .12, .48), "dark")
    box("Bunker cyan window", (x, -2.73, 2.45), (1.45, .04, .18), "cyan", .01)
for side in (-1, 1):
    box("Bunker buttress", (side*3.8, -1.7, 1.7), (.6, 1.3, 4.0), "navy")
text("SUPPLY DEPOT XIII", (0, -2.77, 3.45), .43, "white")
text("RATIONS. SPARES. MORE RATIONS.", (0, -2.77, 1.2), .25, "gold")
export("outpost_bunker")

box("Fortress foundation", (0, 0, -1.7), (10, 9, 4), "stone", .3)
box("Fortress main block", (0, 0, 3.0), (8, 7, 6), "blue", .3)
for x in (-4.0, 4.0):
    box("Fortress side buttress", (x, 0, 3), (1.1, 8.0, 7), "navy", .15)
box("Fortress gold parapet", (0, 0, 6.4), (9.4, 8.3, .5), "gold")
for x in (-3, -1, 1, 3):
    for y in (-3.9, 3.9):
        box("Friendly fortress crenellation", (x, y, 7.05), (1.1, .8, 1.2), "blue")
cylinder("Beacon central tower", (0, 0, 10.0), 2.1, 7, "blue", 12)
cylinder("Tower upper gold ring", (0, 0, 13.1), 2.5, .4, "gold", 12)
cylinder("Cyan navigation beacon", (0, 0, 14.1), 1.6, 1.8, "cyan", 12)
for angle in range(0, 360, 60):
    a=math.radians(angle)
    box("Beacon protective rib", (math.cos(a)*1.7, math.sin(a)*1.7, 14.15), (.17, .17, 2.0), "gold", .02)
bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.8, radius2=.3, depth=2.0, location=(0, 0, 16.1))
finish(bpy.context.object, "Gothic beacon roof", "navy")
cylinder("Beacon antenna", (0, 0, 18), .09, 3, "gold")
for y in (-3.6, 3.6):
    chapter((0, y, 4.2), 1.25)
    text("FORT MACRAGGE", (0, y*1.01, 1.3), .60, "gold", y>0)
export("outpost_fortress")

# Resolve shared quad vertices and place dressing outside the road's full width.
quads = []
for node in ET.parse(OUT / "quads.xml").getroot().findall("quad"):
    points = []
    for i in range(4):
        raw = node.get("p" + str(i))
        point = quads[int(raw.split(":")[0])][int(raw.split(":")[1])] if ":" in raw else tuple(map(float, raw.split()))
        points.append(point)
    quads.append(points)
centers = [Vector(tuple(sum(p[k] for p in q) / 4 for k in range(3))) for q in quads]
root = ET.parse(OUT / "scene.xml").getroot()
placements = []


def basis(index):
    q = quads[index]
    center = centers[index]
    start = (Vector(q[0]) + Vector(q[1])) / 2
    end = (Vector(q[2]) + Vector(q[3])) / 2
    direction = end - start
    heading = math.degrees(math.atan2(direction.x, direction.z))
    right = Vector((math.cos(math.radians(heading)), 0, -math.sin(math.radians(heading))))
    return center, right, heading


def place(model, position, heading=0, scale=1):
    xyz = " ".join(f"{v:.3f}" for v in position)
    ET.SubElement(root, "object", {"id": f"macragge-{len(placements):03}",
        "type": "animation", "model": model + ".spm", "xyz": xyz,
        "hpr": f"0 {heading:.3f} 0", "scale": f"{scale} {scale} {scale}",
        "interaction": "ghost", "skeletal-animation": "false"})
    placements.append({"model": model, "position": list(position), "heading": heading})


def safe_side(index, side, distance, radius):
    center, right, heading = basis(index)
    p = center + side * distance * right
    # Conservative all-route clearance: no scenery should enter another bend.
    for q in quads:
        a = (Vector(q[0]) + Vector(q[1])) / 2
        b = (Vector(q[2]) + Vector(q[3])) / 2
        a.y = b.y = p.y
        d = b-a
        t = max(0, min(1, (p-a).dot(d) / max(d.length_squared, .01)))
        if (p-(a+t*d)).length < 5.8 + radius:
            return None
    return p, heading


for index, name in ((0, "start"), (35, "corners"), (68, "purity"), (95, "apex")):
    center, right, heading = basis(index)
    place("outpost_gate_"+name, center, heading)
for i in range(0, len(quads), 5):
    for side in (-1, 1):
        slot = safe_side(i, side, 8.5, .9)
        if slot:
            place("outpost_barrier", slot[0], slot[1]+90)
        if i % 10 == 0:
            slot = safe_side(i, side, 10, 1.1)
            if slot:
                place("outpost_banner", slot[0], slot[1])
for i in (2, 14, 30, 44, 59, 73, 87, 100, 111):
    for side in (-1, 1):
        slot = safe_side(i, side, 9, 1.0)
        if slot:
            place("outpost_crate", slot[0], slot[1]+20*side)
            if i in (2, 44, 87):
                place("outpost_crate", slot[0]+Vector((0, 1.5, 0)), slot[1]-10*side, .8)
            break
for i, side in ((7, -1), (75, 1)):
    slot = safe_side(i, side, 14, 4.3)
    if slot:
        place("outpost_bunker", slot[0], slot[1])
place("outpost_fortress", Vector((-45, -13.0, -47)), 90)

sun = root.find("sun")
sun.set("fog", "true")
sun.set("fog-color", "155 184 205")
sun.set("fog-max", "0.16")
sun.set("fog-start", "100")
sun.set("fog-end", "400")
sun.set("sun-diffuse", "230 221 203")
sun.set("ambient", "120 137 162")
root.find("sky-color").set("rgb", "135 179 218")
for weather in list(root.findall("weather")):
    root.remove(weather)
ET.indent(root)
ET.ElementTree(root).write(OUT / "scene.xml", encoding="utf-8", xml_declaration=True)
track = ET.parse(OUT / "track.xml")
track_root = track.getroot()
track_root.set("name", "Macragge Motor Pool")
track_root.set("groups", "standard warhammer")
track_root.set("designer", "sthuizen; based on Lighthouse by Jean-Manuel Clemencon")
track_root.set("default-number-of-laps", "3")
track_root.set("is-during-day", "Y")
track_root.set("screenshot", "screenshot.jpg")
track.write(OUT / "track.xml", encoding="utf-8", xml_declaration=True)
cover = CODE / "mods/previews/macragge-outpost-cover.jpg"
if cover.exists():
    shutil.copy2(cover, OUT / "screenshot.jpg")
materials_tree = ET.parse(OUT / "materials.xml")
ET.SubElement(materials_tree.getroot(), "material", name="outpost_palette.png", shader="solid")
ET.indent(materials_tree)
materials_tree.write(OUT / "materials.xml", encoding="utf-8", xml_declaration=True)
manifest = {"name": "Macragge Motor Pool", "base": "Lighthouse", "upstream_svn_revision": 18627,
            "license": "CC-BY-SA 4.0", "route_hashes": {}, "placements": placements,
            "note": "New props are non-colliding scenery; original track collision, quads and checks retained."}
for name in ("lighthouse_track.spm", "graph.xml", "quads.xml"):
    manifest["route_hashes"][name] = hashlib.sha256((BASE / name).read_bytes()).hexdigest()
(OUT / "outpost-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
(OUT / "MOD-CREDITS.txt").write_text('''Macragge Motor Pool is a modified Lighthouse track for SuperTuxKart.
Original Lighthouse: Jean-Manuel "samuncle" Clemencon, Marianne "Auria" Gagnon,
and contributors; see the preserved upstream licenses.txt and STK asset credits.
Upstream source: https://svn.code.sf.net/p/supertuxkart/code/stk-assets/tracks/lighthouse
Original and modified track assets: Creative Commons Attribution-ShareAlike 4.0
https://creativecommons.org/licenses/by-sa/4.0/
Modified scenery, procedural textures and scene dressing: sthuizen's kart mod.
Warhammer/Ultramarines are Games Workshop properties. Unofficial fan project.
''')

# Keep each original prop in its own collection in an editable Blender library.
for i, (name, objects) in enumerate(models.items()):
    offset = Vector(((i % 4)*23, (i // 4)*25, 0))
    for obj in objects:
        obj.location += offset
image.pack()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.region_3d.view_location = (26, 20, 3)
            area.spaces.active.region_3d.view_distance = 75
bpy.ops.wm.save_as_mainfile(filepath=str(CODE / "mods/source/macragge_outpost.blend"))
print("OUTPOST READY:", OUT, "placements:", len(placements), "prop models:", len(models))
