"""Four original faction racers with tracked, monowheel, walking and sidecar vehicles.

Uses the existing kart art/export contract; only builds these four new racers.
Tracks and walker legs have independent speed-driven animation in the game.
"""
from pathlib import Path
import argparse
import math
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import create_roster as A

box,ellipsoid,cylinder,rod,cone,plate,line=A.box,A.ellipsoid,A.cylinder,A.rod,A.cone,A.plate,A.line
NEW_IDS=("chaos_minidozer","tau_monowheel","guard_scoutwalker","sister_sidecar")

def animated_parts(objects,bones,animate,filename,speed):
    arm=bpy.data.armatures.new(filename+" skeleton")
    rig=bpy.data.objects.new(filename+" motion rig",arm)
    bpy.context.scene.collection.objects.link(rig)
    A.select([rig])
    bpy.ops.object.mode_set(mode="EDIT")
    for name,(head,tail,parent) in bones.items():
        b=arm.edit_bones.new(name);b.head=head;b.tail=tail
        if parent: b.parent=arm.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in objects:
        modifier=obj.modifiers.new("Vehicle mechanism","ARMATURE")
        modifier.object=rig
        obj.parent=rig
    for frame in range(1,26):
        bpy.context.scene.frame_set(frame)
        for b in rig.pose.bones:
            b.rotation_mode="XYZ";b.location=(0,0,0);b.rotation_euler=(0,0,0)
        animate(rig,(frame-1)*math.tau/24)
        for b in rig.pose.bones:
            b.keyframe_insert(data_path="location",frame=frame)
            b.keyframe_insert(data_path="rotation_euler",frame=frame)
    rig.scale=(A.SCALE,)*3
    bpy.context.scene.frame_set(1)
    def export(out):
        A.select(objects)
        bpy.ops.screen.spm_export(filepath=str(out/filename),selection_type="selected",applymodifiers=False,export_tangent=False,static_mesh_frame=1)
    return {"export_motion":export,"speed_objects":[{"model":filename,"speed-factor":str(speed),"strength-factor":"-1"}]}

def armoured_body(primary,trim,mask=False):
    box("Armoured hips",(0,-.12,.85),(.43,.34,.24),primary,bevel=.045)
    box("Belt",(0,-.1,.98),(.49,.38,.08),trim)
    ellipsoid("Armoured chest",(0,-.12,1.27),(.29,.23,.32),primary)
    for side in (-1,1):
        box("Chest panel",(side*.13,.095,1.31),(.23,.055,.28),trim,bevel=.025)
    A.legs(primary,"black")
    A.arms(primary,primary)

def chaos():
    box("Tiny daemon dozer hull",(0,-.01,.39),(.48,.90,.22),"red","Chassis",.06)
    box("Armoured engine deck",(0,-.28,.54),(.40,.29,.13),"dark_steel","Chassis")
    for side in (-1,1):
        ellipsoid("Track inner casing",(side*.33,0,.25),(.10,.46,.20),"black","Chassis")
        box("Chaos gold side rail",(side*.33,0,.47),(.18,.88,.045),"gold","Chassis")
        cylinder("Rear exhaust stack",(side*.18,-.42,.67),.045,.42,"steel","Chassis")
        cone("Exhaust fang",(side*.18,-.42,.93),.06,.13,"bone","Chassis")
    plate("Tiny curved dozer blade",[(-.36,.55,.17),(.36,.55,.17),(.33,.64,.45),(-.33,.64,.45)],"dark_steel","Chassis",.045)
    for x in (-.27,-.135,0,.135,.27): cone("Dozer blade tooth",(x,.65,.44),.035,.15,"bone","Chassis",(0,.3,1))
    A.controls("gold")
    armoured_body("red","dark_steel")
    for side,label in ((-1,"Left"),(1,"Right")):
        box("Huge Chaos shoulder trim",(side*.43,-.08,1.50),(.39,.38,.20),"gold",label+"Arm",.045)
        box("Crimson shoulder pad",(side*.43,-.07,1.56),(.32,.33,.16),"red",label+"Arm",.04)
        for y in (-.18,.02): cone("Pauldron spike",(side*.44,y,1.75),.045,.22,"bone",label+"Arm")
    # A raised eight-point star is readable from the front, without textures.
    for i in range(8):
        a=i*math.tau/8
        rod("Eight-point Chaos star",(0,.14,1.31),(.12*math.sin(a),.15,1.31+.12*math.cos(a)),.015,"gold")
    box("Backpack",(0,-.38,1.36),(.40,.18,.40),"black")
    for side in (-1,1): cylinder("Backpack vent",(side*.20,-.41,1.54),.075,.15,"gold")
    cylinder("Neck gorget",(0,-.08,1.57),.17,.10,"gold","Head")
    box("Chaos helmet",(0,-.08,1.80),(.36,.34,.39),"red","Head",.065)
    box("Black visor recess",(0,.105,1.85),(.31,.05,.075),"black","Head",.012)
    for side in (-1,1):
        plate("Slanted daemon eye",[(side*.025,.14,1.86),(side*.145,.13,1.885),(side*.12,.15,1.83),(side*.045,.15,1.825)],"red_light","Head")
        line("Swept helmet horn",[(side*.17,-.06,1.91),(side*.28,-.04,2.04),(side*.30,.015,2.15)],.035,"bone","Head")
    box("Respirator",(0,.14,1.70),(.19,.10,.13),"dark_steel","Head")
    for x in (-.06,0,.06): rod("Respirator grille",(x,.20,1.66),(x,.20,1.75),.01,"gold","Head")
    # Two real moving belts: separate rigid tread plates travel a closed loop.
    moving=[];bones={};phases={}
    A.bucket=moving
    for side,label in ((-1,"L"),(1,"R")):
        for i in range(12):
            a=i*math.tau/12
            p=(side*.33,.38*math.sin(a),.25+.19*math.cos(a))
            name=f"Tread.{label}.{i:02}"
            obj=box("Moving track cleat",p,(.18,.11,.045),"steel",name,.006)
            obj.rotation_euler.x=-a
            bones[name]=(p,(p[0],p[1],p[2]+.1),None)
            phases[name]=(side,a,p)
    A.bucket=A.parts
    def animate(rig,phase):
        for name,(side,a,p) in phases.items():
            y=.38*math.sin(a+phase);z=.25+.19*math.cos(a+phase)
            rig.pose.bones[name].location=(0,z-p[2],-(y-p[1]))
            rig.pose.bones[name].rotation_euler.x=-phase
    return animated_parts(moving,bones,animate,"dozer_tracks.spm",2.2)

def tau():
    ellipsoid("Tiny gyro chassis",(0,-.02,.46),(.24,.31,.15),"white","Chassis")
    box("Orange unicycle cowling",(0,.20,.53),(.30,.22,.14),"green","Chassis",.05)
    for side in (-1,1):
        rod("Gyro stabiliser arm",(side*.1,-.13,.44),(side*.34,-.26,.32),.025,"steel","Chassis")
        ellipsoid("Stabiliser disc",(side*.34,-.26,.32),(.10,.10,.035),"white","Chassis")
        ellipsoid("Blue stabiliser lens",(side*.34,-.26,.28),(.06,.06,.015),"jade","Chassis")
    A.controls("steel")
    # The sole visible wheel rotates around the normal wheel axle.
    A.bucket=A.wheels["front_left"]
    cylinder("Single broad gyro tyre",(0,0,.24),.24,.22,"black",None,(1,0,0),24)
    for side in (-1,1):
        cylinder("White gyro wheel disc",(side*.12,0,.24),.19,.025,"white",None,(1,0,0),24)
        cylinder("Orange inset wheel",(side*.138,0,.24),.135,.02,"green",None,(1,0,0))
        cylinder("Blue wheel energy hub",(side*.151,0,.24),.065,.016,"jade",None,(1,0,0))
    for i in range(20):
        a=i*math.tau/20
        obj=box("Gyro tyre tread",(0,.237*math.sin(a),.24+.237*math.cos(a)),(.21,.048,.018),"dark_steel",None,.003)
        obj.rotation_euler.x=-a
    A.bucket=A.parts
    armoured_body("green","white")
    box("Tau belt buckle",(0,.13,.98),(.10,.03,.09),"jade")
    for side,label in ((-1,"Left"),(1,"Right")):
        box("Segmented Tau shoulder",(side*.39,-.08,1.48),(.28,.32,.24),"white",label+"Arm",.055)
        box("Shoulder orange panel",(side*.40,.09,1.48),(.22,.04,.17),"green",label+"Arm")
    box("Compact power pack",(0,-.37,1.29),(.34,.18,.37),"white")
    for side in (-1,1): cylinder("Power pack nozzle",(side*.14,-.48,1.18),.055,.10,"dark_steel",axis=(0,1,0))
    rod("Neck",(0,-.10,1.50),(0,-.10,1.68),.10,"black","Head")
    box("Angular Tau helmet",(0,-.08,1.81),(.34,.37,.38),"white","Head",.065)
    box("Orange forehead armour",(0,.115,1.92),(.29,.05,.11),"green","Head")
    box("Deep horizontal visor",(0,.135,1.82),(.28,.05,.08),"black","Head",.016)
    ellipsoid("Single blue targeting lens",(-.07,.17,1.82),(.055,.018,.033),"jade","Head")
    box("Helmet cheek plate",(0,.12,1.70),(.25,.09,.12),"green","Head")
    line("Asymmetric comms antenna",[(.17,-.17,1.83),(.23,-.20,2.03),(.23,-.19,2.10)],.016,"dark_steel","Head")
    ellipsoid("Antenna sensor",(.23,-.19,2.10),(.027,.027,.027),"jade","Head")
    return {"wheel_centers":{"front_left":(0,0,.24),"front_right":(0,0,.24),"rear_left":(-.2,-.27,.15),"rear_right":(.2,-.27,.15)}}

def guard():
    box("Tiny scout walker cabin",(0,0,.61),(.45,.44,.24),"green","Chassis",.045)
    box("Front scout armour",(0,.25,.60),(.37,.07,.25),"dark_steel","Chassis")
    box("Amber headlamp",(0,.295,.64),(.17,.025,.055),"gold","Chassis")
    for side in (-1,1):
        cylinder("Walker hip pivot",(side*.25,-.02,.51),.10,.10,"steel","Chassis",(1,0,0))
        box("Tiny tool locker",(side*.27,-.17,.69),(.13,.20,.20),"green","Chassis")
    line("Mini aerial",[(-.21,-.20,.69),(-.24,-.25,1.07)],.01,"black","Chassis")
    A.controls("steel")
    box("Commissar hips",(0,-.10,.87),(.39,.31,.23),"black",bevel=.04)
    ellipsoid("Dark greatcoat torso",(0,-.12,1.25),(.27,.20,.33),"black")
    for side in (-1,1):
        plate("Red coat lapel",[(side*.04,.10,1.49),(side*.21,.09,1.48),(side*.1,.12,1.13)],"red",thickness=.016)
        plate("Split greatcoat tail",[(side*.04,-.29,1.1),(side*.24,-.25,1.1),(side*.32,-.46,.59),(side*.05,-.48,.57)],"black",thickness=.028)
    A.legs("black","leather",True)
    A.arms("black","black",True)
    box("Gold officers belt",(0,-.10,.99),(.43,.34,.065),"gold")
    for z in (1.13,1.25,1.37): ellipsoid("Greatcoat brass button",(0,.10,z),(.018,.014,.018),"gold")
    for side,label in ((-1,"Left"),(1,"Right")):
        box("Gold epaulette",(side*.39,-.09,1.51),(.24,.27,.06),"gold",label+"Arm")
        for i in (-1,0,1): rod("Epaulette braid",(side*.43+i*.035,-.08,1.48),(side*.43+i*.035,-.08,1.39),.01,"gold",label+"Arm")
    rod("Officer neck",(0,-.1,1.49),(0,-.1,1.64),.09,"green_light","Head")
    ellipsoid("Human face",(0,-.075,1.77),(.17,.15,.21),"green_light","Head")
    ellipsoid("Nose",(0,.083,1.76),(.036,.05,.055),"green_light","Head")
    for side in (-1,1):
        ellipsoid("Stern eye",(side*.066,.054,1.82),(.025,.017,.014),"black","Head")
        rod("Stern eyebrow",(side*.035,.075,1.85),(side*.10,.065,1.86),.013,"leather","Head")
    box("Short moustache",(0,.092,1.70),(.12,.018,.025),"leather","Head",.005)
    ellipsoid("Huge peaked officers cap",(0,-.10,1.97),(.24,.22,.09),"black","Head")
    cylinder("Red cap band",(0,-.08,1.925),.19,.07,"red","Head",vertices=16)
    ellipsoid("Officers peaked visor",(0,.12,1.925),(.20,.15,.025),"black","Head")
    ellipsoid("Gold cap badge",(0,.12,1.99),(.04,.02,.045),"gold","Head")
    # A genuine alternating gait, independent of the driver's steering rig.
    moving=[];bones={}
    A.bucket=moving
    for side,label in ((-1,"L"),(1,"R")):
        hip=(side*.25,-.02,.52);knee=(side*.29,.11,.29);ankle=(side*.29,-.04,.10)
        upper="WalkerUpper."+label;lower="WalkerLower."+label
        rod("Walker upper piston",hip,knee,.055,"steel",upper)
        box("Olive thigh guard",(side*.29,.07,.40),(.14,.17,.22),"green",upper)
        ellipsoid("Walker knee joint",knee,(.085,.085,.075),"dark_steel",lower)
        rod("Walker lower piston",knee,ankle,.045,"steel",lower)
        box("Broad walking foot",(side*.29,.04,.075),(.21,.34,.10),"dark_steel",lower,.02)
        for i in (-1,0,1): box("Walking toe",(side*.29+i*.06,.22,.075),(.045,.11,.07),"steel",lower,.01)
        bones[upper]=(hip,knee,None);bones[lower]=(knee,ankle,upper)
    A.bucket=A.parts
    def animate(rig,phase):
        for sign,label in ((1,"L"),(-1,"R")):
            swing=math.sin(phase)*sign
            rig.pose.bones["WalkerUpper."+label].rotation_euler.x=swing*.40
            rig.pose.bones["WalkerLower."+label].rotation_euler.x=max(0,-swing)*.55
    return animated_parts(moving,bones,animate,"walker_gait.spm",2.8)

def sister():
    box("Tiny scooter footboard",(0,.02,.31),(.28,.88,.12),"white","Chassis",.045)
    ellipsoid("Black scooter nose",(0,.34,.48),(.19,.21,.25),"black","Chassis")
    plate("Red scooter racing flash",[(-.08,.52,.36),(.08,.52,.36),(.04,.54,.65),(-.04,.54,.65)],"red","Chassis")
    box("Gold front bumper",(0,.56,.35),(.32,.045,.06),"gold","Chassis")
    rod("Sidecar mounting strut",(0,-.18,.33),(.49,-.18,.33),.035,"steel","Chassis")
    box("Pocket cathedral sidecar",(.46,-.18,.46),(.30,.44,.25),"black","Chassis",.04)
    for x in (.32,.60): box("Sidecar flying buttress",(x,-.18,.61),(.045,.48,.20),"gold","Chassis")
    box("Reliquary red roof",(.46,-.18,.68),(.31,.46,.08),"red","Chassis")
    for y in (-.34,-.02):
        cone("Tiny cathedral spire",(.46,y,.86),.055,.28,"gold","Chassis")
        rod("Spire cross",(.42,y,.97),(.50,y,.97),.01,"gold","Chassis")
    for y in (-.29,-.10): box("Sidecar stained glass",(.62,y,.51),(.014,.10,.13),"jade","Chassis",.008)
    A.controls("gold")
    # Three visible wheels: tandem scooter wheels plus one on the sidecar.
    centers={"front_left":(0,.38,.20),"front_right":(0,.38,.20),"rear_left":(0,-.35,.20),"rear_right":(.47,-.20,.20)}
    for name in ("front_left","rear_left","rear_right"):
        A.bucket=A.wheels[name]
        p=centers[name]
        cylinder("Scooter tyre",p,.20,.12,"black",None,(1,0,0),20)
        for side in (-1,1):
            cylinder("Polished sidecar hub",(p[0]+side*.067,p[1],p[2]),.14,.018,"gold",None,(1,0,0))
            cylinder("Red enamel hub",(p[0]+side*.08,p[1],p[2]),.085,.015,"red",None,(1,0,0))
    A.bucket=A.parts
    armoured_body("black","white")
    for side,label in ((-1,"Left"),(1,"Right")):
        ellipsoid("Sister gold shoulder trim",(side*.39,-.09,1.48),(.18,.19,.14),"gold",label+"Arm")
        ellipsoid("Sister black shoulder pad",(side*.39,-.08,1.52),(.15,.16,.12),"black",label+"Arm")
        plate("Red tabard tail",[(side*.02,-.30,1.05),(side*.19,-.30,1.05),(side*.25,-.44,.53),(side*.04,-.45,.54)],"red",thickness=.025)
    rod("Gorget",(0,-.09,1.48),(0,-.09,1.62),.115,"white","Head")
    ellipsoid("Canoness face",(0,-.06,1.79),(.17,.15,.21),"green_light","Head")
    ellipsoid("White bob hair cap",(0,-.11,1.92),(.205,.17,.13),"white","Head")
    for side in (-1,1):
        ellipsoid("White bob hair side",(side*.16,-.12,1.78),(.065,.14,.19),"white","Head")
        ellipsoid("Canoness eye",(side*.066,.06,1.82),(.025,.018,.014),"black","Head")
        rod("Fine brow",(side*.04,.075,1.86),(side*.10,.062,1.85),.01,"leather","Head")
    ellipsoid("Canoness nose",(0,.085,1.77),(.03,.037,.05),"green_light","Head")
    box("Red lips",(0,.095,1.70),(.065,.015,.016),"red","Head",.004)
    line("Gold halo",[(-.22,-.22,1.78),(-.25,-.23,1.99),(0,-.25,2.12),(.25,-.23,1.99),(.22,-.22,1.78)],.022,"gold","Head")
    # Raised fleur-de-lis and a parchment seal, rather than a Marine helmet.
    line("Fleur-de-lis stem",[(0,.15,1.13),(0,.15,1.43)],.016,"gold")
    for side in (-1,1): line("Fleur-de-lis petal",[(0,.15,1.30),(side*.095,.15,1.40),(side*.07,.15,1.24),(0,.15,1.28)],.014,"gold")
    plate("Purity parchment",[(.17,.13,1.35),(.23,.13,1.35),(.24,.14,1.16),(.18,.14,1.18)],"bone")
    cylinder("Purity wax",(.20,.15,1.35),.036,.018,"red",axis=(0,1,0))
    return {"wheel_centers":centers,"camera_front":(1.7,2.6,1.5),"camera_rear":(-1.7,-2.6,1.5)}

PORTRAITS={
"chaos_minidozer":'''<path fill="#821c26" d="M36 53q0-32 44-32t44 32v56l-22 33H58l-22-33z"/><path fill="#e2d0a0" d="M39 52 18 17l5 53 22 15m76-33 21-35-5 53-22 15"/><path fill="#b53735" d="M43 52q2-23 37-23t37 23v19H43z"/><path fill="#181d23" d="m40 77 40 8 40-8-5 22-35 12-35-12z"/><path fill="#ff7957" d="m47 83 25 7-5 9-21-6zm41 7 25-7 1 10-21 6z"/><path fill="#33434a" d="M63 109h34v35H63z"/><path d="M70 115v23m10-23v23m10-23v23" stroke="#d4ad56"/><path fill="#c9a44e" d="m80 31 8 15-8 15-8-15z"/>''',
"tau_monowheel":'''<path fill="#e5dec8" d="M36 47q0-22 44-22t44 22v69l-25 28H61l-25-28z"/><path fill="#d5802d" d="M40 46h80v24H40z"/><path fill="#152a35" d="M41 78h78v25H41z"/><path fill="#64cef2" d="M48 83h27v14H48z"/><path fill="#ba6528" d="M50 111h60v24H50z"/><path fill="#283a43" d="M120 67V17h12v50"/><circle cx="126" cy="17" r="7" fill="#69d5f0"/><path d="M80 30v31" stroke="#8b4e22"/><path fill="#79959a" d="M31 74h9v34h-9m89-34h9v34h-9"/>''',
"guard_scoutwalker":'''<path fill="#d5a77c" d="M45 69h70v46l-20 28H65l-20-28z"/><path fill="#20262a" d="M28 51q0-30 52-30t52 30v18H28z"/><path fill="#a82c30" d="M34 55h92v15H34z"/><path fill="#151e24" d="M31 69q49 24 98 0l-6 18q-43 18-86 0z"/><path fill="#cbaa5d" d="m80 30 13 13-13 13-13-13z"/><path d="m54 97 18 2m16 0 18-2" stroke="#302a28"/><path fill="#49352b" d="M66 121q14-10 28 0v5H66z"/><path d="M79 101v13h9" stroke="#a47756"/><path d="M74 135h14" stroke="#704431"/>''',
"sister_sidecar":'''<path fill="#e4b190" d="M44 48q36-26 72 0v57l-19 33H63l-19-33z"/><path fill="#e7e5d6" d="M31 64q0-45 49-45t49 45v67h-21V62q-27-17-56 0v69H31z"/><path fill="#faf4dd" d="M40 52q40-34 80 0l-12 11q-28-11-56 0z"/><path d="m54 84 17-2m18 0 17 2" stroke="#30272b"/><path d="m80 91-6 17h11" stroke="#b67a61"/><path d="M69 119q11 5 22 0" stroke="#a62c37"/><path d="M20 77V27L80 7l60 20v50" fill="none" stroke="#bea057"/><path fill="#d3ac51" d="m80 24 7 12-7 12-7-12z"/>''',
}
CONFIGS=[("chaos_minidozer","Chaos Lord","heavy","red",chaos),
         ("tau_monowheel","Tau Commander","light","green",tau),
         ("guard_scoutwalker","Guard Commissar","medium","green",guard),
         ("sister_sidecar","Sister Canoness","medium","red",sister)]

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",choices=NEW_IDS)
    args,_=parser.parse_known_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    base=dict(A.COLORS)
    A.PORTRAITS.update(PORTRAITS)
    for config in CONFIGS:
        if args.only and config[0]!=args.only: continue
        A.COLORS=dict(base)
        if config[0]=="tau_monowheel": A.COLORS.update(green=(.77,.34,.10),green_light=(.96,.64,.21),jade=(.12,.65,.90))
        if config[0]=="guard_scoutwalker": A.COLORS.update(green=(.21,.28,.12),green_light=(.75,.52,.34))
        if config[0]=="sister_sidecar": A.COLORS.update(green=(.68,.40,.28),green_light=(.86,.63,.47))
        A.build(*config)
