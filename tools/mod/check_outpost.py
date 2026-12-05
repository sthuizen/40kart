"""Verify the themed derivative retains Lighthouse's playable race course."""
from pathlib import Path
import hashlib
import json
import struct
import xml.etree.ElementTree as ET

code = Path(__file__).resolve().parents[2]
track = code / "data/tracks/macragge_outpost"
base = code.parent / "stk-assets/tracks/lighthouse"
manifest = json.loads((track / "outpost-manifest.json").read_text())
for name, expected in manifest["route_hashes"].items():
    assert hashlib.sha256((track / name).read_bytes()).hexdigest() == expected, name
    assert (track / name).read_bytes() == (base / name).read_bytes(), name
original = ET.parse(base / "scene.xml").getroot()
scene = ET.parse(track / "scene.xml").getroot()
def semantic(node):
    return node.tag, node.attrib, [semantic(child) for child in node]
for name in ("track", "checks", "default-start", "banana", "item", "small-nitro", "big-nitro", "lod"):
    assert [semantic(n) for n in scene.findall(name)] == [semantic(n) for n in original.findall(name)], name
props = [n for n in scene.findall("object") if n.get("id", "").startswith("macragge-")]
assert [semantic(n) for n in scene.findall("object") if n not in props] == [semantic(n) for n in original.findall("object")]
assert len(props) == len(manifest["placements"]) >= 70
assert len({n.get("id") for n in props}) == len(props)
assert sum("gate" in n.get("model") for n in props) == 4
assert not scene.findall("library"), "Live trees or wooden park props returned"
replacements=manifest["library_replacements"]
assert {n["original_id"] for n in replacements} == {n.get("id") for n in original.findall("library")}
for entry in replacements:
    old=next(n for n in original.findall("library") if n.get("id")==entry["original_id"])
    new=next(n for n in props if n.get("id")==entry["replacement_id"])
    assert all(abs(a-b)<.002 for a,b in zip(map(float,old.get("xyz").split()),map(float,new.get("xyz").split())))
    assert old.get("hpr")==new.get("hpr")
for prop in props:
    boundary=prop.get("model") in ("outpost_perimeter.spm","outpost_post.spm")
    assert prop.get("interaction") == ("static" if boundary else "ghost"), prop.attrib
    if boundary: assert prop.get("shape")=="box"
    model = (track / prop.get("model")).read_bytes()
    assert model[:2] == b"SP"
    assert all(abs(v) < 50 for v in struct.unpack_from("<6f", model, 4))
    # Every material texture named in the custom SPM must exist locally.
    count = struct.unpack_from("<H", model, 28)[0]
    offset = 30
    for _ in range(count * 2):
        length = model[offset]
        name = model[offset + 1:offset + 1 + length].decode()
        offset += length + 1
        assert not name or (track / name).is_file(), name
info = ET.parse(track / "track.xml").getroot()
assert info.get("name") == "Macragge Motor Pool" and info.get("reverse") == "Y"
assert info.get("is-during-day") == "Y" and not scene.findall("weather")
assert (track / "licenses.txt").read_bytes() == (base / "licenses.txt").read_bytes()
assert "CC-BY-SA" in (track / "MOD-CREDITS.txt").read_text() or "ShareAlike" in (track / "MOD-CREDITS.txt").read_text()
assert (track / info.get("screenshot")).is_file()
print(f"PASS: original race mesh, checks and pickups retained; {len(replacements)} park props replaced; {len(props)} themed props; textures and credits present")
