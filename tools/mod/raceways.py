"""Refresh the four course-local racing surfaces without rebuilding geometry."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

ROADS = {
    "chaos_warpforge": ("track_01.jpg", "woodBridge-subsea.jpg", "wood_planks1.jpg"),
    "guard_supply_depot": ("traildust.jpg", "trailrock.jpg", "trailrock2dust.jpg",
                           "woodBridge.jpg", "hacienda_ground.jpg",
                           "hacienda_ground_dark.jpg", "hacienda_groundTodark.jpg"),
    "sisters_convent": ("stktex_generic_cobbleStoneA.png", "stk_generic_dirtRoad_b.png"),
    "tau_orbital_port": ("tile3b.jpg", "trak3_plate1.png", "img_0572.png", "trak2_holes1a.png",
                         "concrete_plain.png", "concrete_plain_dark.png"),
}


def render(svg, png):
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", svg, "-o", png], check=True)
    else:
        subprocess.run(["inkscape", svg, "--export-filename=" + str(png)], check=True)


def apply_raceway(track, source, out, textures):
    if track not in ROADS:
        return
    path = out / "materials.xml"
    tree = ET.parse(path)
    root = tree.getroot()
    with tempfile.TemporaryDirectory() as temp:
        png = Path(temp) / "raceway.png"
        jpg = png.with_suffix(".jpg")
        render(source / "raceway.svg", png)
        render(source / "raceway_gloss.svg", out / "raceway_gloss.png")
        if any(name.endswith(".jpg") for name in ROADS[track]):
            subprocess.run(["ffmpeg", "-v", "error", "-i", png, "-q:v", "3", jpg], check=True)
        for name in ROADS[track]:
            if name not in textures:
                raise ValueError(f"Unknown local surface {track}/{name}")
            shutil.copyfile(jpg if name.endswith(".jpg") else png, out / name)
            textures[name] = "raceway"
            mat = root.find(f"material[@name='{name}']")
            if mat is None:
                mat = ET.SubElement(root, "material", name=name, shader="solid")
            mat.set("gloss-map", "raceway_gloss.png")
    ET.indent(root)
    tree.write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    repo = Path(__file__).resolve().parents[2]
    for track in ROADS:
        out = repo / "data/tracks" / track
        manifest = out / "faction-manifest.json"
        data = json.loads(manifest.read_text())
        apply_raceway(track, repo / "mods/source" / track, out, data["textures"])
        manifest.write_text(json.dumps(data, indent=2) + "\n")
