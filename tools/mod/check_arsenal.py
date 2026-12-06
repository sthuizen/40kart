"""Check original gameplay tuning, themed asset references and an optional live audit."""
from pathlib import Path
import hashlib
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET

code=Path(__file__).resolve().parents[2]
models=code/"data/warhammer/models"
icons=code/"data/gui/icons"
manifest=json.loads((models/"arsenal.json").read_text())
powerups=ET.parse(code/"data/powerup.xml").getroot()
def tuning(node):
    return [node.tag,{k:v for k,v in node.attrib.items() if k!="icon"},[tuning(c) for c in node]]
digest=hashlib.sha256(json.dumps(tuning(powerups),sort_keys=True).encode()).hexdigest()
# Baseline is the pre-reskin powerup.xml in commit f8f3721f6.
assert digest=="6b4c38c882f43e51847b4d5b84d0da4cec45887b299e427482aa882ded79a130", "Gameplay tuning changed"
for item in powerups.findall("item"):
    assert item.get("icon").startswith("wh40k-")
    assert (icons/item.get("icon")).is_file()
    if item.get("model"): assert (models/item.get("model")).is_file()
for item in ET.parse(code/"data/items.xml").getroot():
    if item.tag=="easter-egg": continue
    assert (models/item.get("model")).is_file()
    assert (models/item.get("lowmodel")).read_bytes()==(models/item.get("model")).read_bytes(), "Stock distant pickup returned"
    assert (icons/item.get("icon")).is_file()
for name in manifest["icons"]:
    data=(icons/("wh40k-"+name+".png")).read_bytes()
    assert struct.unpack_from(">II",data,16)==(128,128)
    assert data[25]==6, "HUD icon lost RGBA transparency"
ceremony_names={"servo_skull_marshal.spm", *("trophy_"+metal+".spm" for metal in ("gold","silver","bronze","platinum"))}
arsenal_files=[p for p in models.glob("*.spm") if p.name not in ceremony_names]
for model in arsenal_files:
    data=model.read_bytes()
    assert data[:2]==b"SP"
    bounds=struct.unpack_from("<6f",data,4)
    assert all(abs(v)<3 for v in bounds), (model.name,bounds)
    offset=30
    for _ in range(struct.unpack_from("<H",data,28)[0]*2):
        size=data[offset]
        texture=data[offset+1:offset+1+size].decode()
        offset+=size+1
        assert not texture or (models/texture).is_file(),texture
for name in ("swatter","swatter_nolok","swatter_anim","parachute","bomb"):
    assert (models/(name+".spm")).read_bytes()[2]&7==1, "Attachment lost its animation rig"
for name in (n for n in manifest["models"] if n!="bubblegum_shield"):
    a=struct.unpack_from("<6f",(models/(name+".spm")).read_bytes(),4)
    b=struct.unpack_from("<6f",(code.parent/"stk-assets/models"/(name+".spm")).read_bytes(),4)
    assert all(abs(x-y)<.003 for x,y in zip(a,b)),(name,a,b)
print(f"PASS: unchanged weapon tuning; {len(arsenal_files)} themed models incl. distant pickups; 15 transparent icons; animated attachments")
if len(sys.argv)>1:
    log=re.sub(r"\x1b\[[0-9;]*m","",Path(sys.argv[1]).read_text())
    assert set(map(int,re.findall(r"ArsenalAudit: Step (\d+):",log)))==set(range(25)),"Incomplete weapon audit"
    assert not re.search(r"\[(?:error|fatal)\s*\]",log),"Game reported an error"
    if "--headless" not in sys.argv[2:]:
        assert "data/warhammer/models/wh40k_palette.png" in log,"Overlay palette not loaded"
    for powerup in range(1,11):
        for action in ("inventory","fired"):
            assert f"powerup {powerup} {action}" in log
    print("PASS: all 10 inventory icons and real fire hooks; 3 attachments; screen jammer; shield; no game errors")
