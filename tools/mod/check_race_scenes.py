"""Check marshal/stage/vehicle/finish assets, with opt-in native mixer captures."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from create_race_audio import ENGINES, CUES, SOURCE, MUSIC
from setup_music_tools import CODE

WORK=CODE.parent


def decode(path):
    raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-f","f32le","-"])
    return np.frombuffer(raw,dtype="<f4")


def assets():
    manifest=json.loads((SOURCE/"manifest.json").read_text())
    hashes=[]
    for ident in ENGINES:
        kart=ET.parse(CODE/"data/karts"/ident/"kart.xml").getroot()
        sounds=kart.find("sounds")
        assert sounds.get("engine")=="custom" and sounds.get("file")=="engine.ogg"
        assert sounds.find("skid").get("name")=="skid.ogg"
        for filename in ("engine.ogg","skid.ogg"):
            path=CODE/"data/karts"/ident/filename
            probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(path)]))["streams"][0]
            assert probe["channels"]==1 and probe["sample_rate"]=="44100"
            audio=decode(path)
            assert len(audio)==4*44100 and np.isfinite(audio).all()
            assert .10<float(np.sqrt(np.mean(audio**2)))<.19 and np.max(np.abs(audio))<.85
            assert abs(float(audio[0]-audio[-1]))<.07,(ident,filename,"loop seam")
            hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
    assert len(set(hashes))==16
    for key in CUES:
        cue=manifest["cues"][key]
        assert (CODE/cue["midi"]).read_bytes()[:4]==b"MThd"
        descriptor=ET.parse(MUSIC/cue["descriptor"]).getroot()
        assert descriptor.get("file")==cue["audio"]
        assert hashlib.sha256((MUSIC/cue["audio"]).read_bytes()).hexdigest()==cue["sha256"]
        audio=decode(MUSIC/cue["audio"])
        assert .065<float(np.sqrt(np.mean(audio**2)))<.15 and np.max(np.abs(audio))<.8
    referee=ET.parse(CODE/"data/warhammer/models/referee.xml").getroot()
    model=(CODE/"data/warhammer/models"/referee.get("model")).read_bytes()
    assert model[:2]==b"SP" and model[2]&7==1
    assert referee.get("first-rescue-frame")=="60" and referee.get("last-rescue-frame")=="120"
    assert b"traffic_light.png" in model
    atlas=Image.open(CODE/"data/warhammer/models/traffic_light.png")
    assert atlas.size==(512,768)
    # The native positive V shifts wrap bottom READY -> top SET -> middle GO.
    assert [atlas.getpixel((10,y)) for y in (128,384,640)]==[(239,196,92),(114,223,137),(240,120,101)]
    for metal in ("gold","silver","bronze","platinum"):
        data=(CODE/"data/warhammer/models"/("trophy_"+metal+".spm")).read_bytes()
        bounds=struct.unpack_from("<6f",data,4)
        assert data[:2]==b"SP" and 4<bounds[4]<5 and bounds[3]-bounds[0]<3.5
    for stage in ("gpwin","gplose"):
        root=CODE/"data/warhammer/cinematics"/stage
        scene=ET.parse(root/"scene.xml").getroot()
        assert not scene.findall("library") and not scene.findall("particle-emitter")
        assert any(o.get("type")=="cutscene_camera" for o in scene.findall("object"))
        assert "wh_finish_gp_" in ET.parse(root/"track.xml").getroot().get("music")
        base=ET.parse(WORK/"stk-assets/tracks"/stage/"scene.xml").getroot()
        camera=lambda r: next(o for o in r.findall("object") if o.get("type")=="cutscene_camera")
        def semantic(node):return (node.tag,dict(node.attrib),[semantic(child) for child in node])
        assert semantic(camera(scene))==semantic(camera(base))
        for mesh in root.glob("*.spm"):
            data=mesh.read_bytes();assert data[:2]==b"SP"
            offset=30
            for _ in range(struct.unpack_from("<H",data,28)[0]*2):
                size=data[offset];name=data[offset+1:offset+1+size].decode();offset+=size+1
                assert not name or (root/name).is_file(),(mesh,name)
    performances=json.loads((CODE/"mods/source/ceremonies/celebrations.json").read_text())
    assert set(performances)==set(ENGINES) and len({p["winning"] for p in performances.values()})==8
    print("PASS assets: 16 distinct mono loops; 6 MIDI scores; animated marshal; exact cinematic cameras; 8 performances",flush=True)


def profile(name,vehicles=False):
    home=WORK/".local"/("race-scene-audit-"+name)
    configdir=home/"supertuxkart/config-0.10";configdir.mkdir(parents=True,exist_ok=True)
    source=WORK/".local/game-config/supertuxkart/config-0.10"
    for path in source.glob("*.xml"):
        if path.name!="players.xml":shutil.copy2(path,configdir/path.name)
    (configdir/"players.xml").unlink(missing_ok=True)
    root=ET.parse(configdir/"config.xml").getroot()
    root.find("kart").set("value","ultramarine_trike")
    root.find("enable_internet").set("value","2")
    audio=root.find("Audio")
    audio.set("sfx_on","true" if vehicles else "false");audio.set("sfx_volume","0.75")
    audio.set("music_on","false" if vehicles else "true");audio.set("music_volume","0.6");audio.set("voice_volume","0")
    ET.ElementTree(root).write(configdir/"config.xml",encoding="utf-8",xml_declaration=True)
    backend=home/"openal.conf";wave=home/"mixer.wav"
    backend.write_text("[general]\ndrivers=wave\nsample-type=int16\nfrequency=44100\n[wave]\nfile="+str(wave)+"\n")
    return dict(os.environ,SDL_VIDEODRIVER="offscreen",STK_CONFIG_HOME=str(home),ALSOFT_CONF=str(backend),STK_DATA_HOME=str(home/"data")),wave


def run(name,command,env,wave):
    log=WORK/"logs"/("race-scene-"+name+".log")
    with log.open("w") as out:
        result=subprocess.run([str(CODE/"tools/mod/play.sh"),"--windowed","--screensize=1024x768","--gfx-preset=1","--disable-dynamic-lights","--seed=17",*command],
            cwd=CODE,env=env,stdout=out,stderr=subprocess.STDOUT,timeout=90)
    text=re.sub(r"\x1b\[[0-9;]*m","",log.read_text())
    errors=[line for line in text.splitlines() if re.search(r"\[(error|fatal)\s*\]",line) and
        not ("Positional audio is not supported with stereo files" in line and any(n in line for n in ("WilhelmScream","car_revup")))]
    # Offline STK logs its blocked optional startup request as an error.
    errors=[line for line in errors if "RequestManager: addRequest called, but internet connections are forbidden" not in line]
    assert result.returncode==0 and not errors,(name,result.returncode,errors,text[-1500:])
    audio=decode(wave);assert len(audio)>44100 and np.isfinite(audio).all()
    assert .003<float(np.sqrt(np.mean(audio**2)))<.4 and np.max(np.abs(audio))<.98,(name,"mixer levels")
    return text


def scenes(names):
    previews=CODE/"mods/previews/ceremonies";previews.mkdir(parents=True,exist_ok=True)
    for name in names:
        env,wave=profile(name)
        shots=Path(env["STK_DATA_HOME"])/"supertuxkart/screenshots"
        before=set(shots.glob("*.png"))
        text=run(name,["--interface-audit="+name],env,wave)
        assert "InterfaceAudit: page="+name in text
        assert "Loading race marshal: servo_skull_marshal.spm" in text
        if name in ("gpwin","gplose"):
            assert "RaceSceneAudit: stage="+name in text and "wh_finish_gp_" in text
        elif name=="rescue":assert "Created servo-skull rescue" in text
        prefix=name if name in ("gpwin","gplose") else "macragge_outpost"
        fresh={p for p in set(shots.glob("*.png"))-before if p.name.startswith(prefix+"-")}
        assert len(fresh)==(3 if name=="marshal" else 1),(name,fresh)
        for i,path in enumerate(sorted(fresh)):
            label=("marshal","marshal-set","marshal-go")[i] if name=="marshal" else name
            shutil.copy2(path,previews/(label+".png"))
        print("PASS native scene",name,"and audible music mixer",flush=True)


def vehicles():
    for ident in ENGINES:
        env,wave=profile(ident,True)
        text=run(ident,["--kart="+ident,"--numkarts=1","--track=macragge_outpost","--race-now",
                       "--profile-time=6","--vehicle-audio-audit"],env,wave)
        assert f"kart={ident} engine={ident}_engine skid={ident}_skid" in text
        print("PASS native vehicle",ident,"custom engine/skid registered; audible actual mixer",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--live",action="store_true")
    parser.add_argument("--vehicles",action="store_true")
    parser.add_argument("--only",nargs="+",choices=("marshal","rescue","gpwin","gplose"))
    args=parser.parse_args();assets()
    if args.live:scenes(args.only or ("marshal","rescue","gpwin","gplose"))
    if args.vehicles:vehicles()
