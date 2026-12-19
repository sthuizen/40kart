"""Render the menu's eight-racer lineup from the editable game models.

Run with Blender: tools/mod/blender.sh -b --python tools/mod/create_interface_lineup.py
"""
from pathlib import Path
import bpy
from mathutils import Vector
import xml.etree.ElementTree as ET

CODE = Path(__file__).resolve().parents[2]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
ids = [k.get("id") for k in ET.parse(CODE / "data/warhammer/roster.xml").getroot()]
for i, ident in enumerate(ids):
    with bpy.data.libraries.load(str(CODE / "mods/source" / (ident + ".blend")), link=False) as (source, target):
        target.objects = [n for n in source.objects if "studio" not in n.lower()]
    root = bpy.data.objects.new("Lineup " + ident, None)
    scene.collection.objects.link(root)
    for obj in target.objects:
        if obj.type not in ("MESH", "ARMATURE", "EMPTY"):
            continue
        scene.collection.objects.link(obj)
        if obj.parent is None:
            obj.parent = root
    root.location = ((i - 3.5) * .73, -.06 if i % 2 else .06, 0)
    root.rotation_euler.z = .22
scene.frame_set(21)
scene.world.color = (.27, .30, .34)
for name, location, energy, size, color in (
    ("Hangar key", (-3, 4, 6), 950, 6, (1, .88, .72)),
    ("Hangar fill", (4, 2, 4), 700, 5, (.67, .84, 1)),
    ("Hangar rim", (0, -3, 4), 1100, 5, (.7, .9, 1)),
):
    bpy.ops.object.light_add(type="AREA", location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.energy, obj.data.size, obj.data.color = energy, size, color
    obj.rotation_euler = (Vector((0, 0, .4)) - obj.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add(location=(0, 8, 3.3))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, .43)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 6.25
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 2048, 480
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = True
scene.view_settings.view_transform = "AgX"
scene.render.filepath = str(CODE / "data/skins/40kart/data/gui/icons/faction-lineup.png")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(CODE / "mods/source/interface-lineup.blend"), compress=True)
bpy.ops.render.render(write_still=True)
print("LINEUP READY", len(ids), "faction racers")
