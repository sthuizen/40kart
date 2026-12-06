"""Original servo-skull marshal, relic trophies and championship stages.

Run with tools/mod/blender.sh -b --python tools/mod/create_race_ceremonies.py.
The original cinematic cameras and timing are retained; all visible stage art
is generated here. Blender is Z-up; STK scene XML is Y-up.
"""
from pathlib import Path
import json
import math
import runpy
import shutil
import subprocess
import xml.etree.ElementTree as ET
import bpy
from mathutils import Vector

CODE=Path(__file__).resolve().parents[2]
OUT=CODE/"data/warhammer/models"
SOURCE=CODE/"mods/source/ceremonies"
STAGES=CODE/"data/warhammer/cinematics"
for p in (OUT,SOURCE,STAGES):p.mkdir(parents=True,exist_ok=True)
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.fps=25
COLORS={"bone":(.84,.78,.60),"dark":(.025,.04,.055),"steel":(.18,.23,.27),"gold":(.48,.29,.09),
        "blue":(.025,.055,.10),"cyan":(.15,.82,.9),"red":(.65,.07,.055),"paper":(.85,.81,.68),
        "silver":(.42,.49,.54),"bronze":(.38,.17,.07),"platinum":(.77,.91,.89),"green":(.22,.78,.27)}
image=bpy.data.images.new("ceremony_palette.png",width=192,height=16)
image.pixels.foreach_set([v for y in range(16) for x in range(192) for v in (*list(COLORS.values())[min(11,x//16)],1)])
image.filepath_raw=str(OUT/image.name);image.file_format="PNG";image.save()
MATS={}
for i,(name,color) in enumerate(COLORS.items()):
    m=bpy.data.materials.new("Ceremony "+name);m.use_nodes=True;m.diffuse_color=(*color,1)
    n=m.node_tree.nodes.new("ShaderNodeTexImage");n.image=image
    m.node_tree.links.new(n.outputs["Color"],m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    MATS[name]=(m,i)
parts=[]
all_exports=[]


def finish(obj,color,bone=None):
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    m,i=MATS[color];obj.data.materials.append(m)
    uv=obj.data.uv_layers.active or obj.data.uv_layers.new()
    for loop in uv.data:loop.uv=((i+.5)/12,.5)
    if bone:
        group=obj.vertex_groups.new(name=bone);group.add(list(range(len(obj.data.vertices))),1,"REPLACE")
    parts.append(obj);return obj


def box(p,size,color="steel",bone=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p);obj=bpy.context.object;obj.scale=size
    return finish(obj,color,bone)


def ball(p,size,color="bone",bone=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=p)
    obj=bpy.context.object;obj.scale=size;return finish(obj,color,bone)


def rod(a,b,r,color="steel",bone=None):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=(b-a).length,location=(a+b)/2)
    obj=bpy.context.object;obj.rotation_euler=(b-a).to_track_quat("Z","Y").to_euler()
    return finish(obj,color,bone)


def ring(p,r,color="gold",axis="Y",thickness=.04,bone=None):
    bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=6,major_radius=r,minor_radius=thickness,location=p)
    obj=bpy.context.object
    if axis=="Y":obj.rotation_euler.x=math.pi/2
    if axis=="X":obj.rotation_euler.y=math.pi/2
    return finish(obj,color,bone)


def skull(p,s=1,bone=None):
    x,y,z=p
    ball(p,(s*.24,s*.17,s*.25),"bone",bone)
    box((x,y+.015,z-.22*s),(.30*s,.22*s,.17*s),"bone",bone)
    for side in (-1,1):
        ball((x+side*.105*s,y+.15*s,z+.02*s),(.075*s,.035*s,.065*s),"dark",bone)
        ball((x+side*.105*s,y+.177*s,z+.02*s),(.033*s,.015*s,.028*s),"cyan",bone)
    for side in (-1,0,1):box((x+side*.075*s,y+.135*s,z-.23*s),(.026*s,.025*s,.11*s),"dark",bone)


def select(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]


def export(name,directory=OUT,animated=False):
    directory.mkdir(parents=True,exist_ok=True)
    select(parts)
    bpy.ops.screen.spm_export(filepath=str(directory/(name+".spm")),selection_type="selected",
        export_tangent=False,applymodifiers=False,static_mesh_frame=1)
    all_exports.append(dict(file=str((directory/(name+".spm")).relative_to(CODE)),parts=len(parts),animated=animated))
    parts.clear()


def text_texture(name,lines,color="#b89959",size=(1024,512)):
    w,h=size
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#101923"/><rect x="12" y="12" width="{w-24}" height="{h-24}" rx="16" fill="none" stroke="{color}" stroke-width="14"/>'
    for i,line in enumerate(lines):
        svg+=f'<text x="{w/2}" y="{h*(i+1)/(len(lines)+1)+18}" text-anchor="middle" font-family="Liberation Sans" font-weight="bold" font-size="{min(76,(w-96)/(len(line)*.72))}" fill="{color}">{line}</text>'
    svg+='</svg>'
    path=SOURCE/(name+".svg");path.write_text(svg)
    target=OUT/(name+".png")
    subprocess.run(["inkscape",str(path),"--export-filename="+str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return target


def plaque(name,vertices,texture,bone=None,uvmax=1):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],[(3,2,1,0)]);mesh.update()
    obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj)
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    n=mat.node_tree.nodes.new("ShaderNodeTexImage");n.image=bpy.data.images.load(str(texture),check_existing=True)
    mat.node_tree.links.new(n.outputs["Color"],mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    mesh.materials.append(mat);uv=mesh.uv_layers.new()
    points=((1,0),(0,0),(0,uvmax),(1,uvmax))
    for i,loop in enumerate(uv.data):loop.uv=points[mesh.loops[i].vertex_index]
    if bone:
        g=obj.vertex_groups.new(name=bone);g.add(list(range(4)),1,"REPLACE")
    parts.append(obj);return obj


# A single animated model works with the native start-light and rescue hooks.
bpy.ops.object.armature_add();rig=bpy.context.object;rig.name="Servo Skull Marshal Rig"
bpy.ops.object.mode_set(mode="EDIT");arm=rig.data;arm.edit_bones.remove(arm.edit_bones[0])
for name,head,tail,parent in (("Hover",(0,0,0),(0,0,.3),None),("Chain",(0,0,-.2),(0,0,-.7),"Hover"),
                              ("Thrusters",(0,0,0),(0,0,-.3),"Hover"),("Sign",(.2,0,.25),(.6,0,.25),"Hover")):
    b=arm.edit_bones.new(name);b.head=head;b.tail=tail
    if parent:b.parent=arm.edit_bones[parent]
bpy.ops.object.mode_set(mode="OBJECT")
skull((0,0,.25),1,"Hover")
box((0,-.17,.23),(.35,.25,.32),"blue","Hover")
for side in (-1,1):
    rod((side*.28,0,.10),(side*.38,-.04,-.13),.09,"steel","Hover")
    ball((side*.38,-.04,-.20),(.065,.065,.16),"cyan","Thrusters")
    rod((side*.14,0,-.04),(side*.12,0,-.34),.025,"gold","Chain")
    ring((side*.12,0,-.40),.07,"gold","Y",.018,"Chain")
ring((0,-.02,.48),.25,"gold","Y",.025,"Hover")
rod((.20,0,.25),(.65,0,.25),.035,"steel","Sign")
box((.84,0,.16),(.9,.12,.58),"dark","Sign")
# The shader shifts V positively by one third. With the exporter V flip,
# its row order wraps bottom READY -> top SET -> middle GO.
from PIL import Image,ImageDraw,ImageFont
atlas=Image.new("RGB",(512,768),"#101923");draw=ImageDraw.Draw(atlas)
font=ImageFont.truetype("/usr/share/fonts/liberation/LiberationSans-Bold.ttf",80)
for row,(label,color) in enumerate((("SET","#efc45c"),("GO!","#72df89"),("READY","#f07865"))):
    y=row*256
    draw.rounded_rectangle((8,y+8,504,y+248),radius=18,outline=color,width=12)
    draw.text((256,y+128),label,font=font,anchor="mm",fill=color)
atlas.save(OUT/"traffic_light.png")
plaque("Marshal countdown",[(.42,.067,-.08),(1.26,.067,-.08),(1.26,.067,.40),(.42,.067,.40)],OUT/"traffic_light.png","Sign",1/3)
for obj in parts:
    mod=obj.modifiers.new("Marshal skeletal motion","ARMATURE");mod.object=rig;obj.parent=rig
for frame in (1,13,25,37,49,61,71,81,91,101,111,121):
    scene.frame_set(frame)
    rescue=frame>=61;phase=(frame-61)/60*math.tau if rescue else (frame-1)/48*math.tau
    for b in rig.pose.bones:
        b.rotation_mode="XYZ";b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
    rig.pose.bones["Hover"].location.z=(.06 if rescue else .035)*math.sin(phase)
    rig.pose.bones["Hover"].rotation_euler.y=(.20 if rescue else .035)*math.sin(phase)
    rig.pose.bones["Hover"].rotation_euler.x=.10*math.sin(phase*2) if rescue else 0
    rig.pose.bones["Chain"].rotation_euler.y=.16*math.sin(phase*2) if rescue else 0
    rig.pose.bones["Sign"].scale=(.0001,)*3 if rescue else (1,1,1)
    rig.pose.bones["Chain"].scale.z=1 if rescue else .24
    rig.pose.bones["Thrusters"].scale.z=1.2+.3*math.sin(phase*2) if rescue else .75
    for b in rig.pose.bones:
        for channel in ("location","rotation_euler","scale"):b.keyframe_insert(data_path=channel,frame=frame)
scene.frame_start=1;scene.frame_end=121;scene.frame_set(1)
export("servo_skull_marshal",animated=True)
ET.ElementTree(ET.Element("referee",model="servo_skull_marshal.spm",scale="0.8 0.8 0.8",
    **{"first-start-frame":"0","last-start-frame":"48","first-rescue-frame":"60","last-rescue-frame":"120",
       "start-offset":"-1.2 1.8 2.2","start-rotation":"0 180 0"})).write(OUT/"referee.xml",encoding="utf-8",xml_declaration=True)


def trophy(color="gold",p=(0,0,0),scale=1):
    x,y,z=p
    def P(a,b,c):return (x+a*scale,y+b*scale,z+c*scale)
    box(P(0,0,.35),(2.5*scale,1.8*scale,.5*scale),"dark")
    box(P(0,0,.63),(2.1*scale,1.5*scale,.12*scale),color)
    rod(P(0,0,.7),P(0,0,2.25),.22*scale,color)
    skull(P(0,.12,1.6),1.5*scale)
    for sx,sy,r in ((-.8,0,.62),(.8,0,.62),(0,.8,.42)):
        ring(P(sx,sy,3),r*scale,color,"Y",.12*scale)
        for angle in range(0,360,60):
            a=math.radians(angle)
            rod(P(sx,sy,3),P(sx+math.cos(a)*r,sy,3+math.sin(a)*r),.035*scale,color)
    rod(P(-.8,0,3),P(0,.3,3.7),.10*scale,color)
    rod(P(.8,0,3),P(0,.3,3.7),.10*scale,color)
    rod(P(0,.3,3.7),P(0,.8,3),.10*scale,color)
    box(P(0,.24,3.78),(.75*scale,.38*scale,.16*scale),"dark")
    rod(P(0,.8,3.3),P(0,.8,4.05),.08*scale,color)
    rod(P(-.5,.8,4.05),P(.5,.8,4.05),.07*scale,color)


for color in ("gold","silver","bronze","platinum"):
    trophy(color);export("trophy_"+color)
for i,metal in enumerate(("silver","gold","bronze"),1):
    box((0,0,-.08),(2.56,2.56,1.40),"dark")
    box((0,0,.70),(2.8,2.8,.16),metal)
    for side in (-1,1):
        box((side*1.29,0,0),(.16,2.5,1.40),"blue")
        box((0,side*1.29,0),(2.5,.16,1.40),"blue")
    ring((0,1.40,.04),.48,metal,"Y",.08)
    rank={1:2,2:1,3:3}[i]
    for stroke in range(rank):
        box(((stroke-(rank-1)/2)*.18,1.43,.04),(.095,.08,.56),metal)
    export("gpwin_podium"+str(i),STAGES/"gpwin")


for which in ("gpwin","gplose"):
    directory=STAGES/which;directory.mkdir(parents=True,exist_ok=True)
    base=CODE.parent/"stk-assets/tracks"/which
    original=ET.parse(base/"scene.xml").getroot()
    root=ET.Element("scene")
    ET.SubElement(root,"track",model=which+"_track.spm",x="0",y="0",z="0")
    # Native camera curves, podium movement and starting coordinates stay exact.
    for element in original:
        if element.tag in ("default-start","camera") or (element.tag=="object" and element.get("type")=="cutscene_camera") or \
            (which=="gpwin" and element.tag=="object" and element.get("model","").startswith("gpwin_podium")):
            root.append(element)
    ET.SubElement(root,"sun",xyz="-80 120 30",**{"ambient":"155 166 177","sun-diffuse":"210 199 169","sun-specular":"180 190 205","fog":"false"})
    track=ET.parse(base/"track.xml").getroot()
    original_designer=track.get("designer", "the STK contributors")
    track.set("name","The Golden Tricycle" if which=="gpwin" else "Tactical Pit Stop")
    track.set("designer","40-K(art); cinematic camera timing by the original STK contributors")
    track.set("music","wh_finish_gp_win.music" if which=="gpwin" else "wh_finish_gp_lose.music")
    track.set("groups","warhammer");track.set("screenshot","ceremony.jpg")
    ET.ElementTree(track).write(directory/"track.xml",encoding="utf-8",xml_declaration=True)
    if which=="gpwin":
        center=(20.75,40.9,-1.93)
        box(center,(85,80,.4),"dark")
        for y in range(12,71,3):box((16,y,-1.715),(55,.045,.025),"steel")
        for x in range(-12,42,3):box((x,41,-1.715),(.045,58,.025),"steel")
        box((29,41,3.0),(1.5,44,9.5),"blue")
        for y in (22,28,34,40,46,52,58):
            box((27.9,y,3.8),(1.8,.65,11),"steel")
            box((26.9,y,7.5),(.18,.35,3.5),"gold")
        tex=text_texture("golden-tricycle-banner",["THE GOLDEN TRICYCLE","TINY WHEELS. BIG GALAXY."])
        plaque("The championship banner",[(26.7,35.5,.3),(26.7,46.3,.3),(26.7,46.3,2.4),(26.7,35.5,2.4)],tex)
        trophy("gold",(26.0,46.7,-1.7),.62)
        trophy("silver",(26.0,35.1,-1.7),.50)
        for j,ident in enumerate(k.get("id") for k in ET.parse(CODE/"data/warhammer/roster.xml").getroot()):
            y=35.9+j*1.43
            portrait=OUT/(ident+"-ceremony-icon.png")
            shutil.copy2(CODE/"data/karts"/ident/"icon.png",portrait)
            plaque("Faction honour "+ident,[(26.65,y-.52,-1.15),(26.65,y+.52,-1.15),(26.65,y+.52,-.11),(26.65,y-.52,-.11)],portrait)
        for y in (33.7,48.3):
            ET.SubElement(root,"light",id="Ceremonial floodlight "+str(y),xyz=f"16 6 {y}",color="220 200 150",distance="35",energy="2.5")
    else:
        box((-10,0,-.25),(65,40,.5),"dark")
        box((1,0,3),(1,26,7),"blue")
        for y in (-11,-6,6,11):
            box((-.2,y,3),(.8,.65,8),"steel");box((-.7,y,5.4),(.12,.3,2.5),"gold")
        tex=text_texture("pit-stop-banner",["TACTICAL PIT STOP","NOT DEFEAT.","SCHEDULED MAINTENANCE."],"#70d9de")
        plaque("Mandatory maintenance sign",[(-.9,-5,1.2),(-.9,5,1.2),(-.9,5,3.2),(-.9,-5,3.2)],tex)
        for x in range(-27,0,3):
            box((x,0,.01),(.08,6,.025),"gold")
        for x,y in ((-5,4),(-2,-5),(-1,7)):
            box((x,y,.6),(1.6,1.4,1.2),"blue")
            for side in (-1,1):box((x+side*.6,y,.6),(.10,1.5,1.25),"gold")
            skull((x,y+.74,.65),1)
        for x in (-11,-6):
            rod((x,4,.1),(x,4,1),.16,"red");box((x,4,1.1),(1.1,1.1,.12),"gold")
        ET.SubElement(root,"light",id="Maintenance floodlight",xyz="-12 7 0",color="130 210 230",distance="40",energy="3")
    export(which+"_track",directory)
    ET.indent(root);ET.ElementTree(root).write(directory/"scene.xml",encoding="utf-8",xml_declaration=True)
    for license in base.iterdir():
        if license.name.lower() in ("license.txt","licenses.txt"):shutil.copy2(license,directory/license.name)
    (directory/"MOD-CREDITS.txt").write_text("Original 40-K(art) stage, podium and banner geometry: CC BY-SA 4.0.\nCamera animation and podium coordinates adapted from the original STK cinematic; upstream credits retained.\n"+"Original stage author(s): "+original_designer+".\n")
    shutil.copy2(CODE/"data/skins/40kart/background.jpg",directory/"ceremony.jpg")
    # Every stage texture is local, so cinematic loading needs no library props.
    for path in OUT.glob("*.png"):
        if path.name=="ceremony_palette.png" or path.name.endswith("-ceremony-icon.png") or path.name.endswith("-banner.png"):
            shutil.copy2(path,directory/path.name)
    materials='<materials><material name="ceremony_palette.png" shader="solid"/>'
    for p in directory.glob("*.png"):
        if p.name!="ceremony_palette.png":materials+=f'<material name="{p.name}" shader="unlit" backface-culling="false"/>'
    materials+='</materials>\n';(directory/"materials.xml").write_text(materials)
material_root=ET.Element("materials")
for name,shader in (("ceremony_palette.png","solid"),("traffic_light.png","unlit")):
    ET.SubElement(material_root,"material",name=name,shader=shader,**{"backface-culling":"false"})
ET.indent(material_root);ET.ElementTree(material_root).write(OUT/"ceremony-materials.xml",encoding="utf-8",xml_declaration=True)
(OUT/"CEREMONY-CREDITS.txt").write_text("Servo-skull marshal, golden-tricycle trophies, podiums and stage artwork: original 40-K(art) assets, CC BY-SA 4.0.\nWarhammer is a Games Workshop property; unofficial fan project.\n")
image.pack()
for im in bpy.data.images:
    if im.source=="FILE":
        try:im.pack()
        except RuntimeError:pass
bpy.ops.wm.save_as_mainfile(filepath=str(CODE/"mods/source/race-ceremonies.blend"))
(SOURCE/"manifest.json").write_text(json.dumps(dict(exports=all_exports,marshal="servo_skull_marshal.spm",stages=["gpwin","gplose"]),indent=2)+"\n")
print("CEREMONIES READY",len(all_exports),"models; animated marshal and two complete stages",flush=True)
