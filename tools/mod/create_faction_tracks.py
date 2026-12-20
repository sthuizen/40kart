"""Build seven deeply dressed derivatives without changing their race courses.

Run through blender.sh. Editable SVGs, prop libraries and provenance are emitted
alongside runtime assets. Track-local library overrides retain original collision
meshes while replacing their visible scenery; no global stock assets are edited.
"""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import random
import runpy
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from faction_tracks import TRACKS
from raceways import apply_raceway

CODE = Path(__file__).resolve().parents[2]
ASSETS = CODE.parent / "stk-assets"
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))


def textures_in(path):
    data = path.read_bytes()
    offset = 30
    result = []
    for _ in range(struct.unpack_from("<H", data, 28)[0] * 2):
        length = data[offset]
        name = data[offset+1:offset+1+length].decode()
        offset += length+1
        if name:
            result.append(name)
    return result


def bounds(path):
    return struct.unpack_from("<6f", path.read_bytes(), 4)


def write_xml(root, path):
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


class Builder:
    def __init__(self, track_id, theme):
        self.id, self.t = track_id, theme
        self.base = ASSETS / "tracks" / theme["base"]
        self.out = CODE / "data/tracks" / track_id
        self.source = CODE / "mods/source" / track_id
        self.out.mkdir(parents=True, exist_ok=True)
        self.source.mkdir(parents=True, exist_ok=True)
        # Preserve upstream files byte-for-byte before replacing selected art.
        for path in self.base.iterdir():
            if path.is_file():
                shutil.copy2(path, self.out / path.name)
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete(use_global=False)
        self.scene = bpy.context.scene
        self.parts, self.models, self.placements = [], {}, []
        self.palette()
        self.rng = random.Random(40000 + list(TRACKS).index(track_id))
        self.changed_textures = {}

    def palette(self):
        names = ["primary", "trim", "dark", "glow", "ground", "road"]
        self.colors = {n: tuple(int(self.t[n][i:i+2], 16)/255 for i in (1,3,5)) for n in names}
        self.colors.update(white=(.88,.89,.83), rust=(.39,.24,.17))
        self.image = bpy.data.images.new(self.id+"_palette.png", width=64, height=32)
        self.image.pixels.foreach_set([v for y in range(32) for x in range(64)
            for v in (*list(self.colors.values())[(y//16)*4+x//16], 1)])
        self.image.filepath_raw = str(self.out / self.image.name)
        self.image.file_format = "PNG"
        self.image.save()
        self.mats = {}
        for i, (name, color) in enumerate(self.colors.items()):
            mat = bpy.data.materials.new(name)
            mat.diffuse_color = (*color, 1)
            mat.use_nodes = True
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Roughness"].default_value = .6
            node = mat.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = self.image
            mat.node_tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
            self.mats[name] = (mat, i)

    def finish(self, obj, name, color):
        obj.name = name
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        mat, tile = self.mats[color]
        obj.data.materials.append(mat)
        uv = obj.data.uv_layers.active or obj.data.uv_layers.new()
        for loop in uv.data:
            loop.uv = ((tile%4+.5)/4, (tile//4+.5)/2)
        self.parts.append(obj)
        return obj

    def box(self, p, s, color="primary", name="Armour panel"):
        bpy.ops.mesh.primitive_cube_add(size=1, location=p)
        obj = bpy.context.object
        obj.scale = s
        return self.finish(obj, name, color)

    def cone(self, p, r, depth, color="primary", top=0, vertices=8, name="Spire"):
        bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r, radius2=top,
                                       depth=depth, location=p)
        return self.finish(bpy.context.object, name, color)

    def orb(self, p, s, color="glow", name="Spirit stone"):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, location=p)
        obj = bpy.context.object
        obj.scale = s
        return self.finish(obj, name, color)

    def line(self, points, width, color="trim", name="Raised conduit"):
        curve = bpy.data.curves.new(name, "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth, curve.bevel_resolution = width, 0
        spline = curve.splines.new("POLY")
        spline.points.add(len(points)-1)
        for p, v in zip(spline.points, points):
            p.co = (*v, 1)
        obj = bpy.data.objects.new(name, curve)
        self.scene.collection.objects.link(obj)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target="MESH")
        return self.finish(bpy.context.object, name, color)

    def text(self, value, p, size=.45, color="white", back=False):
        bpy.ops.object.text_add(location=p)
        obj = bpy.context.object
        obj.data.body, obj.data.align_x, obj.data.align_y = value, "CENTER", "CENTER"
        obj.data.size, obj.data.extrude, obj.data.resolution_u = size, .008, 1
        obj.rotation_euler = (math.pi/2, 0, math.pi if back else 0)
        bpy.ops.object.convert(target="MESH")
        return self.finish(obj, value, color)

    def emblem(self, x=0, y=-.25, z=2, r=.6):
        style = self.t["style"]
        if style == "chaos":
            for i in range(8):
                a=i*math.pi/4
                dx,dz=math.cos(a),math.sin(a)
                self.line([(x,y,z),(x+r*dx,y,z+r*dz)],r*.065)
                self.line([(x+r*.67*dx-r*.17*dz,y,z+r*.67*dz+r*.17*dx),
                           (x+r*dx,y,z+r*dz),(x+r*.67*dx+r*.17*dz,y,z+r*.67*dz-r*.17*dx)],r*.045)
        elif style in ("eldar","necron"):
            self.line([(x,y,z+r),(x-r*.5,y,z),(x,y,z-r),(x+r*.5,y,z),(x,y,z+r)],r*.09,"glow")
            self.line([(x,y,z-r),(x,y,z+r*.6)],r*.06)
            if style=="necron":
                for side in (-1,1):
                    self.line([(x+side*r*.5,y,z+.2*r),(x+side*r*.9,y,z+.2*r),(x+side*r*.9,y,z-r*.6)],r*.08,"glow")
        elif style=="tau":
            self.line([(x+r*math.cos(i*math.tau/24),y,z+r*math.sin(i*math.tau/24)) for i in range(25)],r*.09)
            self.line([(x-r,y,z),(x+r,y,z)],r*.09)
            self.line([(x,y,z),(x,y,z-r)],r*.09)
        elif style=="sisters":
            self.line([(x,y,z-r),(x,y,z+r)],r*.12)
            for side in (-1,1):
                self.line([(x,y,z),(x+side*r*.7,y,z+r*.6),(x+side*r*.85,y,z+r*.25),(x+side*r*.5,y,z-r*.2)],r*.11)
            self.line([(x-r*.45,y,z-r*.35),(x+r*.45,y,z-r*.35)],r*.10)
        elif style=="guard":
            for side in (-1,1):
                for j in range(3):
                    self.line([(x,y,z-j*r*.22),(x+side*r*(1-j*.18),y,z+r*(.65-j*.3))],r*.10)
            self.orb((x,y,z),(.18*r,.10*r,.30*r),"white","Winged skull")
        else:
            self.box((x,y,z),(.9*r,.12,1.1*r),"white","Ork glyph jaw")
            for side in (-1,1):
                self.box((x+side*.22*r,y-.08,z+.2*r),(.20*r,.10,.18*r),"dark","Glyph eye")
                self.cone((x+side*.38*r,y,z-.5*r),.13*r,.65*r,"white",name="Glyph tusk")

    def export(self, name):
        bpy.ops.object.select_all(action="DESELECT")
        for obj in self.parts:
            obj.select_set(True)
        bpy.context.view_layer.objects.active=self.parts[0]
        bpy.ops.screen.spm_export(filepath=str(self.out/(name+".spm")), selection_type="selected", export_tangent=False)
        collection=bpy.data.collections.new(name)
        self.scene.collection.children.link(collection)
        for obj in self.parts:
            for old in list(obj.users_collection):
                old.objects.unlink(obj)
            collection.objects.link(obj)
        self.models[name]=self.parts
        self.parts=[]

    def make_props(self):
        s=self.t["style"]
        # Four distinct signs, wide enough to straddle the source track.
        titles=[self.t["name"].upper(), self.t["secondary"], "PIT CREW AHEAD", "TINY VEHICLE INSPECTION"]
        for gate,title in enumerate(titles):
            for side in (-1,1):
                x=side*9
                self.box((x,0,2.8),(1.3,1.5,7),"primary","Gate pylon")
                self.box((x,0,-.6),(2.2,2.4,2),"ground","Deep foundation")
                self.emblem(x,-.8,3.6,.55)
                self.cone((x,0,6.8),.65,1.6,"trim",top=.3 if s in ("tau","guard","necron") else 0)
            if s=="eldar":
                self.line([(-9,0,6),(-6,0,7.5),(0,0,8.2),(6,0,7.5),(9,0,6)],.35,"primary","Sweeping wraithbone arch")
                self.box((0,0,6.7),(15,.95,1.25),"primary","Wraithbone sign backing")
            else:
                self.box((0,0,6.7),(18.5,1.0,1.3),"dark","Gate beam")
            if s=="ork":
                for x in range(-8,9,2):
                    self.cone((x,0,7.7),.4,1.0,"white",name="Scrap teeth")
            if s=="chaos":
                for x in (-6,-3,0,3,6): self.cone((x,0,8),.35,1.6,"trim",name="Warp spikes")
            if s=="sisters":
                self.cone((0,0,8.2),1.5,2,"trim",vertices=4,name="Gothic gate crown")
            for back in (False,True):
                y=.58 if back else -.58
                self.text(title,(0,y,6.9),min(.52,12/max(len(title),1)),back=back)
                self.text(self.t["motto"],(0,y,6.38),.24,"trim",back)
            self.export(f"faction_gate_{gate}")

        self.box((0,0,-.5),(1.3,1.3,1.6),"ground")
        self.cone((0,0,2.4),.07,6,"trim",top=.07,name="Banner mast")
        self.box((0,0,3.2),(1.8,.18,2.7),"primary","Faction banner")
        for y in (-.16,.16): self.emblem(0,y,3.4,.64)
        self.export("faction_banner")

        self.box((0,0,.4),(3.8,.8,1.2),"dark","Roadside barrier")
        self.box((0,-.44,.65),(3.6,.10,.4),"trim","Barrier reflective band")
        for x in (-1.5,-.9,-.3,.3,.9,1.5):
            obj=self.box((x,-.51,.65),(.22,.04,.45),"primary","Hazard stripe")
            obj.rotation_euler.y=.4
        self.export("faction_barrier")
        self.box((0,0,.7),(1.5,1.3,1.4),"primary","Requisition chest")
        for x in (-.55,.55): self.box((x,0,.7),(.12,1.4,1.5),"trim","Chest straps")
        self.emblem(0,-.7,.78,.32)
        self.export("faction_crate")

        self.cone((0,0,1.5),.14,3.6,"dark",top=.12,name="Lumen post")
        if s=="tau":
            self.orb((0,0,3.2),(.7,.7,.16),"primary","Floating lamp drone")
            self.orb((0,0,2.98),(.25,.25,.12),"glow","Drone lens")
            for side in (-1,1): self.box((side*.5,0,3.5),(.12,.2,.45),"trim","Drone antenna")
        elif s in ("eldar","necron"):
            self.orb((0,0,3.1),(.32,.22,.75),"glow","Suspended power crystal")
            for side in (-1,1): self.line([(side*.7,0,2.4),(side*.6,0,3.5),(side*.2,0,4)],.12,"primary")
        else:
            self.box((0,0,3.1),(.75,.65,.9),"primary","Armoured lantern")
            self.box((0,-.36,3.1),(.5,.06,.65),"glow","Lumen panel")
            for x in (-.2,0,.2): self.box((x,-.41,3.1),(.05,.05,.7),"dark","Lamp grille")
            self.cone((0,0,3.9),.6,.8,"trim",vertices=4,name="Lantern crown")
        self.export("faction_lamp")

        # Distinct silhouettes replace the original stock vegetation.
        if s=="eldar":
            for side in (-1,1):
                self.line([(0,0,-1),(side*.25,0,2),(side*1.2,.1,5),(side*1.8,0,8)],.22,"primary","Wraithbone growth")
                self.line([(side*.5,0,3),(side*2,0,4.8),(side*3,.1,5.1)],.13,"primary")
            self.orb((0,0,5.5),(.4,.3,.7),"glow","Spiritstone heart")
        elif s=="necron":
            self.box((0,0,2.7),(1.0,1.0,7.5),"dark","Buried tomb pylon")
            self.cone((0,0,6.9),.72,1.6,"primary",vertices=4)
            for side in (-1,1): self.box((side*.53,0,3.4),(.08,.6,5.3),"glow","Gauss channel")
        elif s=="tau":
            self.cone((0,0,2.5),.28,6,"primary",top=.18,name="Air-caste antenna")
            for z in (2,4,5.5): self.orb((0,0,z),(1.2,1.2,.16),"trim","Sensor dish")
        elif s=="chaos":
            self.cone((0,0,3),1.3,9,"dark",vertices=5,name="Warp basalt spear")
            for side in (-1,1): self.line([(0,0,2),(side*2,0,4),(side*2.4,0,6)],.22,"primary","Warp thorn")
            self.emblem(0,-.6,3,.75)
        else:
            self.cone((0,0,3.5),.32,9,"dark",top=.10,vertices=6,name="Scorched trunk")
            for side,z in ((-1,2),(1,4),(-1,5.5)):
                self.line([(0,0,z),(side*1.2,0,z+1),(side*2,.1,z+1.3)],.13,"dark","Bare branch")
            if s=="ork":
                self.box((0,-.35,3),(1.1,.1,1.6),"primary","Looted sign")
                self.emblem(0,-.43,3,.5)
            if s=="sisters":
                self.cone((0,0,7.8),.6,1.3,"trim",vertices=4,name="Reliquary finial")
        self.export("faction_tree")
        for i in range(5):
            a=i*math.tau/5
            self.cone((math.cos(a)*.25,math.sin(a)*.25,.3),.18,.8,"primary",vertices=4,name="Ground crystal / scrap spike")
        self.export("faction_groundprop")

        self.make_landmark()
        # Bunkers / sanctums / habitation domes use faction-specific forms.
        if s in ("eldar","tau"):
            self.orb((0,0,1.5),(4.5,3.6,3.8),"primary","Rounded habitation shell")
            for x in (-2,0,2): self.orb((x,-3.0,2.5),(.55,.18,.4),"glow","View port")
            self.cone((0,0,5),.2,3,"trim",top=.12,name="Roof antenna")
        else:
            self.box((0,0,1.5),(7,5,5),"primary","Fortified walls")
            self.box((0,0,4),(8,6,.6),"trim","Parapet")
            for x in (-2.5,0,2.5): self.box((x,-2.55,2),(1.5,.15,.35),"dark","Gun slit")
            for x in (-3,3): self.box((x,-2.6,1.5),(.7,1.2,5),"dark","Buttress")
            if s in ("chaos","sisters"):
                for x in (-3,3): self.cone((x,0,6),.6,3,"trim",vertices=4)
        self.emblem(0,-3.7 if s in ("eldar","tau") else -2.7,3,.6)
        self.export("faction_bunker")

        # A substantial broken monument adds a new distant skyline.
        for x,h in ((-4,10),(-1.5,6),(2,8),(4,12)):
            self.box((x,0,h/2-1),(1,1.7,h+2),"ground","Ruined pier")
            self.cone((x,0,h+.5),.65,1.8,"trim",vertices=4)
        self.line([(-4,0,6),(-2,0,9),(0,0,10)],.3,"primary","Broken arch")
        self.line([(4,0,7),(2,0,9),(1,0,9.5)],.3,"primary","Broken arch")
        for i in range(14):
            self.box((self.rng.uniform(-5,5),self.rng.uniform(-3,3),-.3),
                     (self.rng.uniform(.4,1.5),.6,.7),"ground","Scattered rubble")
        self.export("faction_ruin")

        # Faction vehicles parked at the edges, never on the driving surface.
        if s in ("eldar","tau","necron"):
            self.orb((0,0,1),(2.3,3.5,.6),"primary","Abandoned skimmer hull")
            for side in (-1,1): self.line([(side,0,1),(side*3,1,1.4),(side*2.6,-2,.7)],.3,"trim","Broken swept wing")
            self.orb((0,0,1.8),(.8,1,.5),"dark","Cockpit")
        else:
            self.box((0,0,.8),(3,4.8,1.4),"primary","Abandoned tracked vehicle")
            for side in (-1,1):
                self.box((side*1.7,0,.5),(.7,5.3,1.2),"dark","Tank tread")
                for y in range(-2,3): self.box((side*1.7,y,.5),(.76,.2,1.25),"road","Cleat")
            self.box((0,0,1.8),(2.2,2.5,.9),"primary","Tank turret")
            self.line([(0,-1,2),(0,-4,2),(.2,-4.4,1.5)],.15,"dark","Bent cannon")
        self.emblem(0,-1.5,1.9,.35)
        self.export("faction_wreck")

    def make_landmark(self):
        s=self.t["style"]
        if s=="ork":
            for side in (-1,1):
                self.box((side*4,0,6),(1.4,2,15),"rust","Scrap gantry leg")
                for z in range(0,13,2): self.box((side*4,-1.1,z),(.9,.15,.2),"trim","Ladder rung")
            self.box((0,0,13),(13,2,1.5),"primary","Looted crane beam")
            self.line([(1,0,13),(1,0,6)],.10,"dark","Crane cable")
            self.line([(1,0,6),(1,0,4.5),(2,0,4.5),(2.3,0,5)],.20,"trim","Crane hook")
            self.box((0,-1.1,11),(6,.3,3),"primary","Scrapyard glyph billboard")
            self.emblem(0,-1.3,11,1.2)
        elif s=="eldar":
            for side in (-1,1):
                self.line([(side*4,0,-2),(side*5,0,3),(side*4,0,9),(side*1.5,0,15)],.7,"primary","Wraithbone webway blade")
            self.orb((0,0,8),(2.7,.4,4.2),"glow","Webway heart")
            self.emblem(0,-.5,8,2)
        elif s=="necron":
            for z,width in ((0,12),(2,9),(4,6),(6,3)):
                self.box((0,0,z),(width,width,3),"dark","Stepped tomb monolith")
                self.box((0,-width/2-.03,z+.5),(width*.8,.10,.12),"glow","Tomb energy inlay")
            self.cone((0,0,10),2,6,"primary",vertices=4,name="Monolith apex")
            self.emblem(0,-3.1,5,1.5)
        elif s=="chaos":
            self.box((0,0,1),(10,8,5),"primary","Warp foundry")
            for side in (-1,1):
                self.cone((side*4,0,8),1.4,13,"dark",top=.4,vertices=6,name="Warp furnace chimney")
                self.orb((side*4,0,15),(1.8,1.5,2),"glow","Warp fire crystal")
            self.emblem(0,-4.2,5,2.8)
        elif s=="tau":
            self.cone((0,0,3),3,8,"dark",top=2,name="Orbital docking stem")
            self.orb((0,0,7),(8,6,1.0),"primary","Air caste landing saucer")
            for a in range(0,360,60):
                x,y=6*math.cos(math.radians(a)),5*math.sin(math.radians(a))
                self.orb((x,y,7.6),(.65,.65,.16),"glow","Landing beacon")
            self.orb((0,0,9),(3,3,1.5),"primary","Port control dome")
            self.emblem(0,-3,9,1)
        elif s=="guard":
            self.box((0,0,1),(10,7,5),"primary","Forward command bunker")
            self.box((0,0,4),(11,8,.6),"trim","Bunker reinforced roof")
            for x in (-4,4):
                self.box((x,0,7),(1.3,1.3,7),"dark","Vox tower")
                self.line([(x,0,10),(x+2,0,11),(x-2,0,11)],.10,"trim","Vox aerial")
            self.emblem(0,-3.7,3,1.4)
            self.text("RATIONS & REPAIRS",(0,-3.7,1),.5)
        else:
            self.box((0,0,2),(9,7,7),"primary","Convent nave")
            for x in (-4,4):
                self.box((x,0,8),(2,3,15),"dark","Convent bell tower")
                self.cone((x,0,17),1.6,5,"trim",vertices=4,name="Cathedral spire")
                self.cone((x,-1.6,11),.5,1.4,"trim",top=.5,name="Sanctuary bell").rotation_euler.x=math.pi/2
            self.orb((0,-3.6,5),(1.7,.1,1.7),"glow","Stained-glass rose")
            self.emblem(0,-3.8,5,1.2)
        self.export("faction_landmark")

    def make_textures(self):
        t=self.t
        rect=lambda c:f'<rect width="512" height="512" fill="{c}"/>'
        grain="".join(f'<circle cx="{self.rng.randrange(512)}" cy="{self.rng.randrange(512)}" r="{self.rng.randrange(1,4)}" fill="{self.rng.choice((t["dark"],t["trim"]))}" opacity=".19"/>' for _ in range(900))
        # All patterns are new vector artwork, not tinted upstream photographs.
        glyph='<path d="M256 90 330 256 256 422 182 256Z M256 90v332M182 256h148" fill="none" stroke="'+t["glow"]+'" stroke-width="12"/>'
        if t["style"]=="tau": glyph='<circle cx="256" cy="256" r="130" fill="none" stroke="'+t["trim"]+'" stroke-width="22"/><path d="M126 256h260m-130 0v130" stroke="'+t["trim"]+'" stroke-width="22"/>'
        if t["style"]=="chaos":
            glyph=''.join(f'<path d="M256 256l{math.cos(i*math.pi/4)*150:.1f} {math.sin(i*math.pi/4)*150:.1f}" stroke="{t["trim"]}" stroke-width="16"/>' for i in range(8))
        if t["style"]=="sisters": glyph='<path d="M256 430V86m0 205-92-120-40 80 80 70m52-30 92-120 40 80-80 70m-120 44h176" fill="none" stroke="'+t["trim"]+'" stroke-width="24"/>'
        if t["style"]=="ork": glyph='<path d="M145 120h222v238H145Z" fill="'+t["trim"]+'"/><path d="M170 180h56v48h-56m116-48h56v48h-56m-100 80v80m70-80v80m70-80v80" stroke="'+t["dark"]+'" stroke-width="20"/>'
        panel=rect(t["primary"])+f'<path d="M4 4h504v504H4Z M20 128h472M20 384h472" stroke="{t["dark"]}" stroke-width="12" fill="none"/>'+glyph+grain
        metal=rect(t["dark"])+f'<path d="M4 4h504v504H4Z M0 128h512M0 384h512M128 0v512M384 0v512" stroke="{t["road"]}" stroke-width="9" fill="none"/>'+grain
        road=rect(t["road"])+grain+f'<path d="M16 0v512M496 0v512" stroke="{t["trim"]}" stroke-width="14"/><path d="M32 0v512M480 0v512" stroke="{t["dark"]}" stroke-width="5"/><path d="M48 128h416M48 384h416" stroke="{t["dark"]}" stroke-width="3"/>'
        wall=rect(t["ground"])+grain+f'<path d="M0 128h512M0 256h512M0 384h512M128 0v128M384 0v128M256 128v128M128 256v128M384 256v128M256 384v128" stroke="{t["dark"]}" stroke-width="7"/>'
        screen=rect(t["dark"])+f'<path d="M32 32h448v448H32Z" fill="none" stroke="{t["trim"]}" stroke-width="12"/>'+glyph+f'<path d="M64 450h384M64 475h240" stroke="{t["glow"]}" stroke-width="6"/>'
        glass=rect(t["dark"])+f'<path d="M0 0 512 512M512 0 0 512M256 0v512M0 256h512" stroke="{t["trim"]}" stroke-width="18"/>'+glyph
        arrow=rect(t["primary"])+f'<path d="M60 210h210V100l190 156-190 156V302H60Z" fill="{t["trim"]}"/>'
        self.patterns={"ground":rect(t["ground"])+grain,"road":road,"wall":wall,"panel":panel,"metal":metal,
            "screen":screen,"glass":glass,"sky":rect(t["sky"]),
            "glow":f'<defs><radialGradient id="g"><stop stop-color="{t["glow"]}"/><stop offset=".35" stop-color="{t["glow"]}" stop-opacity=".8"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient></defs><rect width="512" height="512" fill="url(#g)"/>',
            "water":rect(t["dark"])+f'<path d="M0 100q128-30 256 0t256 0M0 300q128-30 256 0t256 0" fill="none" stroke="{t["ground"]}" stroke-width="3"/>',
            "arrow":arrow,"hidden":'<rect width="512" height="512" fill-opacity="0"/>',
            "normal":rect("#8080ff"),"mask":rect("#000000"),"ambient":rect("#b6bbb4"),
            "check":rect(t["dark"])+''.join(f'<rect x="{x}" y="{y}" width="64" height="64" fill="{t["trim"]}"/>' for x in range(0,512,64) for y in range(0,512,64) if (x//64+y//64)%2)}
        # Preserve hand-drawn SVGs instead of overwriting them on rebuild.
        if t["style"] == "ork":
            self.patterns.update(road=None, girder=None)
        elif t["style"] == "eldar":
            self.patterns.update(road=None, ground=None)
        elif t["style"] == "necron":
            self.patterns.update(road=None, road_gloss=None)
        self.rasters={}
        for category,body in self.patterns.items():
            svg=self.source/(category+".svg")
            if body is not None:
                svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'+body+'</svg>')
            png=self.source/(category+".png")
            subprocess.run(["inkscape",str(svg),"--export-filename="+str(png)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            jpg=self.source/(category+".jpg")
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(png),"-q:v","3",str(jpg)],check=True)
            self.rasters[category]=(png,jpg)

    def classify(self, name):
        n=name.lower()
        if self.t["style"] == "ork" and n in ("wood_beam.png","wood_beam2.png","wood_beam3.png","modern_mine_beam.png"):
            return "girder"
        if any(v in n for v in ("_nm.","normal","_nr.")): return "normal"
        if "leaves_alpha" in n: return "mask"
        if any(v in n for v in ("transpar", "reset", "distord", "pix.","pix_", "shadow", "alpha.jpg")): return None
        if any(v in n for v in ("sky","ibl","sunset","star-back","landscapemount")): return "sky"
        if any(v in n for v in ("arrow","direction","zipper","booster")): return "arrow"
        if any(v in n for v in ("checker","checkbor","checkboard","startingline")): return "check"
        if any(v in n for v in ("plants","grass-anim","tree_1","tree_no","catail","cattail","koi","flower","vegetation","sakura","leaves","grassalpha","ivy","web","lily","waterlily","conifer","cactus","sagebrush","gfx_cloud","dynamic_cloud")): return "hidden"
        if any(v in n for v in ("gloss",)): return None
        if any(v in n for v in ("halo","flare","dynamiclight","lightningglow","light-1","light.png","bulb","torch","lantern_glow")): return "glow"
        if any(v in n for v in ("water","lava","pond","seabed","mudpot")): return "water"
        if any(v in n for v in ("road","track_01","trail","ground","tile3","plate1","woodbridge","wooda.","woodb.","woodc.","cobblestone","tiles")): return "road"
        if any(v in n for v in ("sign","welcome","painting","wesnoth","picture","locationatlas","screen","terminal","comp1","books","president","paper","ghost","crate_msg")): return "screen"
        if any(v in n for v in ("window","rosette","glass")): return "glass"
        if any(v in n for v in ("sand","grass","rock","dirt","canyon","mountain","earth","snow")): return "ground"
        if any(v in n for v in ("wall","brick","plaster","concrete","pagoda","egypt","sphinx","camel","monkey")): return "wall"
        if any(v in n for v in ("metal","rust","beam","pipe","trim","iron","grid","chain","wire","fence","wood","rope","rail","grate","bark","tree_zen","roof","ribs","support")): return "metal"
        return "panel"

    def restyle_textures(self, directory, extras=()):
        refs=set(extras)
        for mesh in directory.glob("*.spm"):
            refs.update(textures_in(mesh))
        if directory==self.out:
            refs.update(p.name for p in self.base.iterdir() if p.suffix.lower() in (".png",".jpg"))
        for name in sorted(refs):
            if name==self.image.name or name.startswith("faction_") or name=="faction-cover.jpg" or "screenshot" in name or "sshot" in name or name=="bild.png": continue
            if Path(name).name!=name: raise ValueError(name)
            category=self.classify(name)
            if category is None: continue
            source=self.rasters[category][1 if name.lower().endswith((".jpg",".jpeg")) else 0]
            shutil.copy2(source,directory/name)
            self.changed_textures[str((directory/name).relative_to(self.out))]=category

    def preserve_materials(self,directory):
        """Local texture aliases need local copies of the shared physics settings.

        Without these, a new local material can shadow the shared material's
        gravity/adhesion/slowdown flags even though every mesh is unchanged.
        Dependent masks and normal maps also resolve relative to this container.
        """
        path=directory/"materials.xml"
        root=ET.parse(path).getroot() if path.exists() else ET.Element("materials")
        names={n.get("name") for n in root.findall("material")}
        refs={p.name for p in directory.iterdir() if p.suffix.lower() in (".png",".jpg")}
        for mesh in directory.glob("*.spm"): refs.update(textures_in(mesh))
        shared={m.get("name"):m for m in ET.parse(ASSETS/"textures/materials.xml").getroot().findall("material")}
        for mat in shared.values():
            if mat.get("name") in refs and mat.get("name") not in names:
                root.append(copy.deepcopy(mat))
                names.add(mat.get("name"))
        for mat in root.findall("material"):
            for attr in ("normal-map","gloss-map","tex-layer-2","mask","uv-two-tex"):
                name=mat.get(attr)
                if not name: continue
                if self.classify(name)=="mask":
                    shutil.copy2(self.rasters["mask"][1 if name.endswith(".jpg") else 0],directory/name)
                    continue
                source=ASSETS/"textures"/name
                if source.exists(): shutil.copy2(source,directory/name)
        if self.image.name not in names:
            ET.SubElement(root,"material",name=self.image.name,shader="solid")
        if self.t["style"] == "necron" and directory == self.out:
            # Blue controls emission. Keep both kerbs readable under the obelisks.
            road = root.find("material[@name='road.jpg']")
            road.set("gloss-map", "tomb_rail_gloss.png")
            shutil.copy2(self.rasters["road_gloss"][0], directory/"tomb_rail_gloss.png")
        write_xml(root,path)

    def library_style(self, name):
        n=name.lower()
        if any(v in n for v in ("tree","accacia","palm","cypress","roots")): return "faction_tree"
        if any(v in n for v in ("grass","bush","plant","flower","mushroom","agave","cattail","waterlily","fern")): return "faction_groundprop"
        if any(v in n for v in ("lamp","lantern","candle","torch","light","fireflies")): return "faction_lamp"
        if "portal" in n: return "faction_gate_0"
        if any(v in n for v in ("barrier","post")): return "faction_barrier"
        if any(v in n for v in ("skybeam","nebula","firework")): return "faction_lamp"
        if any(v in n for v in ("chimney","windpump","weathercock")): return "faction_tree"
        return "faction_crate"

    def local_libraries(self, scene):
        replacements=[]
        for name in sorted({n.get("name") for n in scene.findall("library")}):
            original=ASSETS/"library"/name
            output=self.out/"library"/name
            output.mkdir(parents=True,exist_ok=True)
            if (original/"materials.xml").exists():
                shutil.copy2(original/"materials.xml",output/"materials.xml")
            root=ET.parse(original/"node.xml").getroot()
            new=ET.Element("scene")
            collisions=[]
            visual_id="faction-visual"
            for light in root.findall("light"):
                light=copy.deepcopy(light)
                light.set("color"," ".join(str(int(self.t["glow"][i:i+2],16)) for i in (1,3,5)))
                new.append(light)
            model_name=self.library_style(name)
            target_bounds=None
            for child in root.findall("object"):
                mesh_name=child.get("model")
                if not mesh_name and child.get("lod_group"):
                    group=root.find(f'./lod/group[@name="{child.get("lod_group")}"]')
                    if group is not None: mesh_name=group[0].get("model")
                if not mesh_name: continue
                source=original/mesh_name
                if not source.exists():
                    source=ASSETS/"models"/mesh_name
                if not source.exists(): continue
                if child.get("interaction","static") not in ("ghost","none"):
                    collider=copy.deepcopy(child)
                    collider.attrib.pop("lod_instance",None)
                    collider.attrib.pop("lod_group",None)
                    collider.set("model",mesh_name)
                    # Preserve exact mesh, shape, transform, curves and parameters.
                    # 'physicsonly' hides the mesh; it still creates its static body.
                    collider.set("interaction","physicsonly")
                    new.append(collider)
                    shutil.copy2(source,output/mesh_name)
                    collisions.append({"model":mesh_name,"sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"original":child.attrib})
                elif target_bounds is None:
                    target_bounds=bounds(source)
                    visual_id=child.get("id",visual_id)
            # Libraries containing only effects still receive visible faction art.
            target_bounds=target_bounds or (-.4,0,-.4,.4,2,.4)
            source_bounds=bounds(self.out/(model_name+".spm"))
            scale=[max(.08,min(4,(target_bounds[i+3]-target_bounds[i])/max(.01,source_bounds[i+3]-source_bounds[i]))) for i in range(3)]
            # Keep small undergrowth small, but don't spread a huge torch across a cloud's bounding box.
            if model_name in ("faction_groundprop","faction_lamp"): scale=[min(v,2) for v in scale]
            xyz=[(target_bounds[i]+target_bounds[i+3])/2-scale[i]*(source_bounds[i]+source_bounds[i+3])/2 for i in range(3)]
            if model_name=="faction_gate_0":
                # Match the original portal opening instead of shrinking the sign.
                scale=[max(.6,scale[0]),max(.6,scale[1]),max(.6,scale[2])]
                xyz=[0,0,0]
            ET.SubElement(new,"object",id=visual_id,type="animation",model=model_name+".spm",
                xyz=" ".join(f"{v:.4f}" for v in xyz),hpr="0 0 0",scale=" ".join(f"{v:.4f}" for v in scale),
                interaction="ghost",**{"skeletal-animation":"false"})
            shutil.copy2(self.out/(model_name+".spm"),output/(model_name+".spm"))
            shutil.copy2(self.out/self.image.name,output/self.image.name)
            if (original/"licenses.txt").exists(): shutil.copy2(original/"licenses.txt",output/"licenses.txt")
            self.restyle_textures(output)
            self.preserve_materials(output)
            write_xml(new,output/"node.xml")
            replacements.append({"library":name,"model":model_name,"visual_id":visual_id,"instances":sum(n.get("name")==name for n in scene.findall("library")),"collisions":collisions})
        return replacements

    def dress_course(self):
        root=ET.parse(self.out/"scene.xml").getroot()
        self.quads=[]
        for node in ET.parse(self.out/"quads.xml").getroot().findall("quad"):
            points=[]
            for i in range(4):
                raw=node.get("p"+str(i))
                points.append(self.quads[int(raw.split(":")[0])][int(raw.split(":")[1])] if ":" in raw else tuple(map(float,raw.split())))
            self.quads.append(points)
        self.root=root
        for i in range(4):
            index=int(i*len(self.quads)/4)
            p,right,heading,width=self.basis(index)
            # Gate opening scales to the native road width (and its own base stays clear).
            scale=max(1,(width+3)/16)
            self.place("faction_gate_"+str(i),p,heading,scale,"gate")
        for index in range(0,len(self.quads),3):
            p,right,heading,width=self.basis(index)
            for side in (-1,1):
                slot=self.safe_side(index,side,width/2+3,.9)
                if slot: self.place("faction_barrier",slot,heading+90,1,"barrier")
                if index%6==0:
                    slot=self.safe_side(index,side,width/2+5,1.3)
                    if slot: self.place("faction_banner",slot,heading,1,"banner")
                if index%9==0:
                    slot=self.safe_side(index,side,width/2+8,1.2)
                    if slot: self.place("faction_tree",slot,heading,1,"vegetation")
                if index%12==0:
                    slot=self.safe_side(index,side,width/2+4,1.2)
                    if slot: self.place("faction_lamp",slot,heading,1,"lamp")
        for index in range(2,len(self.quads),9):
            p,right,heading,width=self.basis(index)
            for side in (-1,1):
                slot=self.safe_side(index,side,width/2+4,1.2)
                if slot:
                    self.place("faction_crate",slot,heading+20,1,"supply")
                    break
        # Broad silhouettes and distant ruins anchor each quarter of the lap.
        for category,model,radius,distance,step in (("landmark","faction_landmark",10,27,4),
                ("bunker","faction_bunker",5,17,5),("ruin","faction_ruin",7,32,7),
                ("wreck","faction_wreck",4,16,6)):
            count=0
            for index in range(1,len(self.quads),max(1,len(self.quads)//step)):
                for side in (-1,1):
                    slot=self.safe_side(index,side,distance,radius)
                    if slot:
                        self.place(model,slot,self.basis(index)[2]+side*20,1,category)
                        count+=1
                        break
            if not count: raise RuntimeError(f"No safe {category} slot on {self.id}")
        replacements=self.local_libraries(root)
        t=self.t
        rgb=lambda h:" ".join(str(int(h[i:i+2],16)) for i in (1,3,5))
        sun=root.find("sun")
        if sun is not None:
            sun.set("fog","true");sun.set("fog-color",rgb(t["sky"]))
            sun.set("fog-max","0.55");sun.set("fog-start","65");sun.set("fog-end","420")
            sun.set("sun-diffuse","205 197 180");sun.set("ambient","125 132 139")
        sky=root.find("sky-color")
        if sky is None: sky=ET.SubElement(root,"sky-color")
        sky.set("rgb",rgb(t["sky"]))
        skybox=root.find("sky-box")
        if skybox is not None:
            skybox.set("texture"," ".join(["faction_sky.jpg"]*6))
            skybox.set("sh-texture"," ".join(["faction_ambient.jpg"]*6))
        shutil.copy2(self.rasters["sky"][1],self.out/"faction_sky.jpg")
        shutil.copy2(self.rasters["ambient"][1],self.out/"faction_ambient.jpg")
        for weather in list(root.findall("weather"))+list(root.findall("lightshaft")):
            root.remove(weather)
        for light in root.findall("light"):
            light.set("color",rgb(t["glow"]))
        write_xml(root,self.out/"scene.xml")
        return replacements

    def basis(self,index):
        q=[Vector(v) for v in self.quads[index]]
        center=sum(q,Vector())/4
        direction=(q[2]+q[3]-q[0]-q[1])/2
        heading=math.degrees(math.atan2(direction.x,direction.z))
        right=Vector((math.cos(math.radians(heading)),0,-math.sin(math.radians(heading))))
        width=max((q[0]-q[1]).length,(q[2]-q[3]).length)
        return center,right,heading,width

    def safe_side(self,index,side,distance,radius):
        center,right,heading,width=self.basis(index)
        p=center+side*distance*right
        for q in self.quads:
            a=(Vector(q[0])+Vector(q[1]))/2
            b=(Vector(q[2])+Vector(q[3]))/2
            if abs((a.y+b.y)/2-p.y)>6: continue
            a.y=b.y=p.y
            d=b-a
            t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,.01)))
            half=max((Vector(q[0])-Vector(q[1])).length,(Vector(q[2])-Vector(q[3])).length)/2
            if (p-a-t*d).length<half+radius+1: return None
        return p

    def place(self,model,p,heading=0,scale=1,category="scenery"):
        ET.SubElement(self.root,"object",id=f"faction-{len(self.placements):04}",type="animation",model=model+".spm",
            xyz=" ".join(f"{v:.3f}" for v in p),hpr=f"0 {heading:.3f} 0",scale=" ".join([f"{scale:.4f}"]*3),
            interaction="ghost",**{"skeletal-animation":"false"})
        self.placements.append(dict(model=model,category=category,position=list(p),heading=heading,scale=scale))

    def build(self):
        self.make_props()
        self.make_textures()
        refs=[]
        root=ET.parse(self.base/"scene.xml").getroot()
        for node in root.findall("sky-box"):
            for attr in ("texture","sh-texture"): refs.extend(node.get(attr,"").split())
        for mat in ET.parse(self.base/"materials.xml").getroot():
            for key in ("name","normal-map","tex-layer-2","mask"):
                if mat.get(key): refs.append(mat.get(key))
        self.restyle_textures(self.out,refs)
        replacements=self.dress_course()
        track=ET.parse(self.out/"track.xml").getroot()
        original_designer=track.get("designer")
        track.set("name",self.t["name"])
        track.set("designer",f"sthuizen; based on {self.t['base']} by {original_designer}")
        track.set("groups","standard warhammer")
        track.set("default-number-of-laps","3")
        if (CODE/"data/warhammer/music"/("wh_"+self.id+".music")).exists():
            track.set("music","wh_"+self.id+".music")
        track.set("screenshot","faction-cover.jpg")
        write_xml(track,self.out/"track.xml")
        cover=CODE/"mods/previews"/(self.id+"-cover.jpg")
        shutil.copy2(cover if cover.exists() else self.base/ET.parse(self.base/"track.xml").getroot().get("screenshot"),self.out/"faction-cover.jpg")
        self.preserve_materials(self.out)
        apply_raceway(self.id, self.source, self.out, self.changed_textures)
        shutil.copy2(ASSETS/"textures/licenses.txt",self.out/"SHARED-TEXTURES-LICENSES.txt")
        shutil.copy2(ASSETS/"textures/License.txt",self.out/"SHARED-TEXTURES-LEGACY-LICENSE.txt")
        hashes={name:hashlib.sha256((self.base/name).read_bytes()).hexdigest() for name in (root.find("track").get("model"),"quads.xml","graph.xml")}
        manifest=dict(id=self.id,theme=self.t,upstream_svn_revision=18627,route_hashes=hashes,
            placements=self.placements,library_replacements=replacements,textures=self.changed_textures,
            note="Original course meshes, route, checks, pickups, hazards and library instance transforms retained. Original library collision meshes preserved as hidden static bodies. All new visual dressing is non-colliding.")
        (self.out/"faction-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
        license_name=next(p.name for p in self.base.iterdir() if p.name.lower() in ("license.txt","licenses.txt"))
        (self.out/"MOD-CREDITS.txt").write_text(f"{self.t['name']} is a modified {self.t['base']} track for SuperTuxKart.\nOriginal track by {original_designer}.\nUpstream: https://svn.code.sf.net/p/supertuxkart/code/stk-assets/tracks/{self.t['base']}\nOriginal assets retain their respective licenses: see preserved {license_name} and library/*/licenses.txt.\nNew procedural scenery, SVG textures and scene dressing by sthuizen's kart mod: CC-BY-SA 4.0.\nhttps://creativecommons.org/licenses/by-sa/4.0/\nWarhammer and its factions are Games Workshop properties. Unofficial fan project.\n")
        # Editable collection library, laid out separately from the original course.
        for i,(name,objects) in enumerate(self.models.items()):
            for obj in objects: obj.location+=Vector(((i%4)*28,(i//4)*28,0))
        self.image.pack()
        bpy.ops.wm.save_as_mainfile(filepath=str(CODE/"mods/source"/(self.id+".blend")))
        # Only vector sources need versioning, not duplicate intermediate rasters.
        for png,jpg in self.rasters.values(): png.unlink();jpg.unlink()
        print(f"FACTION TRACK READY {self.id}: {len(self.placements)} new placements, {sum(n['instances'] for n in replacements)} restyled library props, {len(self.changed_textures)} textures",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",choices=TRACKS)
    args,_=parser.parse_known_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    for track_id,theme in TRACKS.items():
        if not args.only or args.only==track_id: Builder(track_id,theme).build()
