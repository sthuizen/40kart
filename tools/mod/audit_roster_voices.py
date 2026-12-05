"""Capture real gameplay voice output without changing player preferences.

Uses OpenAL Soft's wave backend (silent to the desktop) and offscreen SDL.
Requires the native mod build, FFmpeg, and the generated faction assets.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import argparse
import os
import subprocess
import xml.etree.ElementTree as ET

CODE=Path(__file__).resolve().parents[2]
WORK=CODE.parent
KARTS=("ork_scrapbuggy","eldar_gravbike","necron_skimmer","chaos_minidozer","tau_monowheel","guard_scoutwalker","sister_sidecar")

def audit(kart):
    home=WORK/".local"/("voice-"+kart)
    config=home/"supertuxkart/config-0.10/config.xml"
    config.parent.mkdir(parents=True,exist_ok=True)
    root=ET.Element("stkconfig",version="8")
    ET.SubElement(root,"Audio",sfx_on="true",music_on="false",sfx_volume="0.000000",
                  voice_numerator="80",voice_volume="0.800000")
    for name in ("server-bookmarks","server-bookmarks-order","address-history",
                 "ipv4-stun-servers","ipv6-stun-servers","num-karts-per-gamemode"):
        ET.SubElement(root,name)
    ET.indent(root)
    ET.ElementTree(root).write(config,encoding="utf-8",xml_declaration=True)
    backend=WORK/".local"/(kart+"-audio.conf")
    backend.write_text("[general]\ndrivers=wave\nsample-type=int16\nfrequency=44100\n[wave]\nfile="+
                       str(WORK/".local"/(kart+"-voice-audit.wav"))+"\n")
    log=WORK/"logs"/(kart+"-voice-audit.log")
    log.parent.mkdir(parents=True,exist_ok=True)
    env={**os.environ,"SDL_VIDEODRIVER":"offscreen","ALSOFT_CONF":str(backend),"STK_CONFIG_HOME":str(home)}
    command=[str(CODE/"tools/mod/play.sh"),"--windowed","--screensize=800x600","--race-now",
             "--track=macragge_outpost","--kart="+kart,"--ai=ultramarine_trike","--numkarts=2","--profile-time=69",
             "--kart-voice-audit","--disable-dynamic-lights","--seed=1","--log=0"]
    print("Auditing",kart,"->",log,flush=True)
    with log.open("w") as output:
        subprocess.run(command,cwd=CODE,env=env,stdout=output,stderr=subprocess.STDOUT,timeout=130,check=True)
    print("Captured",kart,flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",choices=KARTS)
    parser.add_argument("--expansion",action="store_true")
    parser.add_argument("--jobs",type=int,choices=range(1,5),default=1)
    args=parser.parse_args()
    selected=([args.only] if args.only else KARTS[3:] if args.expansion else KARTS)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(audit,selected))
