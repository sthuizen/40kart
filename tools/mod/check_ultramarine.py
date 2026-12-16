"""Check exported scale, HUD assets, voice bank files and an optional live audit log."""
from pathlib import Path
import json
import re
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

code = Path(__file__).resolve().parents[2]
asset = code / "data/karts/ultramarine_trike"
bounds = struct.unpack_from("<6f", (asset / "ultramarine_trike.spm").read_bytes(), 4)
assert 0.85 < bounds[4] < 1.0, f"Roster scale regressed: {bounds}"
# KartModel truncates the body dimensions to millimetres for physics.
dimensions = tuple(int((bounds[i + 3] - bounds[i]) * 1000) for i in range(3))
assert dimensions == (656, 853, 573), f"Body size changed: {dimensions}"
material = ET.parse(asset / "materials.xml").getroot().find("material")
for field, size in (("name", 2048), ("normal-map", 1024), ("gloss-map", 1024)):
    path = asset / material.attrib[field]
    assert struct.unpack_from(">II", path.read_bytes(), 16) == (size, size), path
for name in ("icon.png", "minimap.png"):
    assert struct.unpack_from(">II", (asset / name).read_bytes(), 16) == (128, 128)
assert (asset / "icon.png").read_bytes() == (asset / "minimap.png").read_bytes()
kart = ET.parse(asset / "kart.xml").getroot()
for wheel in kart.find("wheels"):
    if "model" not in wheel.attrib:
        continue
    model = (asset / wheel.get("model")).read_bytes()
    wheel_bounds = struct.unpack_from("<6f", model, 4)
    radius = (wheel_bounds[4] - wheel_bounds[1]) / 2
    height = float(wheel.get("position").split()[1])
    assert abs(radius - height) < 0.015, f"Wheel/axle scale mismatch: {wheel.tag}"
manifest = json.loads((asset / "voice-sources.json").read_text())
bank = ET.parse(asset / "voices.xml").getroot()
assert len(bank) == 23
for event in bank:
    assert len(event) >= 2, f"No variety for {event.tag}"
    for clip in event:
        assert (asset / clip.get("file")).is_file()
for source in manifest["sources"]:
    stream = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json",
        str(asset / source["file"]),
    ]))["streams"][0]
    assert stream["codec_name"] == "vorbis" and stream["channels"] == 1
    assert stream["sample_rate"] == "44100"
assert len(manifest["sources"]) == 36
print(f"PASS: roster height {bounds[4]:.3f}; illustrated HUD; wheel scale; 36 mono clips / 23 banks")

if len(sys.argv) > 1:
    text = re.sub(r"\x1b\[[0-9;]*m", "", Path(sys.argv[1]).read_text())
    assert "audio 1" in text and "Invalid parameter" not in text
    sections = re.split(r"VoiceAudit: Step (\d+)[^\n]*\n", text)
    steps = {int(sections[i]): sections[i + 1] for i in range(1, len(sections), 2)}
    assert len(steps) == 17, f"Incomplete live audit: {list(steps)}"
    def events(step):
        return re.findall(r"KartVoice: ultramarine_trike (\w+): [^\n]*/([^/\n]+\.ogg)", steps[step])
    assert events(0) == [("shoot", "attack-2.ogg")], "Cooldown did not suppress duplicate attack"
    assert events(1)[0] == ("shoot", "attack-4.ogg")
    assert events(2)[0] == ("shoot", "attack-3.ogg")
    for step, event in ((3, "shield"), (4, "bowling"), (5, "cake"),
                        (6, "rubberball"), (7, "swatter"), (8, "switch"),
                        (10, "explode"), (11, "plunger"), (12, "squash"),
                        (13, "attach"), (14, "win"), (15, "lose")):
        assert event in [e[0] for e in events(step)], f"Missing {event} gameplay response"
    assert [e[0] for e in events(16)][:3] == ["shoot", "explode", "win"]
    assert [e[0] for e in events(14)] == ["win"], "Attack interrupted result speech"
    assert not re.search(r"\[error\s*\].*(?:voices/|KartVoice|OpenAL)", text)
    print("PASS: live ability/hit hooks, rotating attack clips, cooldown, and result > hit > attack priority")
