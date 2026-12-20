"""Validate course preservation, complete local prop overrides and native races."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import xml.etree.ElementTree as ET

from faction_tracks import TRACKS, ROSTER
from raceways import ROADS

CODE=Path(__file__).resolve().parents[2]
ASSETS=CODE.parent/"stk-assets"


def semantic(node):
    return node.tag,node.attrib,[semantic(child) for child in node]


def check(track_id,live=False):
    theme=TRACKS[track_id]
    out=CODE/"data/tracks"/track_id
    base=ASSETS/"tracks"/theme["base"]
    manifest=json.loads((out/"faction-manifest.json").read_text())
    assert manifest["theme"]==theme
    for name,expected in manifest["route_hashes"].items():
        assert hashlib.sha256((out/name).read_bytes()).hexdigest()==expected
        assert (out/name).read_bytes()==(base/name).read_bytes(),name
    original=ET.parse(base/"scene.xml").getroot()
    scene=ET.parse(out/"scene.xml").getroot()
    # These nodes contain all route collisions, hazards, animations and checks.
    for tag in ("track","lod","checks","default-start","banana","item","small-nitro","big-nitro","library","camera","end-cameras","particle-emitter"):
        assert [semantic(n) for n in scene.findall(tag)]==[semantic(n) for n in original.findall(tag)],tag
    props=[n for n in scene.findall("object") if n.get("id","").startswith("faction-")]
    assert [semantic(n) for n in scene.findall("object") if n not in props]==[semantic(n) for n in original.findall("object")]
    assert len(props)==len(manifest["placements"])>=100
    assert len({n.get("id") for n in props})==len(props)
    assert all(n.get("interaction")=="ghost" for n in props)
    assert sum(p["category"]=="gate" for p in manifest["placements"])==4
    for category in ("landmark","bunker","wreck","ruin","supply","vegetation","banner"):
        assert any(p["category"]==category for p in manifest["placements"]),category
    assert len(manifest["textures"])>=20
    for name in manifest["textures"]: assert (out/name).is_file(),name
    original_mats={n.get("name") for n in ET.parse(base/"materials.xml").getroot().findall("material")}
    local_mats={n.get("name"):n for n in ET.parse(out/"materials.xml").getroot().findall("material")}
    shared={m.get("name"):m for m in ET.parse(ASSETS/"textures/materials.xml").getroot().findall("material")}
    for mat in shared.values():
        name=mat.get("name")
        if (out/name).exists() and name not in original_mats and name in manifest["textures"]:
            assert name in local_mats,(track_id,name,"lost shared material")
            if name in ROADS.get(track_id, ()):
                # Only the local lighting map may differ from the shared material.
                assert (out/"raceway_gloss.png").is_file()
                mat.set("gloss-map", "raceway_gloss.png")
            assert semantic(local_mats[name])==semantic(mat),(track_id,name,"changed shared physics")
    replacements=manifest["library_replacements"]
    assert {n["library"] for n in replacements}=={n.get("name") for n in original.findall("library")}
    for entry in replacements:
        local=out/"library"/entry["library"]
        upstream=ASSETS/"library"/entry["library"]
        library=ET.parse(local/"node.xml").getroot()
        assert library.find(f"./object[@id='{entry['visual_id']}']") is not None
        old=ET.parse(upstream/"node.xml").getroot()
        colliders=[n for n in old.findall("object") if n.get("interaction","static") not in ("ghost","none") and (n.get("model") or n.get("lod_group"))]
        assert len(colliders)==len(entry["collisions"]),(entry["library"],len(colliders),len(entry["collisions"]))
        for collision in entry["collisions"]:
            model=local/collision["model"]
            assert hashlib.sha256(model.read_bytes()).hexdigest()==collision["sha256"]
            node=next(n for n in library.findall("object") if n.get("id")==collision["original"].get("id"))
            for attr,value in collision["original"].items():
                if attr not in ("interaction","lod_group","lod_instance"):
                    assert node.get(attr)==value,(attr,value)
            assert node.get("interaction")=="physicsonly"
        if (upstream/"licenses.txt").exists():
            assert (upstream/"licenses.txt").read_bytes()==(local/"licenses.txt").read_bytes()
    for mesh in list(out.glob("faction_*.spm"))+list(out.glob("library/*/faction_*.spm")):
        data=mesh.read_bytes()
        assert data[:2]==b"SP",mesh
        assert all(abs(v)<40 for v in struct.unpack_from("<6f",data,4)),mesh
        offset=30
        for _ in range(struct.unpack_from("<H",data,28)[0]*2):
            length=data[offset];name=data[offset+1:offset+1+length].decode();offset+=length+1
            assert not name or (mesh.parent/name).is_file(),(mesh,name)
    info=ET.parse(out/"track.xml").getroot()
    assert info.get("name")==theme["name"] and info.get("reverse")=="Y"
    assert "warhammer" in info.get("groups")
    assert (out/info.get("screenshot")).is_file()
    preview=CODE/"mods/previews"/(track_id+"-cover.jpg")
    assert preview.read_bytes()==(out/info.get("screenshot")).read_bytes()
    assert preview.read_bytes()!=(base/ET.parse(base/"track.xml").getroot().get("screenshot")).read_bytes()
    for license_path in base.iterdir():
        if license_path.name.lower() in ("license.txt","licenses.txt"):
            assert (out/license_path.name).read_bytes()==license_path.read_bytes()
    assert (CODE/"mods/source"/(track_id+".blend")).is_file()
    assert len(list((CODE/"mods/source"/track_id).glob("*.svg")))>=12
    if live:
        for direction in ("forward","reverse"):
            path=CODE.parent/"logs"/f"{track_id}-{direction}.log"
            log=re.sub(r"\x1b\[[0-9;]*m","",path.read_text())
            rows=re.findall(r"profile: (\w+) Skidding (\d+) (\d+) ([\d.]+) ([^\n]+)",log)
            assert {r[0] for r in rows}==set(ROSTER),(path,rows)
            assert all(float(r[3])>0 for r in rows),path
            assert not re.search(r"\[fatal|\[error",log),path
        graphical=CODE.parent/"logs"/(track_id+"-graphical.log")
        log=re.sub(r"\x1b\[[0-9;]*m","",graphical.read_text())
        assert "Number of frames:" in log and "Screenshot" in log,graphical
        assert not re.search(r"\[fatal|\[error",log),graphical
        captures=json.loads((CODE.parent/"logs"/(track_id+"-captures.json")).read_text())
        assert len(captures)>=4 and all(Path(p).is_file() for p in captures)
    print(f"PASS {track_id}: unchanged route/hazards/checks, {len(props)} new props, {sum(n['instances'] for n in replacements)} library instances restyled, {len(manifest['textures'])} textures"+("; native forward/reverse + graphical captures" if live else ""))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",choices=TRACKS)
    parser.add_argument("--live",action="store_true")
    args=parser.parse_args()
    for track_id in TRACKS:
        if not args.only or args.only==track_id: check(track_id,args.live)
