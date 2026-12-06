"""Capture normal and final-lap music through the game's actual OpenAL mixer."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from faction_tracks import TRACKS

CODE=Path(__file__).resolve().parents[2]
WORK=CODE.parent
DRIVERS={"macragge_outpost":"ultramarine_trike",**{k:v["driver"] for k,v in TRACKS.items()},"menu":"ultramarine_trike"}


def audit(track_id,seconds=24):
    home=WORK/".local"/("music-audit-"+track_id)
    config=home/"supertuxkart/config-0.10/config.xml"
    config.parent.mkdir(parents=True,exist_ok=True)
    root=ET.Element("stkconfig",version="8")
    ET.SubElement(root,"Audio",sfx_on="false",music_on="true",sfx_volume="0.000000",
                  music_volume="0.600000",voice_volume="0.000000",voice_numerator="0")
    for name in ("server-bookmarks","server-bookmarks-order","address-history","ipv4-stun-servers","ipv6-stun-servers","num-karts-per-gamemode"):
        ET.SubElement(root,name)
    ET.ElementTree(root).write(config,encoding="utf-8",xml_declaration=True)
    backend=home/"openal.conf"
    capture=home/"music.wav"
    backend.write_text("[general]\ndrivers=wave\nsample-type=int16\nfrequency=44100\n[wave]\nfile="+str(capture)+"\n")
    command=[str(CODE/"tools/mod/play.sh"),"--windowed","--screensize=800x600","--race-now",
        "--track="+track_id,"--kart="+DRIVERS[track_id],"--ai=ultramarine_trike" if track_id!="macragge_outpost" else "--ai=ork_scrapbuggy",
        "--numkarts=2","--profile-time="+str(seconds),"--music-audit","--disable-dynamic-lights","--seed=17","--log=0"]
    if track_id=="menu":
        command=[str(CODE/"tools/mod/play.sh"),"--windowed","--screensize=800x600",
                 "--audio-settings-audit","--disable-dynamic-lights","--seed=17","--log=0"]
    env={**os.environ,"SDL_VIDEODRIVER":"offscreen","STK_CONFIG_HOME":str(home),"ALSOFT_CONF":str(backend)}
    log=WORK/"logs"/(track_id+"-music-audit.log")
    print("Capturing",track_id,flush=True)
    with log.open("w") as output:
        subprocess.run(command,cwd=CODE,env=env,stdout=output,stderr=subprocess.STDOUT,timeout=seconds+45,check=True)
    print("Captured",track_id,capture.stat().st_size,"bytes",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--only",choices=DRIVERS,nargs="+")
    parser.add_argument("--jobs",type=int,choices=range(1,5),default=2)
    parser.add_argument("--seconds",type=int,choices=range(24,121),default=24)
    args=parser.parse_args()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:list(pool.map(lambda key:audit(key,args.seconds),args.only or list(DRIVERS)))
