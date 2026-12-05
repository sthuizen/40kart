"""Fetch categorized Dawn of War Sergeant clips and build the event voice bank.

Original recordings remain third-party game audio, separate from the code's GPL.
No synthesised or cloned voice is used. Each source is recorded in the manifest.
Requires FFmpeg. Downloads only the selected clips from the public catalog.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import urllib.request
import xml.etree.ElementTree as ET

CODE = Path(__file__).resolve().parents[2]
OUT = CODE / "data/karts/ultramarine_trike"
BASE = "https://www.rtsmuseum.com/dow/sounds/en/space_marines-troops-sergeant/"
CATALOG = "https://www.rtsmuseum.com/dow/en/units/space_marines-troops-sergeant"
BANKS = {
    "horn": ["selection-11", "unit_complete-4"],
    "name": ["selection-8", "unit_complete-1"],
    "shoot": ["attack-2", "attack-4", "attack-3"],
    "win": ["strategic_point_capture-5", "strategic_point_capture-2", "strategic_point_capture-11"],
    "lose": ["morale-4", "morale-2", "morale-1"],
    "explode": ["under_fire-5", "under_fire-2", "under_fire-3"],
    "crash": ["damage-1", "damage-2", "under_fire-3"],
    "plunger": ["under_fire-4", "under_fire-3", "selection-5"],
    "squash": ["damage-2", "under_fire-2", "morale-2"],
    "goo": ["combat-1", "morale-3", "damage-1"],
    "attach": ["under_fire-1", "under_fire-4", "under_fire-5"],
    "zipper": ["move-1", "unit_complete-4", "charge-1"],
    "nitro": ["charge-1", "move-10", "unit_complete-4"],
    "shield": ["selection-6", "combat-2", "selection-7"],
    "swatter": ["attack-6", "charge-2", "attack-5"],
    "switch": ["attack-7", "move-3"],
    "bowling": ["combat-3", "attack-2", "attack-4"],
    "cake": ["attack-4", "charge-3", "attack-3"],
    "rubberball": ["selection-11", "attack-5", "attack-2"],
    "anvil": ["attack-6", "charge-2", "attack-4"],
    "parachute": ["combat-2", "attack-7", "attack-5"],
    "bubblegum": ["combat-1", "selection-7", "attack-7"],
    "pass": ["move-10", "attack-5"],
}


def main():
    voices = OUT / "voices"
    voices.mkdir(parents=True, exist_ok=True)
    sources = []
    with tempfile.TemporaryDirectory(prefix="kart-voices-") as temporary:
        for name in sorted({clip for bank in BANKS.values() for clip in bank}):
            url = BASE + name + ".mp3"
            source = Path(temporary) / (name + ".mp3")
            with urllib.request.urlopen(url, timeout=45) as response:
                content = response.read()
            source.write_bytes(content)
            output = voices / (name + ".ogg")
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-i", str(source), "-vn",
                "-af", "silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-20:TP=-2:LRA=8",
                "-ac", "1", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "5", str(output),
            ], check=True)
            duration = float(subprocess.check_output([
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=nw=1:nk=1", str(output),
            ]))
            if not 0.15 <= duration <= 8:
                raise ValueError(f"Unexpected voice clip duration: {name}: {duration}")
            sources.append({"file": "voices/" + output.name, "url": url,
                            "source_sha256": hashlib.sha256(content).hexdigest(),
                            "duration_seconds": round(duration, 3)})
            print(name, round(duration, 2), "seconds", flush=True)
    root = ET.Element("voices")
    for event, clips in BANKS.items():
        node = ET.SubElement(root, event)
        for clip in clips:
            ET.SubElement(node, "clip", file="voices/" + clip + ".ogg")
    ET.indent(root)
    ET.ElementTree(root).write(OUT / "voices.xml", encoding="utf-8", xml_declaration=True)
    manifest = {"game": "Warhammer 40,000: Dawn of War", "character": "Space Marine Sergeant",
                "catalog": CATALOG, "source_language": "English",
                "rights": "Third-party game recordings; rights remain with their respective owners. Not GPL audio.",
                "processing": "Mono 44.1 kHz Vorbis; leading silence trimmed; normalized to -20 LUFS / -2 dBTP",
                "banks": BANKS, "sources": sources}
    (OUT / "voice-sources.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Created {len(sources)} recordings across {len(BANKS)} event banks")


if __name__ == "__main__":
    main()
