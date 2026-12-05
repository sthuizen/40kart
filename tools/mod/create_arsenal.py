"""Build original 40K-inspired pickups, projectiles, attachments and SVG HUD art.

Run with tools/mod/blender.sh. No downloaded models or extracted game art.
"""
from pathlib import Path
import json
import math
import re
import runpy
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET
import bpy
from mathutils import Vector

CODE = Path(__file__).resolve().parents[2]
OUT = CODE / "data/warhammer/models"
SRC = CODE / "mods/source/arsenal"
ICONS = CODE / "data/gui/icons"
for p in (OUT, SRC, ICONS):
    p.mkdir(parents=True, exist_ok=True)
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
COLORS = {"steel": (.24,.29,.31), "dark": (.035,.045,.055),
          "blue": (.07,.19,.37), "gold": (.63,.43,.16),
          "bone": (.78,.74,.61), "red": (.58,.055,.035),
          "cyan": (.10,.78,.90), "green": (.22,.48,.13)}
image = bpy.data.images.new("wh40k_palette.png", width=64, height=32)
image.pixels.foreach_set([v for y in range(32) for x in range(64)
                         for v in (*list(COLORS.values())[(y//16)*4+x//16],1)])
image.filepath_raw = str(OUT / image.name)
image.file_format = "PNG"
image.save()
mats = {}
for i,(name,c) in enumerate(COLORS.items()):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color=(*c,1)
    mat.use_nodes=True
    node=mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image=image
    mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    mats[name]=(mat,i)
parts=[]
models={}

def finish(obj,color):
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    mat,i=mats[color]
    obj.data.materials.append(mat)
    uv=obj.data.uv_layers.active or obj.data.uv_layers.new()
    for loop in uv.data:
        loop.uv=((i%4+.5)/4,(i//4+.5)/2)
    parts.append(obj)
    return obj

def box(p,s,c="steel"):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    obj=bpy.context.object
    obj.scale=s
    bevel=obj.modifiers.new("Armoured edges","BEVEL")
    bevel.width=min(s)*.10
    bevel.segments=1
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    return finish(obj,c)

def sphere(p,r,c="steel"):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=p)
    return finish(bpy.context.object,c)

def rod(a,b,r,c="steel",vertices=10):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=(b-a).length,location=(a+b)/2)
    obj=bpy.context.object
    obj.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
    return finish(obj,c)

def ring(p,r,c="gold",axis="Z",thickness=.025):
    bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=5,location=p,major_radius=r,minor_radius=thickness)
    obj=bpy.context.object
    if axis=="Y": obj.rotation_euler.x=math.pi/2
    if axis=="X": obj.rotation_euler.y=math.pi/2
    return finish(obj,c)

def skull(p,s=1):
    x,y,z=p
    obj=sphere(p,s*.16,"bone")
    obj.scale=(1,.55,1.05)
    box((x,y,z-s*.14),(s*.21,s*.13,s*.13),"bone")
    for sign in (-1,1):
        sphere((x+sign*s*.065,y-s*.083,z+s*.01),s*.048,"dark")
    for sign in (-1,0,1):
        box((x+sign*s*.048,y-s*.075,z-s*.15),(s*.018,s*.012,s*.08),"dark")

def seal(p,s=1):
    x,y,z=p
    for sign in (-1,1):
        box((x+sign*.035*s,y,z-.10*s),(.055*s,.014*s,.19*s),"bone")
    rod((x,y-.02*s,z),(x,y+.02*s,z),.07*s,"red")

def export(name,animate=False,seconds=1):
    global parts
    bpy.ops.object.select_all(action="DESELECT")
    # Flyable and pickup physics derive extents from the mesh. Keep the old
    # bounds and attachment offsets even though the visible geometry is new.
    reference=CODE.parent/"stk-assets/models"/(name+".spm")
    if reference.exists() and name!="bubblegum_shield":
        for obj in parts: obj.select_set(True)
        bpy.context.view_layer.objects.active=parts[0]
        bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        vertices=[v for obj in parts for v in obj.data.vertices]
        lo=[min(v.co[a] for v in vertices) for a in range(3)]
        hi=[max(v.co[a] for v in vertices) for a in range(3)]
        bounds=struct.unpack_from("<6f",reference.read_bytes(),4)
        target_lo=(bounds[0],bounds[2],bounds[1])
        target_hi=(bounds[3],bounds[5],bounds[4])
        for v in vertices:
            for a in range(3):
                v.co[a]=target_lo[a]+(v.co[a]-lo[a])*(target_hi[a]-target_lo[a])/(hi[a]-lo[a])
        bpy.ops.object.select_all(action="DESELECT")
    rig=None
    if animate:
        bpy.ops.object.armature_add()
        rig=bpy.context.object
        rig.name=name+" servo rig"
        bone=rig.data.bones[0]
        bone.name="Swatter"
        for obj in parts:
            group=obj.vertex_groups.new(name="Swatter")
            group.add(list(range(len(obj.data.vertices))),1,"REPLACE")
            modifier=obj.modifiers.new("Servo swing","ARMATURE")
            modifier.object=rig
        pose=rig.pose.bones[0]
        pose.rotation_mode="XYZ"
        for frame,angle in ((1,0),(5,-.2),(10,1.35),(18,0),(int(seconds*25),0)):
            pose.rotation_euler.x=angle if name.startswith("swatter") else angle*.025
            pose.keyframe_insert(data_path="rotation_euler",frame=frame)
        bpy.context.scene.frame_start=1
        bpy.context.scene.frame_end=int(seconds*25)
        bpy.context.scene.frame_set(1)
    for obj in parts:
        obj.select_set(True)
    if rig: rig.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.screen.spm_export(filepath=str(OUT/(name+".spm")),selection_type="selected",export_tangent=False)
    collection=bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    objects=parts+([rig] if rig else [])
    for obj in objects:
        for old in list(obj.users_collection): old.objects.unlink(obj)
        collection.objects.link(obj)
    models[name]=objects
    parts=[]

# Road pickups have the same scale and ground clearance as their STK equivalents.
box((0,0,.54),(.82,.82,.78),"blue")
for side in (-1,1):
    box((side*.32,0,.54),(.08,.87,.85),"gold")
    box((0,side*.43,.54),(.70,.07,.12),"gold")
box((0,0,.98),(.9,.9,.10),"steel")
skull((0,-.45,.64),1)
seal((.23,-.47,.78),.85)
export("gift-box")
for name,scale in (("nitrotank-small",1),("nitrotank-big",1.9)):
    rod((0,0,.18),(0,0,.65),.14,"cyan")
    for z in (.15,.23,.62,.72):
        rod((0,0,z-.035),(0,0,z+.035),.19,"steel")
    for a in range(0,360,90):
        x,y=math.cos(math.radians(a))*.16,math.sin(math.radians(a))*.16
        rod((x,y,.20),(x,y,.67),.024,"gold")
    box((0,0,.78),(.18,.18,.07),"blue")
    for obj in parts:
        obj.location*=scale
        obj.scale*=scale
    export(name)

# Hazard -> spiked proximity mine; sticky trap -> promethium spill.
rod((0,0,.17),(0,0,.40),.65,"dark",12)
rod((0,0,.38),(0,0,.46),.43,"steel")
sphere((0,0,.51),.17,"red")
for angle in range(0,360,60):
    a=math.radians(angle)
    rod((math.cos(a)*.5,math.sin(a)*.5,.26),(math.cos(a)*.87,math.sin(a)*.87,.43),.06,"gold")
export("banana")
for i in range(7):
    a=i*2.4
    obj=sphere((math.sin(a)*.54,math.cos(a)*.5,.09),.48,"dark")
    obj.scale.z=.12
for i in range(4):
    a=i*1.7
    obj=sphere((math.sin(a)*.32,math.cos(a)*.32,.13),.23,"green")
    obj.scale.z=.12
export("bubblegum")

# Krak grenade replaces the rolling bowling ball, frag grenade the cake.
for name,r,color in (("bowling",.40,"steel"),("cake",.30,"green")):
    sphere((0,0,0),r,color)
    for a in range(0,360,60):
        ring((0,0,0),r*.95,"dark",axis="X" if a==0 else "Z",thickness=.018)
        if a: break
    box((0,0,r*.85),(r*.6,r*.6,r*.45),"gold")
    ring((0,0,r*1.17),r*.26,"steel",axis="Y",thickness=.018)
    skull((0,-r*.9,0),r*1.25)
    export(name)

# Pursuing servo skull / homing shell.
sphere((0,0,0),.70,"steel")
ring((0,0,0),.72,"gold",axis="Y",thickness=.07)
skull((0,-.65,.07),3)
for sign in (-1,1):
    box((sign*.77,0,0),(.28,.65,.27),"blue")
    rod((sign*.78,.18,0),(sign*.78,.40,0),.14,"cyan")
export("rubber_ball")

# Grapple travels along Blender Y (STK forward Z).
rod((0,-.40,0),(0,.28,0),.07,"steel")
rod((0,.18,0),(0,.33,0),.16,"gold")
bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.14,radius2=0,depth=.23,location=(0,.38,0),rotation=(math.pi/2,0,0))
finish(bpy.context.object,"steel")
for sign in (-1,1):
    rod((sign*.13,.28,0),(sign*.20,.09,0),.035,"dark")
export("plunger")

# Attachments use original offsets so the engine's scaling remains appropriate.
box((0,-.9,.30),(.68,.48,.58),"dark")
for x in (-.25,.25): box((x,-.9,.32),(.08,.55,.64),"gold")
skull((0,-1.15,.36),1.4)
export("anchor")
rod((0,-.84,.4),(0,-.84,.55),.23,"red")
box((0,-.84,.58),(.26,.26,.08),"steel")
seal((0,-1.07,.50),.7)
export("bomb",animate=True,seconds=5)

# Drag chute becomes a Mechanicus brake pack with grille and cables.
box((0,-.76,.57),(.78,1.1,.65),"red")
for x in (-.29,-.145,0,.145,.29):
    box((x,-1.33,.57),(.065,.05,.45),"dark")
for sign in (-1,1):
    rod((sign*.36,-.3,.4),(sign*.36,-1.2,.9),.05,"steel")
skull((0,-1.37,.62),1.25)
export("parachute",animate=True)

# Thunder hammer: servo arm and cyan field coils, with an exported swing rig.
rod((0,0,.05),(0,0,1.52),.065,"dark")
for z in (.35,.6,.85,1.1): ring((0,0,z),.075,"gold",thickness=.022)
box((-.22,0,1.64),(.82,.25,.40),"steel")
for x in (-.58,.15):
    box((x,0,1.64),(.12,.32,.49),"blue")
    box((x,0,1.64),(.14,.34,.13),"cyan")
seal((-.20,-.16,1.65),.8)
export("swatter",animate=True,seconds=1.6)
for n in ("swatter_nolok","swatter_anim"):
    shutil.copy2(OUT/"swatter.spm",OUT/(n+".spm"))

# Open field cage leaves the driver visible; cyan hoops read as an energy field.
for axis in ("X","Y","Z"):
    ring((0,0,0),.98,"cyan",axis=axis,thickness=.026)
for z in (-.66,.66): ring((0,0,z),.73,"blue",thickness=.018)
export("bubblegum_shield")
for a,b in (("bubblegum","bubblegum-nolok"),("bubblegum_shield","bubblegum_shield_nolok")):
    shutil.copy2(OUT/(a+".spm"),OUT/(b+".spm"))
for name in ("gift-box","banana","nitrotank-small","nitrotank-big","bubblegum","bubblegum-nolok"):
    shutil.copy2(OUT/(name+".spm"),OUT/(name+"-low.spm"))

# Vector HUD icons: dark enamel, gold rim, strong silhouettes at 64px.
skull_svg='<path d="M90 79q0-34 38-34t38 34v29l-14 10v22h-48v-22l-14-10z" fill="#d6ceb4"/><path d="m100 85 20 5-5 15-15-5zm56 0-20 5 5 15 15-5z" fill="#152128"/><path d="m128 104-7 13h14zM115 123v16m13-16v16m13-16v16" stroke="#152128" stroke-width="5"/>'
icons={
 "bowling": ('KRAK', '<circle cx="128" cy="124" r="61" fill="#66777b"/><path d="M71 105h114M73 139h110M107 68v111m43-111v111" stroke="#1a282b" stroke-width="9"/><path d="m112 63 10-22h31l8 29" fill="none" stroke="#b99443" stroke-width="13"/>'),
 "cake": ('FRAG', '<rect x="77" y="72" width="103" height="112" rx="30" fill="#738151"/><path d="M81 101h95M81 134h95M110 76v101m37-101v101" stroke="#2b3524" stroke-width="8"/><path d="m106 67 10-23h35l13 32" fill="none" stroke="#b99443" stroke-width="12"/>'),
 "zipper": ('PLASMA', '<path d="m145 43-72 94h45l-8 51 76-102h-48z" fill="#62e3ed" stroke="#d6f7f4" stroke-width="7"/>'),
 "bubblegum": ('FIELD / OIL', '<path d="m128 42 67 24v59q-6 41-67 68-61-27-67-68V66z" fill="#234b64" stroke="#71dfec" stroke-width="10"/><path d="m139 70-47 63h36l-9 33 49-63h-34z" fill="#bfeef0"/>'),
 "anchor": ('GRAV LOCK', '<rect x="64" y="77" width="128" height="104" rx="9" fill="#536268"/><path d="M84 79v100m88-100v100" stroke="#b08b40" stroke-width="14"/>'+skull_svg),
 "switch": ('WARP', '<path d="M63 91q60-65 119-9l-6-35m6 35-36-2M191 153q-60 65-119 9l6 35m-6-35 36 2" fill="none" stroke="#a09cec" stroke-width="17"/>'),
 "swatter": ('THUNDER', '<path d="m100 177 48-91" stroke="#b99542" stroke-width="22"/><path d="m80 182 17 10" stroke="#72858b" stroke-width="27"/><path d="m104 58 75 34-20 45-75-34z" fill="#667b83" stroke="#14242e" stroke-width="7"/><path d="m111 60-21 45m80-15-18 42" stroke="#7aeeef" stroke-width="9"/>'),
 "rubber_ball": ('HUNTER', '<path d="m73 99-26 6v43l31 6m105-55 26 6v43l-31 6" fill="#527895"/>'+skull_svg+'<path d="M89 160h78M105 178h46" stroke="#72dae4" stroke-width="9"/>'),
 "parachute": ('BRAKE PACK', '<rect x="70" y="57" width="116" height="131" rx="17" fill="#8a3b33" stroke="#ad8c43" stroke-width="8"/><path d="M90 79h76M90 103h76M90 127h76M90 151h76" stroke="#17282b" stroke-width="11"/>'),
 "plunger": ('GRAPPLE', '<path d="m75 181 88-103M134 106l44-53 11 46-26-7m15-39-47 10 12 22" fill="none" stroke="#99b4b9" stroke-width="18"/><path d="m71 185 29-9" stroke="#d1a64a" stroke-width="12"/>'),
 "bomb": ('MELTA', '<circle cx="128" cy="133" r="57" fill="#913e31"/><path d="M112 80V59h29q10-26 35-20" fill="none" stroke="#b8974b" stroke-width="12"/>'+skull_svg),
 "bonus-box": ('REQUISITION', '<rect x="60" y="72" width="136" height="113" rx="8" fill="#294769" stroke="#a88a45" stroke-width="10"/><path d="M87 74v108m82-108v108" stroke="#a88a45" stroke-width="11"/>'+skull_svg),
 "nitro-small": ('PLASMA CELL', '<rect x="97" y="69" width="62" height="103" rx="15" fill="#73e5e8"/><path d="M89 73h78M89 166h78M107 48h42M106 190h44" stroke="#b59a57" stroke-width="15"/><path d="M102 76v85m52-85v85" stroke="#304c5b" stroke-width="9"/>'),
 "nitro-big": ('PLASMA x2', '<rect x="65" y="76" width="55" height="96" rx="12" fill="#70dfe4"/><rect x="137" y="60" width="55" height="112" rx="12" fill="#70dfe4"/><path d="M60 78h65m6-16h67M60 171h65m6 0h67" stroke="#b69a53" stroke-width="13"/>'),
 "banana": ('PROX MINE', '<path d="m74 102-23-25m131 25 23-25M74 155l-23 25m131-25 23 25" stroke="#a79770" stroke-width="15"/><ellipse cx="128" cy="134" rx="67" ry="45" fill="#5b6360" stroke="#ab8e43" stroke-width="8"/><circle cx="128" cy="117" r="23" fill="#e06142"/>'),
}
for name,(label,body) in icons.items():
    svg=SRC/(name+".svg")
    svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256"><path d="m128 9 105 59v120l-105 59L23 188V68z" fill="#111d28" stroke="#aa8744" stroke-width="9"/>'+body+f'<text x="128" y="220" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="16" fill="#e4d5ab">{label}</text></svg>')
    subprocess.run(["inkscape",str(svg),"-w","128","-h","128","--export-filename="+str(ICONS/("wh40k-"+name+".png"))],check=True)

# Plunger screen obstruction -> a cogitator interference plate, alpha corners.
overlay=SRC/"plungerface.svg"
overlay.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 256 256"><path d="M22 65 65 22h126l43 43v126l-43 43H65l-43-43z" fill="#25313a" fill-opacity=".92" stroke="#a48343" stroke-width="9"/><path d="M49 92h158M49 163h158M57 61l142 138m0-138L57 199" stroke="#822e28" stroke-width="8"/>'+skull_svg+'<text x="128" y="198" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="12" fill="#efd6a0">AUSPEX JAMMED</text></svg>')
subprocess.run(["inkscape",str(overlay),"--export-filename="+str(OUT/"plungerface.png")],check=True)

# Keep all gameplay tuning intact; change only references and pickup glow.
tree=ET.parse(CODE/"data/items.xml",parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
for item in tree.getroot():
    if not isinstance(item.tag,str): continue
    key="bubblegum" if item.tag=="bubblegum-nolok" else item.tag
    if key in icons: item.set("icon","wh40k-"+key+".png")
    if item.tag.startswith("nitro"): item.set("glow","35 210 235")
    if item.tag=="banana": item.set("glow","200 80 35")
    if item.tag=="bonus-box": item.set("glow","150 125 65")
    if item.tag.startswith("bubblegum"): item.set("glow","70 110 35")
ET.indent(tree)
tree.write(CODE/"data/items.xml",encoding="utf-8",xml_declaration=True)
items=CODE/"data/items.xml"
items.write_text(items.read_text().rstrip()+"\n")
powerups=CODE/"data/powerup.xml"
def icon_reference(match):
    element=match.group()
    name=re.search(r'name="([^"]+)"',element)[1].replace("rubber-ball","rubber_ball")
    return re.sub(r'icon="[^"]+"','icon="wh40k-'+name+'.png"',element)
powerups.write_text(re.sub(r'<item\b[^>]*>',icon_reference,powerups.read_text()))
(OUT/"ASSET-CREDITS.txt").write_text("Original procedural models and vector icons for sthuizen's unofficial Warhammer kart fan mod.\nCreated from scratch; no extracted commercial models or textures. Warhammer properties belong to Games Workshop.\nModels and SVG/PNG art: CC-BY-SA 4.0. Generator code follows the repository license.\n")
(OUT/"arsenal.json").write_text(json.dumps({"models":list(models),"icons":{k:v[0] for k,v in icons.items()},"behaviour":"Original STK physics, targeting, durations and probabilities retained."},indent=2)+"\n")
image.pack()
for i,(name,objects) in enumerate(models.items()):
    offset=Vector(((i%5)*3,(i//5)*3,0))
    # Move armatures and their mesh objects together for the source library.
    for obj in objects: obj.location+=offset
bpy.ops.wm.save_as_mainfile(filepath=str(CODE/"mods/source/warhammer_arsenal.blend"))
print("ARSENAL READY:",len(models),"models;",len(icons),"icons")
