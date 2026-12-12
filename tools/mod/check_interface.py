"""Validate the skin assets; --live checks real UI flows with a legacy profile."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image

CODE = Path(__file__).resolve().parents[2]
WORK = CODE.parent
SKIN = CODE / "data/skins/40kart"
PAGES = {"menu":"main_menu.stkgui", "quit":"main_menu.stkgui", "roster":"karts.stkgui", "setup":"race_setup.stkgui",
         "circuit":"gp_info.stkgui", "training":"gp_info.stkgui", "tracks":"tracks_and_gp.stkgui", "multiplayer":"karts.stkgui",
         "network":"online/online.stkgui", "audio":"options/options_audio.stkgui", "interface":"options/options_ui.stkgui",
         "help":"help/help1.stkgui", "weapons":"help/help3.stkgui", "credits":"credits.stkgui",
         "hud":"race", "pause":"race", "results":"race_result.stkgui"}


def assets():
    roster = ET.parse(CODE / "data/warhammer/roster.xml").getroot()
    ids = [k.get("id") for k in roster]
    assert len(ids) == len(set(ids)) == 8 and "tux" not in ids
    for ident in ids:
        kart = ET.parse(CODE / "data/karts" / ident / "kart.xml").getroot()
        assert kart.get("groups") == "warhammer"
    skin = ET.parse(SKIN / "stkskin.xml").getroot()
    assert skin.get("base_theme_name") == "40-K(art)"
    for element in skin.findall("element"):
        path = SKIN / element.get("image")
        with Image.open(path) as image:
            assert image.width > 0 and image.height > 0
            assert int(element.get("left_border",0)) + int(element.get("right_border",0)) <= image.width
            assert int(element.get("top_border",0)) + int(element.get("bottom_border",0)) <= image.height
    for font in skin.find("advanced").attrib.values():
        assert (SKIN / "data/ttf" / font).is_file()
    for file in (CODE / "data/gui").rglob("*.stkgui"):
        if "android" not in file.parts: ET.parse(file)
    for name in ("logo", "faction-lineup"):
        with Image.open(SKIN / "data/gui/icons" / (name + ".png")) as image:
            assert image.mode == "RGBA" and image.width > 1000
    manifest = json.loads((CODE / "data/warhammer/ui/interface-manifest.json").read_text())
    for icon in manifest["icons"]:
        assert (SKIN / "data/gui/icons" / icon).is_file()
    print("PASS assets: eight-racer roster, complete skin, fonts, icons and valid GUI layouts", flush=True)


def live(pages):
    (WORK / "logs").mkdir(exist_ok=True)
    profile = WORK / ".local/interface-live"
    configdir = profile / "supertuxkart/config-0.10"
    configdir.mkdir(parents=True, exist_ok=True)
    for source in (WORK / ".local/game-config/supertuxkart/config-0.10").glob("*.xml"):
        if source.name != "players.xml": shutil.copy2(source, configdir / source.name)
    (configdir / "players.xml").unlink(missing_ok=True)
    config = configdir / "config.xml"
    root = ET.parse(config).getroot()
    audio = dict(root.find("Audio").attrib)
    root.find("enable_internet").set("value", "2")
    for name, value in (("skin_name","classic"), ("kart","tux"), ("last_kart_group","standard"),
                        ("last_track_group","standard"), ("faction_ui_migrated","false")):
        node = root.find(name)
        if node is None: node = ET.SubElement(root, name)
        node.set("value", value)
    ET.ElementTree(root).write(config, encoding="utf-8", xml_declaration=True)
    env = dict(os.environ, SDL_VIDEODRIVER="offscreen", STK_CONFIG_HOME=str(profile), STK_DATA_HOME=str(profile/"data"))
    shots = profile / "data/supertuxkart/screenshots"
    previews = CODE / "mods/previews/interface"
    previews.mkdir(parents=True, exist_ok=True)
    for page in pages:
        old = set(shots.glob("*.png"))
        log = WORK / "logs" / ("interface-" + page + ".log")
        with log.open("w") as output:
            result = subprocess.run([str(CODE / "tools/mod/play.sh"), "--interface-audit="+page,
                "--no-sound", "--screensize=1024x768","--gfx-preset=1","--disable-dynamic-lights", "--windowed"], cwd=CODE, env=env,
                stdout=output, stderr=subprocess.STDOUT, timeout=90)
        text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text())
        assert result.returncode == 0, (page, result.returncode)
        assert f"page={page} screen={PAGES[page]} skin=40kart racers=8" in text, (page, text[-3000:])
        # The base engine reports its blocked optional offline refresh as an error.
        errors=[line for line in text.splitlines() if re.search(r"\[(error|fatal)\s*\]",line) and
            "RequestManager: addRequest called, but internet connections are forbidden" not in line]
        assert not errors, (page, errors)
        if page in ("hud", "pause", "results"):
            grid = re.findall(r"InterfaceAudit: grid=(\w+)", text)
            allowed = {k.get("id") for k in ET.parse(CODE / "data/warhammer/roster.xml").getroot()}
            assert len(grid) == 8 and set(grid) == allowed, (page, grid)
        fresh = set(shots.glob("*.png")) - old
        assert len(fresh) == 1, (page, fresh)
        shutil.copy2(fresh.pop(), previews / (page + ".png"))
        current = ET.parse(config).getroot()
        assert current.find("skin_name").get("value") == "40kart"
        assert current.find("kart").get("value") in [k.get("id") for k in ET.parse(CODE / "data/warhammer/roster.xml").getroot()]
        assert dict(current.find("Audio").attrib) == audio, "Migration changed audio preferences"
        print("PASS native", page, PAGES[page], "skin=40kart; racers=8; audio preserved", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--only", choices=PAGES, nargs="+")
    args = parser.parse_args()
    assets()
    if args.live: live(args.only or PAGES)
