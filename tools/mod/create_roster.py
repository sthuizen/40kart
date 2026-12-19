"""Build three original, rigged faction racers on deliberately tiny vehicles.

Blender +Y is forward, +Z is up; authoring scale .45 keeps every racer near
the existing Ultramarine's .926m height. SVG portraits follow the roster's HUD.
"""
from pathlib import Path
import argparse
import math
import sys
import os
import runpy
import shutil
import subprocess
import xml.etree.ElementTree as ET
import bpy
from mathutils import Vector

CODE=Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from trike_finish import paint, project
from grid_details import detail
SCALE=.45
PREVIEW=CODE/"mods/previews"
SOURCE=CODE/"mods/source"
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
COLORS={
    "green":(.20,.42,.075),"green_light":(.38,.62,.13),"green_dark":(.065,.15,.025),
    "red":(.65,.035,.025),"red_light":(.9,.10,.04),"black":(.012,.018,.022),
    "steel":(.36,.43,.45),"dark_steel":(.10,.14,.16),"bone":(.86,.80,.60),
    "gold":(.75,.50,.17),"purple":(.29,.035,.31),"purple_light":(.54,.10,.51),
    "white":(.91,.88,.76),"jade":(.08,.70,.50),"neon":(.35,1,.035),"leather":(.19,.095,.045),
}
parts=[]
bucket=parts
wheels={}
materials={}

def finish(obj,name,color,bone="Rider",bevel=0,smooth=False):
    obj.name=name
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        modifier=obj.modifiers.new("Friendly armour edges","BEVEL")
        modifier.width=bevel
        modifier.segments=2
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        modifier=obj.modifiers.new("Weighted highlights","WEIGHTED_NORMAL")
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    mat,index=materials[color]
    obj.data.materials.append(mat)
    project(obj.data,index)
    if smooth:
        for poly in obj.data.polygons: poly.use_smooth=True
    if bone:
        group=obj.vertex_groups.new(name=bone)
        group.add(list(range(len(obj.data.vertices))),1,"REPLACE")
    bucket.append(obj)
    return obj

def box(name,p,size,color,bone="Rider",bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    obj=bpy.context.object
    obj.scale=size
    return finish(obj,name,color,bone,min(bevel,min(size)*.35))

def ellipsoid(name,p,size,color,bone="Rider"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=p)
    obj=bpy.context.object
    obj.scale=size
    return finish(obj,name,color,bone,smooth=True)

def cylinder(name,p,r,depth,color,bone="Rider",axis=(0,0,1),vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=p)
    obj=bpy.context.object
    obj.rotation_euler=Vector(axis).to_track_quat("Z","Y").to_euler()
    return finish(obj,name,color,bone,min(.01,depth*.15),True)

def rod(name,a,b,r,color,bone="Rider"):
    d=Vector(b)-Vector(a)
    return cylinder(name,(Vector(a)+Vector(b))/2,r,d.length,color,bone,d)

def cone(name,p,r,depth,color,bone="Rider",axis=(0,0,1),r2=0):
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=r,radius2=r2,depth=depth,location=p)
    obj=bpy.context.object
    obj.rotation_euler=Vector(axis).to_track_quat("Z","Y").to_euler()
    return finish(obj,name,color,bone,smooth=True)

def plate(name,points,color,bone="Rider",thickness=.015):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],[list(range(len(points)))])
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    solid=obj.modifiers.new("Raised plate","SOLIDIFY")
    solid.thickness=thickness
    bpy.ops.object.modifier_apply(modifier=solid.name)
    return finish(obj,name,color,bone)

def line(name,points,width,color,bone="Rider"):
    curve=bpy.data.curves.new(name,"CURVE")
    curve.dimensions="3D"
    curve.bevel_depth=width
    curve.bevel_resolution=1
    spline=curve.splines.new("POLY")
    spline.points.add(len(points)-1)
    for p,co in zip(spline.points,points): p.co=(*co,1)
    obj=bpy.data.objects.new(name,curve)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target="MESH")
    return finish(bpy.context.object,name,color,bone)

def controls(color="steel"):
    rod("Mini steering column",(0,.25,.43),(0,.30,.92),.035,color,"Chassis")
    rod("Tiny handlebar",(-.26,.30,.92),(.26,.30,.92),.025,color,"Chassis")
    for side in (-1,1):
        cylinder("Handle grip",(side*.25,.30,.92),.04,.10,"black","Chassis",(1,0,0))
    cylinder("Ridiculously small saddle",(0,-.10,.66),.18,.08,"leather","Chassis")

def arms(color,armour=None,slim=False):
    for side,label in ((-1,"Left"),(1,"Right")):
        shoulder=(side*.39,-.10,1.40)
        elbow=(side*.52,.13,1.12)
        hand=(side*.25,.31,.93)
        ellipsoid(label+" shoulder",shoulder,(.14 if slim else .20,.17,.18),armour or color,label+"Arm")
        rod(label+" upper arm",shoulder,elbow,.085 if slim else .14,color,label+"Arm")
        rod(label+" forearm",elbow,hand,.08 if slim else .13,armour or color,label+"Forearm")
        ellipsoid(label+" hand",hand,(.075,.07,.07) if slim else (.11,.085,.085),color,label+"Forearm")

def legs(color,boots,slim=False):
    for side in (-1,1):
        hip=(side*.18,-.12,.84)
        knee=(side*.43,.28,.66)
        ankle=(side*.43,.21,.33)
        rod("Splayed thigh",hip,knee,.095 if slim else .145,color)
        rod("Driver shin",knee,ankle,.08 if slim else .115,color)
        ellipsoid("Knee",knee,(.11,.11,.10) if slim else (.16,.15,.14),boots)
        box("Large foot outside tiny vehicle",(side*.43,.30,.28),(.17,.30,.12) if slim else (.27,.34,.17),boots,bevel=.04)

def make_wheel(name,center):
    global bucket
    bucket=wheels[name]
    cylinder("Chunky scrap tyre",center,.21,.18,"black",None,(1,0,0),20)
    for side in (-1,1):
        cylinder("Rusty wheel rim",(center[0]+side*.096,center[1],center[2]),.135,.015,"steel",None,(1,0,0))
        cylinder("Red wheel hub",(center[0]+side*.111,center[1],center[2]),.08,.02,"red",None,(1,0,0))
    for i in range(16):
        a=i*math.tau/16
        obj=box("Off-road tread",(center[0],center[1]+.208*math.sin(a),center[2]+.208*math.cos(a)),(.18,.055,.025),"dark_steel",None,.005)
        obj.rotation_euler.x=-a
    bucket=parts

def ork():
    box("Squashed scrap chassis",(0,0,.35),(.49,.95,.18),"red","Chassis",.06)
    box("Mismatched bonnet",(0,.36,.52),(.46,.37,.22),"red","Chassis",.035)
    box("Battered nose grille",(0,.565,.46),(.47,.055,.21),"dark_steel","Chassis")
    for x in (-.17,-.085,0,.085,.17):
        cone("Toothy front bumper",(x,.60,.52),.035,.13,"bone","Chassis")
    for x in range(4):
        for y in range(2):
            box("Goff bonnet checks",(-.16+x*.105,.29+y*.11,.639),(.10,.10,.012),"bone" if (x+y)%2 else "black","Chassis",.001)
    box("Wonky rear engine",(0,-.38,.47),(.42,.30,.28),"dark_steel","Chassis")
    for side in (-1,1):
        rod("Oversized exhaust",(side*.23,-.38,.48),(side*.30,-.50,.95),.055,"steel","Chassis")
        cylinder("Black exhaust mouth",(side*.30,-.50,.97),.04,.018,"black","Chassis")
        box("Bolted side plate",(side*.27,-.02,.42),(.045,.38,.23),"red","Chassis")
        for y in (-.13,.12): ellipsoid("Visible weld bolt",(side*.30,y,.45),(.025,.025,.025),"gold","Chassis")
    controls()
    box("Ork pelvis",(0,-.12,.84),(.52,.34,.25),"leather",bevel=.05)
    ellipsoid("Huge bare green torso",(0,-.14,1.21),(.39,.26,.41),"green")
    for side in (-1,1):
        ellipsoid("Bulging pectoral",(side*.17,.065,1.34),(.20,.11,.20),"green_light")
        rod("Black harness",(side*.23,.095,1.52),(side*.10,.12,.98),.045,"leather")
    box("Giant belt",(0,-.10,.97),(.61,.40,.10),"black")
    box("Scrap buckle",(0,.13,.98),(.14,.045,.11),"steel")
    legs("green","black")
    arms("green")
    box("Lopsided shoulder armour",(-.43,-.09,1.51),(.40,.39,.17),"red","LeftArm",.035)
    for y in (-.18,.04): cone("Shoulder spike",(-.45,y,1.66),.055,.22,"bone","LeftArm")
    rod("Thick green neck",(0,-.11,1.47),(0,-.09,1.68),.17,"green","Head")
    ellipsoid("Ork huge head",(0,-.07,1.77),(.29,.23,.26),"green","Head")
    box("Massive square lower jaw",(0,.115,1.64),(.52,.27,.23),"green_light","Head",.06)
    box("Toothy grin",(0,.265,1.69),(.37,.025,.055),"black","Head",.01)
    for side in (-1,1):
        cone("Huge jutting tusk",(side*.18,.255,1.76),.045,.22,"bone","Head",(side*.20,.35,1))
        cone("Pointed Ork ear",(side*.32,-.07,1.82),.10,.25,"green","Head",(side,0,.2))
        ellipsoid("Red angry eye",(side*.11,.143,1.84),(.045,.027,.027),"red_light","Head")
        box("Heavy green brow",(side*.12,.15,1.90),(.20,.065,.065),"green_dark","Head")
    ellipsoid("Flat broad nose",(0,.212,1.79),(.11,.06,.075),"green_light","Head")
    ellipsoid("Black scrap helmet",(0,-.13,1.95),(.26,.22,.10),"black","Head")
    box("Red helmet stripe",(0,-.12,2.045),(.065,.30,.012),"red","Head",.002)

def eldar():
    ellipsoid("Tiny wraithbone grav-bike",(0,.04,.40),(.25,.54,.16),"bone","Chassis")
    ellipsoid("Purple saddle cowling",(0,-.27,.53),(.21,.26,.12),"purple","Chassis")
    cone("Long pointed bike nose",(0,.57,.46),.19,.50,"white","Chassis",(0,1,.1))
    for side in (-1,1):
        plate("Swept crescent wing",[(side*.12,.29,.42),(side*.52,-.20,.43),(side*.46,-.44,.39),(side*.18,-.15,.37)],"white","Chassis",.04)
        line("Jade wing inlay",[(side*.15,.19,.46),(side*.44,-.20,.47),(side*.39,-.33,.44)],.018,"jade","Chassis")
        cylinder("Grav thruster",(side*.17,-.43,.42),.095,.21,"purple","Chassis",(0,1,0))
        cylinder("Glowing grav nozzle",(side*.17,-.545,.42),.066,.018,"jade","Chassis",(0,1,0))
    ellipsoid("Nose spirit stone",(0,.42,.62),(.055,.09,.023),"jade","Chassis")
    controls("gold")
    box("Slender armoured hips",(0,-.12,.84),(.38,.31,.25),"purple",bevel=.055)
    ellipsoid("Elegant torso",(0,-.13,1.24),(.24,.17,.36),"purple")
    ellipsoid("Wraithbone chest plate",(0,.025,1.30),(.20,.065,.24),"white")
    ellipsoid("Heart spirit stone",(0,.095,1.35),(.055,.025,.085),"jade")
    for side in (-1,1):
        line("Chest gold filigree",[(side*.18,.04,1.47),(side*.14,.09,1.24),(side*.08,.085,1.08)],.018,"gold")
        plate("Split coat tail",[(side*.05,-.29,1.05),(side*.24,-.28,1.05),(side*.32,-.48,.53),(side*.08,-.52,.58)],"purple",thickness=.025)
    legs("purple","white",True)
    arms("purple","white",True)
    rod("Farseer neck",(0,-.10,1.48),(0,-.10,1.65),.09,"purple","Head")
    ellipsoid("Tall elegant helmet",(0,-.09,1.80),(.18,.17,.25),"white","Head")
    cone("Farseer pointed crest",(0,-.11,2.01),.15,.30,"bone","Head",(0,-.25,1),r2=.018)
    ellipsoid("Black elongated mask",(0,.071,1.77),(.13,.04,.18),"black","Head")
    for side in (-1,1):
        plate("Jade almond eye",[(side*.02,.116,1.80),(side*.115,.104,1.83),(side*.105,.117,1.79),(side*.04,.12,1.775)],"jade","Head")
        cone("Swept temple fin",(side*.20,-.20,1.90),.06,.37,"gold","Head",(side*.2,-.5,1))
    ellipsoid("Forehead rune jewel",(0,.092,1.98),(.04,.025,.065),"jade","Head")
    line("Helmet central rune",[(0,.04,2.09),(0,.10,2.02),(0,.12,1.94)],.012,"purple","Head")

def necron():
    # A tiny command barge with a crescent bow and green anti-gravity coils.
    ellipsoid("Pocket command skimmer",(0,-.02,.39),(.28,.45,.12),"dark_steel","Chassis")
    for side in (-1,1):
        line("Command crescent",[(side*.10,.55,.43),(side*.35,.33,.44),(side*.39,-.12,.43),(side*.24,-.44,.42)],.065,"steel","Chassis")
        line("Green crescent power conduit",[(side*.11,.56,.49),(side*.32,.32,.50),(side*.33,-.12,.49)],.018,"neon","Chassis")
        box("Grav footplate",(side*.29,.14,.34),(.16,.29,.055),"gold","Chassis")
        cylinder("Green grav lens",(side*.20,-.29,.29),.09,.025,"neon","Chassis")
    box("Tiny command throne",(0,-.24,.64),(.28,.17,.45),"dark_steel","Chassis")
    for x in (-.10,0,.10): rod("Throne glyph",(x,-.34,.55),(x,-.34,.81),.012,"neon","Chassis")
    controls("dark_steel")
    box("Skeletal pelvis",(0,-.12,.84),(.33,.24,.18),"steel",bevel=.045)
    rod("Mechanical spine",(0,-.16,.85),(0,-.16,1.57),.065,"dark_steel")
    ellipsoid("Dark ribcage core",(0,-.11,1.29),(.24,.15,.29),"black")
    for z,width in ((1.08,.17),(1.17,.22),(1.27,.25),(1.37,.26),(1.47,.23)):
        for side in (-1,1):
            line("Exposed metallic rib",[(side*.05,.05,z-.03),(side*width,.06,z),(side*width,-.13,z+.04)],.027,"steel")
    rod("Gold sternum",(0,.09,1.08),(0,.09,1.53),.027,"gold")
    ellipsoid("Green reactor heart",(0,.12,1.38),(.05,.028,.07),"neon")
    for side,label in ((-1,"Left"),(1,"Right")):
        shoulder=(side*.33,-.12,1.46)
        elbow=(side*.47,.13,1.10)
        hand=(side*.25,.30,.94)
        ellipsoid("Mechanical shoulder",shoulder,(.12,.13,.12),"dark_steel",label+"Arm")
        for offset in (-.035,.035):
            rod("Twin arm piston",(shoulder[0]+offset,shoulder[1],shoulder[2]),(elbow[0]+offset,elbow[1],elbow[2]),.025,"steel",label+"Arm")
        ellipsoid("Elbow swivel",elbow,(.07,.07,.07),"gold",label+"Forearm")
        rod("Exposed forearm",elbow,hand,.04,"steel",label+"Forearm")
        ellipsoid("Skeletal fist",hand,(.065,.065,.06),"steel",label+"Forearm")
        for finger in (-1,0,1):
            rod("Bony metal finger",(hand[0]+finger*.025,hand[1],hand[2]),(hand[0]+finger*.025,hand[1]+.07,hand[2]-.03),.012,"steel",label+"Forearm")
        hip=(side*.14,-.12,.85); knee=(side*.39,.27,.63); ankle=(side*.39,.21,.33)
        rod("Skeletal thigh",hip,knee,.045,"steel")
        ellipsoid("Green knee pivot",knee,(.065,.06,.065),"neon")
        for offset in (-.03,.03): rod("Leg piston",(knee[0]+offset,knee[1],knee[2]),(ankle[0]+offset,ankle[1],ankle[2]),.023,"steel")
        box("Long skeletal foot",(side*.39,.30,.27),(.13,.30,.07),"steel")
        plate("Overlord shoulder mantle",[(side*.05,-.16,1.54),(side*.43,-.16,1.53),(side*.45,-.36,1.45),(side*.05,-.29,1.46)],"gold")
    rod("Skeletal neck",(0,-.10,1.49),(0,-.10,1.70),.065,"steel","Head")
    ellipsoid("Metal death mask",(0,-.07,1.82),(.18,.14,.21),"steel","Head")
    box("Necron angular jaw",(0,.035,1.66),(.24,.15,.12),"steel","Head",.03)
    for side in (-1,1):
        box("Black sunken eye socket",(side*.077,.058,1.84),(.105,.055,.08),"black","Head",.016)
        ellipsoid("Necron green eye",(side*.077,.09,1.84),(.035,.018,.025),"neon","Head")
        box("Heavy death-mask brow",(side*.075,.075,1.90),(.13,.055,.04),"steel","Head")
    plate("Inverted nose",[(-.025,.09,1.77),(.025,.09,1.77),(0,.11,1.82)],"black","Head")
    for x in (-.075,-.025,.025,.075): box("Metal teeth slit",(x,.12,1.68),(.017,.01,.07),"black","Head",.002)
    line("Overlord head crest",[(-.18,-.11,1.86),(-.16,-.12,2.01),(0,-.13,2.08),(.16,-.12,2.01),(.18,-.11,1.86)],.025,"gold","Head")
    ellipsoid("Crown energy gem",(0,-.10,2.04),(.035,.025,.045),"neon","Head")

PORTRAITS={
"ork_scrapbuggy":'''<path fill="#4e7b2b" d="M40 38 15 42l20 26-2 43 23 27h49l23-27-2-43 20-26-25-4z"/><path fill="#78a740" d="M39 84h83l-3 43-24 19H62l-24-19z"/><path fill="#182123" d="M39 45q1-30 41-30t42 30v17H39z"/><path fill="#b7422e" d="M74 17h13l3 38H71z"/><path fill="#253a20" d="m39 68 32 7-5 11-27-7zm49 7 32-7v11l-27 7z"/><path fill="#f09440" d="m43 78 20 4-17 8zm71 0-20 4 17 8z"/><path fill="#182123" d="M52 109h56v13H52z"/><path fill="#f2e6bd" d="m49 126-9-30 19 15zm62 0 9-30-19 15z"/><path fill="#9cbd61" d="m70 86-9 16h38L88 86z"/>''',
"eldar_gravbike":'''<path fill="#e7ddbc" d="M38 75 48 41 80 8l32 33 10 34-8 47-34 29-34-29z"/><path fill="#a79a81" d="m80 11-7 54-28 15 3-34z"/><path fill="#292331" d="m45 77 35-15 35 15-7 43-28 23-28-23z"/><path fill="#31c9a4" d="m51 84 23 7-5 10-18-9zm35 7 23-7v8l-18 9z"/><path fill="#7b4385" d="m80 21 9 17-9 21-9-21z"/><path fill="#d0b160" d="m38 66-17-21 14 60m87-39 17-21-14 60"/><path fill="#52d3af" d="m80 100 6 16-6 16-6-16z"/>''',
"necron_skimmer":'''<path fill="#777f7d" d="M34 59q0-40 46-40t46 40v46l-20 14v25H54v-25l-20-14z"/><path fill="#acb2a4" d="M42 58q2-30 38-31t38 31v12H42z"/><path fill="#1a2420" d="m40 75 33 5-5 22-25-4zm47 5 33-5-3 23-25 4z"/><path fill="#88f535" d="m46 83 20 5-3 9-15-4zm48 5 20-5-2 10-15 4z"/><path fill="#17271d" d="m80 100-9 17h18z"/><path fill="#c2a75a" d="M29 68V30L80 8l51 22v38l-12-26-39-18-39 18z"/><path fill="#25332a" d="M60 124v20m13-20v20m14-20v20m13-20v20"/><path fill="#96ef37" d="m80 9 7 9-7 10-7-10z"/>''',
}
CONFIGS=[("ork_scrapbuggy","Ork Warboss","heavy","red",ork),
         ("eldar_gravbike","Eldar Farseer","light","purple",eldar),
         ("necron_skimmer","Necron Overlord","medium","neon",necron)]

def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects: obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]

def build(kart_id,display_name,weight,primary,make):
    global parts,bucket,wheels,materials
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # A batch export must not carry the previous kart's maps or animation markers.
    bpy.context.scene.timeline_markers.clear()
    for image in bpy.data.images:
        if image.name.endswith("_gloss.png"):
            image.use_fake_user=False
    parts=[]; bucket=parts
    wheel_centers={n:p for n,p in (("front_left",(-.34,.38,.21)),("front_right",(.34,.38,.21)),("rear_left",(-.34,-.36,.21)),("rear_right",(.34,-.36,.21)))}
    wheels={n:[] for n in wheel_centers}
    out=CODE/"data/karts"/kart_id
    out.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene
    scene.frame_start,scene.frame_end=1,240
    scene.render.fps=25
    panels = {"red","red_light","purple","purple_light","white","black"}
    lamps = {"jade","neon"}
    if kart_id in ("ork_scrapbuggy","chaos_minidozer"):
        lamps.add("red_light")
        panels.remove("red_light")
    if kart_id in ("tau_monowheel","guard_scoutwalker"):
        panels.add("green")
    finishes = dict(COLORS)
    if kart_id in ("guard_scoutwalker", "sister_sidecar"):
        finishes["black"] = (.103, .135, .18)
    palette, relief, gloss = paint(out, finishes, kart_id, panels=panels, lamps=lamps, compact=True)
    gloss.use_fake_user=True
    materials={}
    for i,(name,c) in enumerate(finishes.items()):
        mat=bpy.data.materials.new(kart_id+" "+name)
        mat.diffuse_color=(*c,1)
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get("Principled BSDF")
        texture=mat.node_tree.nodes.new("ShaderNodeTexImage")
        texture.image=palette
        texture.location=(-500,300)
        bump=mat.node_tree.nodes.new("ShaderNodeTexImage")
        bump.image=relief
        bump.location=(-720,-40)
        normal=mat.node_tree.nodes.new("ShaderNodeNormalMap")
        normal.location=(-400,-40)
        mat.node_tree.links.new(bump.outputs["Color"],normal.inputs["Color"])
        mat.node_tree.links.new(normal.outputs["Normal"],shader.inputs["Normal"])
        mat.node_tree.links.new(texture.outputs["Color"],shader.inputs["Base Color"])
        shader.inputs["Roughness"].default_value=.45
        shader.inputs["Metallic"].default_value=.65 if name in ("steel","dark_steel","gold") else .08
        if name in ("neon","jade"):
            shader.inputs["Emission Color"].default_value=(*c,1)
            shader.inputs["Emission Strength"].default_value=.45
        materials[name]=(mat,i)
    extras=make() or {}
    detail(kart_id,box,ellipsoid,cylinder,rod,line)
    wheel_centers.update(extras.get("wheel_centers",{}))
    if kart_id=="ork_scrapbuggy":
        for name,center in wheel_centers.items(): make_wheel(name,center)
    # All racers share the proven seven-bone animation contract, with their
    # own original geometry and four physical contacts, including hovercraft.
    arm=bpy.data.armatures.new(display_name+" skeleton")
    rig=bpy.data.objects.new(display_name+" rig",arm)
    scene.collection.objects.link(rig)
    select([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    bones={"Chassis":((0,0,.25),(0,0,.65),None),"Rider":((0,-.15,.80),(0,-.15,1.55),"Chassis"),"Head":((0,-.10,1.56),(0,-.10,1.98),"Rider")}
    for side,label in ((-1,"Left"),(1,"Right")):
        bones[label+"Arm"]=((side*.43,-.06,1.40),(side*.58,.12,1.10),"Rider")
        bones[label+"Forearm"]=((side*.58,.12,1.10),(side*.25,.30,.89),label+"Arm")
    for name,(head,tail,parent) in bones.items():
        bone=arm.edit_bones.new(name)
        bone.head,bone.tail=head,tail
        if parent: bone.parent=arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in parts:
        modifier=obj.modifiers.new("Driver rig","ARMATURE")
        modifier.object=rig
        obj.parent=rig
    def pose(frame,lean=0,bounce=0,nod=0,salute=0,wheelie=0):
        scene.frame_set(frame)
        for bone in rig.pose.bones:
            bone.rotation_mode="XYZ"
            bone.rotation_euler=(0,0,0)
            bone.location=(0,0,0)
        rig.pose.bones["Rider"].rotation_euler.z=lean
        rig.pose.bones["Rider"].location.y=bounce
        rig.pose.bones["Head"].rotation_euler.x=nod
        rig.pose.bones["RightArm"].rotation_euler.x=salute
        rig.pose.bones["RightForearm"].rotation_euler.z=salute*.48
        rig.pose.bones["Chassis"].rotation_euler.x=wheelie
        for bone in rig.pose.bones:
            bone.keyframe_insert(data_path="rotation_euler",frame=frame)
            bone.keyframe_insert(data_path="location",frame=frame)
    for args in ((1,-.10),(21,0),(41,.10),(61,0),(76,-.03,.025,-.08,1.6),
                 (91,0,0,.04,1.5),(106,-.03,.025,-.08,1.6),(121,0),(141,0),
                 (156,0,-.03,.25),(171,0,-.01,.15),(181,0,-.03,.25),
                 (201,0,0,-.05,0,.14),(216,0,.04,-.08,0,.12),(231,0),(240,0)):
        pose(*args)
    markers={"left":1,"straight":21,"right":41,"start-winning":61,"start-winning-loop":76,"end-winning":106,"end-winning-straight":121,"start-losing":141,"start-losing-loop":156,"end-losing":181,"start-jump":201,"start-jump-loop":216,"end-jump":231}
    for name,frame in markers.items(): scene.timeline_markers.new(name,frame=frame)
    scene.frame_set(21)
    rig.scale=(SCALE,)*3
    for objects in wheels.values():
        for obj in objects:
            obj.location*=SCALE
            obj.scale*=SCALE
    bpy.context.view_layer.update()
    select(parts)
    bpy.ops.screen.spm_export(filepath=str(out/(kart_id+".spm")),selection_type="selected",applymodifiers=False,export_tangent=True,static_mesh_frame=21)
    for name,objects in wheels.items():
        if not objects: continue
        center=Vector(wheel_centers[name])*SCALE
        for obj in objects: obj.location-=center
        select(objects)
        bpy.ops.screen.spm_export(filepath=str(out/("wheel_"+name+".spm")),selection_type="selected",export_tangent=True)
        for obj in objects: obj.location+=center
    if extras.get("export_motion"):
        extras["export_motion"](out)
    root=ET.Element("kart",{"name":display_name,"version":"3","model-file":kart_id+".spm","icon-file":"icon.png","minimap-icon-file":"minimap.png","shadow-file":"shadow.png","type":weight,"groups":"warhammer","rgb":" ".join(map(str,COLORS[primary]))})
    ET.SubElement(root,"sounds",engine="large" if weight=="heavy" else "small")
    ET.SubElement(root,"voices",file="voices.xml")
    ET.SubElement(root,"animations",{**{name:str(frame-1) for name,frame in markers.items()},"speed":"25"})
    wn=ET.SubElement(root,"wheels")
    for name,center in wheel_centers.items():
        props={"position":" ".join(f"{v*SCALE:.6f}" for v in (center[0],center[2],center[1])),"min-suspension":"-0.0315","max-suspension":"0.09"}
        if wheels[name]: props["model"]="wheel_"+name+".spm"
        ET.SubElement(wn,name.replace("_","-"),props)
    if extras.get("speed_objects"):
        motion=ET.SubElement(root,"speed-weighted-objects")
        for props in extras["speed_objects"]:
            ET.SubElement(motion,"object",{"position":"0 0 0","rotation":"0 0 0","scale":"1 1 1","bone":"Chassis",**props})
    nitro=ET.SubElement(root,"nitro-emitter")
    for side,label in ((-1,"a"),(1,"b")):
        ET.SubElement(nitro,"nitro-emitter-"+label,position=f"{side*.17*SCALE:.4f} {SCALE*.42:.4f} {-SCALE*.55:.4f}")
    if kart_id=="ork_scrapbuggy": ET.SubElement(root,"exhaust",file="ultramarine_trike_exhaust.xml")
    ET.indent(root)
    # Preserve the custom sound banks in the published kart definitions.
    if (out/"kart.xml").exists():
        sounds=ET.parse(out/"kart.xml").getroot().find("sounds")
        if sounds is not None:
            root.remove(root.find("sounds"))
            root.insert(0,sounds)
            ET.indent(root)
    if not os.getenv("GRID_MODELS_ONLY"):
        ET.ElementTree(root).write(out/"kart.xml",encoding="utf-8",xml_declaration=True)
    (out/"materials.xml").write_text(f'<materials><material name="{palette.name}" shader="solid" normal-map="{relief.name}" gloss-map="{gloss.name}"/></materials>\n')
    if not os.getenv("GRID_MODELS_ONLY"):
        shutil.copy2(CODE/"data/karts/ultramarine_trike/shadow.png",out/"shadow.png")
        svg=SOURCE/(kart_id+"-icon.svg")
        svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160"><g stroke="#151c22" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">'+PORTRAITS[kart_id]+'</g></svg>')
        subprocess.run(["inkscape",str(svg),"-w","128","-h","128","--export-filename="+str(out/"icon.png")],check=True)
        shutil.copy2(out/"icon.png",out/"minimap.png")
        (out/"ASSET-CREDITS.txt").write_text(f"{display_name} on a deliberately undersized vehicle. Original procedural model, rig, textures and SVG portrait for sthuizen's unofficial fan mod.\nVisual assets: CC-BY-SA 4.0. Warhammer properties belong to Games Workshop.\nThird-party game audio is documented separately in voice-sources.json; it is not GPL/CC audio.\n")
    scene.frame_set(21)
    # Native renders are of the exported game geometry; studio objects are
    # added only after exporting and are explicitly labelled in the .blend.
    scene.render.engine="CYCLES"
    scene.cycles.samples=int(os.getenv("GRID_SAMPLES","24"))
    scene.cycles.use_denoising=True
    scene.world.color=(.20,.20,.20)
    scene.view_settings.view_transform="AgX"
    scene.render.image_settings.file_format="PNG"
    scene.render.resolution_x,scene.render.resolution_y=960,960
    scene.render.resolution_percentage=100
    scene.render.film_transparent=False
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.012))
    floor=bpy.context.object
    floor.name="Studio floor - do not export"
    mat=bpy.data.materials.new("Studio grey")
    mat.diffuse_color=(.23,.28,.32,1)
    floor.data.materials.append(mat)
    for p,energy,color in (((-3,4,6),550,(1,.88,.72)),((4,1,3),420,(.65,.8,1)),((1,-4,4),650,(.8,.9,1))):
        bpy.ops.object.light_add(type="AREA",location=p)
        lamp=bpy.context.object
        lamp.name="Studio area light - do not export"
        lamp.data.energy=energy
        lamp.data.shape="DISK"
        lamp.data.size=4
        lamp.data.color=color
        lamp.rotation_euler=(Vector((0,0,.5))-lamp.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    camera=bpy.context.object
    camera.name="Studio camera - do not export"
    camera.data.type="ORTHO"
    camera.data.ortho_scale=1.25
    scene.camera=camera
    for suffix,location in (("",extras.get("camera_front",(-1.7,2.6,1.5))),
                            ("-rear",extras.get("camera_rear",(1.7,-2.6,1.5)))):
        camera.location=location
        camera.rotation_euler=(Vector((0,0,.47))-camera.location).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str(PREVIEW/(kart_id+suffix+".png"))
        bpy.ops.render.render(write_still=True)
    select([rig])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.shading.color_type="MATERIAL"
                area.spaces.active.region_3d.view_location=(0,0,.45)
                area.spaces.active.region_3d.view_distance=2
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/(kart_id+".blend")),compress=True)
    print("RACER READY:",kart_id,len(parts),"rigged parts",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only", choices=[c[0] for c in CONFIGS])
    args,_=parser.parse_known_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for config in CONFIGS:
        if not args.only or config[0]==args.only:
            build(*config)
