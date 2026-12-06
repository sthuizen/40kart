"""Add distinct win/lose performances to the existing editable faction rigs."""
from pathlib import Path
import json
import math
import runpy
import xml.etree.ElementTree as ET
import bpy

CODE=Path(__file__).resolve().parents[2]
runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
PERFORMANCES={
 "ultramarine_trike":("Codex-approved salute","Helmet bowed over the handlebars",1.65,.1,.04,-.12),
 "ork_scrapbuggy":("Two-fist victory bounce","Angry head shake and slumped shoulders",1.9,1.8,.18,-.18),
 "eldar_gravbike":("Graceful spirit-rune salute","A dignified, disappointed head tilt",.65,.65,.06,-.08),
 "necron_skimmer":("Perfectly synchronised mechanical triumph","A malfunctioning reboot twitch",.8,.8,.015,0),
 "chaos_minidozer":("Defiant fists and a theatrical horned nod","Dramatic, lurching indignation",1.8,1.3,.15,-.22),
 "tau_monowheel":("Balanced one-arm pilot salute","Dashboard check and a rueful nod",1.25,.3,.08,-.10),
 "guard_scoutwalker":("A very proper parade-ground salute","Quietly contemplating the paperwork",1.5,0,.025,-.04),
 "sister_sidecar":("A joyful, measured two-arm blessing","A gentle bow and a moment of reflection",.85,.85,.07,-.1),
}
manifest={}
for ident,(win,lose,right,left,lean,nod) in PERFORMANCES.items():
    bpy.ops.wm.open_mainfile(filepath=str(CODE/"mods/source"/(ident+".blend")))
    scene=bpy.context.scene
    rig=next(o for o in bpy.data.objects if o.type=="ARMATURE" and "Rider" in o.pose.bones)
    def key(frame,winning,phase):
        scene.frame_set(frame)
        for b in rig.pose.bones:
            b.rotation_mode="XYZ";b.rotation_euler=(0,0,0);b.location=(0,0,0)
        amplitude=0 if phase is None else 1
        wave=0 if phase is None else math.sin(phase)
        if winning:
            rig.pose.bones["RightArm"].rotation_euler.x=amplitude*(right+.13*wave)
            rig.pose.bones["LeftArm"].rotation_euler.x=amplitude*(left-.12*wave)
            rig.pose.bones["RightForearm"].rotation_euler.z=amplitude*right*.40
            rig.pose.bones["LeftForearm"].rotation_euler.z=-amplitude*left*.40
            rig.pose.bones["Rider"].rotation_euler.z=lean*wave
            rig.pose.bones["Rider"].location.y=amplitude*(.05 if ident in ("ork_scrapbuggy","chaos_minidozer") else .02)*(1+wave)
            rig.pose.bones["Head"].rotation_euler.x=amplitude*nod
        else:
            rig.pose.bones["Head"].rotation_euler.x=amplitude*.35
            rig.pose.bones["Rider"].location.y=-amplitude*.055
            rig.pose.bones["Rider"].rotation_euler.z=wave*(.14 if ident in ("chaos_minidozer","ork_scrapbuggy") else .03)
            rig.pose.bones["Head"].rotation_euler.z=wave*(.30 if ident=="necron_skimmer" else .12)
            if ident=="tau_monowheel":rig.pose.bones["RightArm"].rotation_euler.x=amplitude*.4
            if ident=="chaos_minidozer":rig.pose.bones["LeftArm"].rotation_euler.x=amplitude*.8
        for b in rig.pose.bones:
            b.keyframe_insert(data_path="location",frame=frame)
            b.keyframe_insert(data_path="rotation_euler",frame=frame)
    for frame,phase in ((61,None),(76,0),(84,math.pi/2),(91,math.pi),(99,math.pi*1.5),(106,math.tau),(121,None)):
        key(frame,True,phase)
    for frame,phase in ((141,None),(156,0),(162,math.pi/2),(168,math.pi),(175,math.pi*1.5),(181,math.tau)):
        key(frame,False,phase)
    scene.frame_set(21)
    meshes=[o for o in bpy.data.objects if o.type=="MESH" and any(m.type=="ARMATURE" and m.object==rig for m in o.modifiers)]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in meshes:obj.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.screen.spm_export(filepath=str(CODE/"data/karts"/ident/(ident+".spm")),selection_type="selected",
        export_tangent=False,applymodifiers=False,static_mesh_frame=21)
    bpy.ops.wm.save_as_mainfile(filepath=str(CODE/"mods/source"/(ident+".blend")))
    manifest[ident]=dict(winning=win,losing=lose,meshes=len(meshes),win_frames=[60,75,105,120],lose_frames=[140,155,180])
    print("PERFORMANCE READY",ident,win,"/",lose,flush=True)
(CODE/"mods/source/ceremonies/celebrations.json").write_text(json.dumps(manifest,indent=2)+"\n")
