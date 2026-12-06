"""Run repeatable native races/captures, isolated from player preferences."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from faction_tracks import TRACKS,ROSTER

CODE=Path(__file__).resolve().parents[2]
WORK=CODE.parent


def audit(track_id,graphical=False,baseline=False):
    theme=TRACKS[track_id]
    for direction in (["graphical"] if graphical else ["forward","reverse"]):
        label=(theme["base"]+"-baseline") if baseline else track_id
        home=WORK/".local"/("track-audit-"+label+"-"+direction)
        config=home/"supertuxkart/config-0.10/config.xml"
        config.parent.mkdir(parents=True,exist_ok=True)
        root=ET.Element("stkconfig",version="8")
        ET.SubElement(root,"Audio",sfx_on="false",music_on="false")
        for name in ("server-bookmarks","server-bookmarks-order","address-history","ipv4-stun-servers","ipv6-stun-servers","num-karts-per-gamemode"):
            ET.SubElement(root,name)
        ET.ElementTree(root).write(config,encoding="utf-8",xml_declaration=True)
        env={**os.environ,"STK_CONFIG_HOME":str(home),"SDL_VIDEODRIVER":"offscreen"}
        command=[str(CODE/"tools/mod/play.sh"),"--race-now","--track="+(theme["base"] if baseline else track_id),
            "--kart="+theme["driver"],"--ai="+",".join(k for k in ROSTER if k!=theme["driver"]),
            "--numkarts=8","--profile-laps=1","--no-sound","--seed=17","--log=0"]
        if graphical:
            command.remove("--profile-laps=1")
            command.extend(["--profile-time=38","--windowed","--screensize=1024x768","--profile-screenshots=9","--enable-dynamic-lights"])
        else: command.append("--no-graphics")
        if direction=="reverse": command.append("--reverse")
        log=WORK/"logs"/(label+"-"+direction+".log")
        screenshots=WORK/".local/data/supertuxkart/screenshots"
        before=set(screenshots.glob(label+"-*.png"))
        print("Racing",label,direction,flush=True)
        with log.open("w") as output:
            subprocess.run(command,cwd=CODE,env=env,stdout=output,stderr=subprocess.STDOUT,timeout=90 if graphical else 45,check=True)
        if graphical:
            captured=sorted(set(screenshots.glob(label+"-*.png"))-before)
            assert len(captured)>=4,(label,"missing native screenshots")
            (WORK/"logs"/(label+"-captures.json")).write_text(json.dumps([str(p) for p in captured],indent=2)+"\n")
        print("Finished",label,direction,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",choices=TRACKS,nargs="+")
    parser.add_argument("--graphical",action="store_true")
    parser.add_argument("--baseline",action="store_true")
    parser.add_argument("--jobs",type=int,choices=range(1,5),default=1)
    args=parser.parse_args()
    selected=args.only if args.only else list(TRACKS)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(lambda track_id:audit(track_id,args.graphical,args.baseline),selected))
