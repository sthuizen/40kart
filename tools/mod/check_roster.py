"""Validate the new racers and, optionally, their live voice/audio audits.

Pass --live after running the selected OpenAL wave-backend audits.
"""
from pathlib import Path
import argparse
import array
import json
import math
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

CODE=Path(__file__).resolve().parents[2]
WORK=CODE.parent
KARTS=("ork_scrapbuggy","eldar_gravbike","necron_skimmer","chaos_minidozer","tau_monowheel","guard_scoutwalker","sister_sidecar")
parser=argparse.ArgumentParser()
parser.add_argument("--only",choices=KARTS)
parser.add_argument("--expansion",action="store_true")
parser.add_argument("--live",action="store_true")
args=parser.parse_args()
selected=([args.only] if args.only else KARTS[3:] if args.expansion else KARTS)
# The engine truncates these dimensions to millimetres for driving physics.
BODY_MM = {
    "chaos_minidozer": (582, 951, 525),
    "eldar_gravbike": (536, 872, 617),
    "guard_scoutwalker": (536, 827, 430),
    "necron_skimmer": (485, 841, 480),
    "ork_scrapbuggy": (582, 835, 533),
    "sister_sidecar": (582, 876, 475),
    "tau_monowheel": (582, 869, 450),
}
total=0
for name in selected:
    out=CODE/"data/karts"/name
    kart=ET.parse(out/"kart.xml").getroot()
    assert "warhammer" in kart.get("groups").split()
    model=(out/kart.get("model-file")).read_bytes()
    assert model[:2]==b"SP" and model[2]&7==1,"Missing animated driver rig"
    bounds=struct.unpack_from("<6f",model,4)
    assert .85<bounds[4]<1.0,(name,"Roster height",bounds)
    assert bounds[3]-bounds[0]<.65,(name,"Roster width",bounds)
    dimensions = tuple(int((bounds[i+3]-bounds[i])*1000) for i in range(3))
    assert dimensions == BODY_MM[name], (name, "body dimensions", dimensions)
    material = ET.parse(out/"materials.xml").getroot().find("material")
    for field, size in (("name", 1024), ("normal-map", 512), ("gloss-map", 512)):
        texture = out/material.attrib[field]
        assert struct.unpack_from(">II", texture.read_bytes(), 16) == (size, size), texture
    for mesh in out.glob("*.spm"):
        data = mesh.read_bytes()
        assert data[3] & 4, (mesh, "missing tangents")
        assert material.attrib["name"].encode() in data, (mesh, "wrong texture")
    for icon in ("icon.png","minimap.png"):
        data=(out/icon).read_bytes()
        assert struct.unpack_from(">II",data,16)==(128,128) and data[25]==6
    assert (out/"icon.png").read_bytes()==(out/"minimap.png").read_bytes()
    wheels=list(kart.find("wheels"))
    assert {w.tag for w in wheels}=={"front-left","front-right","rear-left","rear-right"}
    for wheel in wheels:
        if wheel.get("model"):
            b=struct.unpack_from("<6f",(out/wheel.get("model")).read_bytes(),4)
            assert abs((b[4]-b[1])/2-float(wheel.get("position").split()[1]))<.01
    visible={"ork_scrapbuggy":4,"tau_monowheel":1,"sister_sidecar":3}.get(name,0)
    assert sum(bool(w.get("model")) for w in wheels)==visible
    motion=kart.find("speed-weighted-objects")
    if name in ("chaos_minidozer","guard_scoutwalker"):
        assert motion is not None and len(motion)==1
        for obj in motion:
            assert (out/obj.get("model")).read_bytes()[2]&7==1,"Vehicle mechanism lost its animation"
            assert float(obj.get("speed-factor"))>0 and obj.get("bone")=="Chassis"
    assert kart.find("animations").get("end-jump")=="230"
    manifest=json.loads((out/"voice-sources.json").read_text())
    voices=ET.parse(out/"voices.xml").getroot()
    assert len(voices)==23
    source_by_file={s["file"]:s for s in manifest["sources"]}
    assert len({s["source_sha256"] for s in manifest["sources"]})==len(source_by_file),"Duplicated source recordings"
    for bank in voices:
        assert len(bank)>=2 and len({clip.get("file") for clip in bank})==len(bank)
        for clip in bank:
            assert clip.get("file") in source_by_file
            assert (out/clip.get("file")).is_file()
    for source in manifest["sources"]:
        stream=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(out/source["file"]) ]))["streams"][0]
        assert stream["codec_name"]=="vorbis" and stream["channels"]==1 and stream["sample_rate"]=="44100"
        assert .15<source["duration_seconds"]<14
    total+=len(source_by_file)
    print(f"PASS {name}: height {bounds[4]:.3f}, animated rig, matching HUD portrait, four contacts; {len(source_by_file)} clips / 23 banks")
    if "--live" in sys.argv:
        raw=(WORK/"logs"/(name+"-voice-audit.log")).read_text()
        text=re.sub(r"\x1b\[[0-9;]*m","",raw)
        assert "audio 1" in text
        errors=[line for line in text.splitlines() if re.search(r"\[(?:error|fatal)\s*\]",line)]
        # Two installed upstream effects are stereo despite being registered
        # as positional. They are unrelated to the mono faction voice banks.
        errors=[line for line in errors if not ("Positional audio is not supported with stereo files" in line and
                    any("/stk-assets/sfx/"+filename in line for filename in ("WilhelmScream.ogg","car_revup.ogg")))]
        # Earlier minimal test profiles omitted these unrelated map groups;
        # the game used defaults and saved them. The audit runner now adds them.
        empty_maps=("server-bookmarks","server-bookmarks-order","address-history",
                    "ipv4-stun-servers","ipv6-stun-servers","num-karts-per-gamemode")
        errors=[line for line in errors if not any(line.endswith("User Config: Couldn't find parameter group "+group) for group in empty_maps)]
        assert not errors,(name,"Game errors",errors)
        assert "Missing voice clip" not in text
        sections=re.split(r"VoiceAudit: Step (\d+)[^\n]*\n",text)
        steps={int(sections[i]):sections[i+1] for i in range(1,len(sections),2)}
        assert len(steps)==17,(name,"Incomplete live audit",list(steps))
        if name=="eldar_gravbike":
            assert "Vorbis EOF after 396254 of 396900 bytes" in text,"Short-tail regression path was not exercised"
        def events(step):
            return re.findall(r"KartVoice: "+name+r" (\w+): [^\n]*/([^/\n]+\.ogg)",steps[step])
        clips=manifest["banks"]["shoot"]
        for step in (0,1,2):
            assert events(step)==[("shoot",clips[step]+".ogg")],(name,step,events(step))
        for step,event in ((3,"shield"),(4,"bowling"),(5,"cake"),(6,"rubberball"),(7,"swatter"),(8,"switch"),(14,"win"),(15,"lose")):
            assert event in [x[0] for x in events(step)],(name,step,event,events(step))
        # Course hazards can cause damage early and temporarily block a
        # duplicate scripted hit via the game's animation/cooldown rules.
        # Require audible damage responses across the complete live run.
        played={event for step in steps for event,_ in events(step)}
        assert {"explode","plunger","squash","attach"}<=played,(name,"Missing damage responses",played)
        assert [x[0] for x in events(16)][:3]==["shoot","explode","win"]
        assert [x[0] for x in events(14)]==["win"]
        pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(WORK/".local"/(name+"-voice-audit.wav")),"-ac","1","-f","f32le","-"])
        samples=array.array("f");samples.frombytes(pcm)
        assert samples
        rms=math.sqrt(sum(v*v for v in samples)/len(samples))
        peak=max(abs(v) for v in samples)
        assert rms>.004 and .02<peak<.95,(name,"Audio inaudible or clipping",rms,peak)
        cfg=ET.parse(WORK/".local"/("voice-"+name)/"supertuxkart/config-0.10/config.xml").getroot().find("Audio")
        assert float(cfg.get("sfx_volume"))==0 and float(cfg.get("voice_volume"))==.8
        print(f"PASS {name}: real ability/hit/result hooks, rotating attacks, cooldown and priority; audible OpenAL output with effects muted (RMS {rms:.4f}, peak {peak:.3f})")
assert total>=8*len(selected)
print(f"PASS: {len(selected)} faction racers; {total} distinct faction recordings")
