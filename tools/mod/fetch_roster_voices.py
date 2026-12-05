"""Fetch documented Dawn of War responses for the faction racers.

Original third-party recordings remain separate from the code/art licenses.
Category-based mappings use attack/charge for abilities, damage/under-fire for
hits, morale for losses and ready/command responses for confident finishes.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET

CODE=Path(__file__).resolve().parents[2]
CACHE=CODE.parent/".local/voice-downloads"
FACTIONS={
    "ork_scrapbuggy":("orks-troops-warboss","Ork Warboss"),
    "eldar_gravbike":("eldar-troops-farseer","Eldar Farseer"),
    "necron_skimmer":("necrons-troops-necron_lord","Necron Lord mechanical responses"),
    "chaos_minidozer":("chaos-troops-chaos_lord","Chaos Lord"),
    "tau_monowheel":("tau-troops-commander","Tau Commander"),
    "guard_scoutwalker":("imperial_guard-troops-commissar","Imperial Guard Commissar"),
    "sister_sidecar":("sisters-troops-canoness","Sisters of Battle Canoness"),
}

ORK={
    "horn":["selection-1","selection-2"],"name":["unit_complete-1","selection-3"],
    "shoot":["attack-1","attack-2","attack-3"],
    "win":["unit_complete-1","selection-3","selection-4"],
    "lose":["morale-1","morale-2","morale-3"],
    "explode":["damage-1","damage-2","under_fire-1"],
    "crash":["damage-3","damage-4","damage-5"],
    "plunger":["under_fire-1","damage-2","morale-2"],
    "squash":["damage-4","damage-5","morale-3"],
    "goo":["morale-2","damage-3","damage-1"],
    "attach":["under_fire-1","morale-1","damage-5"],
    "zipper":["move-1","move-2","move-3"],
    "nitro":["move-4","move-5","move-6"],
    "shield":["combat-1","selection-5","combat-2"],
    "swatter":["attack-4","combat-3","combat-4"],
    "switch":["selection-6","combat-5","move-2"],
    "bowling":["attack-1","combat-6","attack-3"],
    "cake":["attack-2","combat-7","attack-4"],
    "rubberball":["attack-5","combat-8","combat-9"],
    "anvil":["combat-3","attack-5","combat-4"],
    "parachute":["combat-10","attack-1","combat-11"],
    "bubblegum":["combat-12","combat-13","attack-3"],
    "pass":["move-6","selection-7","selection-8"],
}
ELDAR={
    "horn":["selection-1","selection-2"],"name":["unit_complete-1","unit_complete-2"],
    "shoot":["attack-1","attack-2","attack-3"],
    "win":["unit_complete-1","unit_complete-2","selection-3"],
    "lose":["morale-1","morale-2","morale-3"],
    "explode":["under_fire-1","under_fire-2","damage-1"],
    "crash":["damage-2","damage-3","damage-4"],
    "plunger":["under_fire-3","under_fire-4","morale-2"],
    "squash":["damage-3","damage-4","morale-3"],
    "goo":["under_fire-2","damage-1","morale-2"],
    "attach":["under_fire-1","under_fire-3","under_fire-4"],
    "zipper":["move-1","move-2","move-3"],
    "nitro":["charge-1","charge-2","move-4"],
    "shield":["selection-4","combat-1","combat-2"],
    "swatter":["attack-4","charge-3","combat-3"],
    "switch":["selection-5","selection-6","move-5"],
    "bowling":["attack-5","attack-6","combat-4"],
    "cake":["attack-7","attack-8","combat-5"],
    "rubberball":["attack-9","attack-10","combat-6"],
    "anvil":["attack-11","attack-12","combat-7"],
    "parachute":["combat-8","attack-2","selection-7"],
    "bubblegum":["combat-9","selection-8","attack-3"],
    "pass":["move-6","move-7","selection-9"],
}
# The classic Necron Lord has eight deliberately non-verbal responses. Retain
# those, rather than giving him another faction's speech or synthesizing a voice.
NECRON={
    "horn":["selection-1","combat-1"],"name":["unit_complete-1","selection-1"],
    "shoot":["attack-1","charge-1","combat-1"],
    "win":["unit_complete-1","combat-1"],"lose":["morale-1","under_fire-1"],
    "explode":["under_fire-1","morale-1"],"crash":["under_fire-1","morale-1"],
    "plunger":["morale-1","under_fire-1"],"squash":["under_fire-1","morale-1"],
    "goo":["morale-1","under_fire-1"],"attach":["under_fire-1","morale-1"],
    "zipper":["move-1","charge-1"],"nitro":["charge-1","move-1"],
    "shield":["combat-1","selection-1"],"swatter":["charge-1","attack-1"],
    "switch":["selection-1","move-1"],"bowling":["attack-1","combat-1"],
    "cake":["charge-1","attack-1"],"rubberball":["combat-1","attack-1"],
    "anvil":["attack-1","charge-1"],"parachute":["combat-1","attack-1"],
    "bubblegum":["selection-1","combat-1"],"pass":["move-1","selection-1"],
}
BANKS={"ork_scrapbuggy":ORK,"eldar_gravbike":ELDAR,"necron_skimmer":NECRON}
EXPANSION=("chaos_minidozer","tau_monowheel","guard_scoutwalker","sister_sidecar")
COUNTS={
    "chaos_minidozer":dict(selection=6,unit_complete=1,move=4,attack=3,charge=3,combat=9,under_fire=2,damage=3,morale=4),
    "tau_monowheel":dict(selection=4,unit_complete=2,move=4,attack=4,charge=0,combat=4,under_fire=4,damage=4,morale=3),
    "guard_scoutwalker":dict(selection=4,unit_complete=1,move=5,attack=4,charge=2,combat=9,under_fire=3,damage=5,morale=3),
    "sister_sidecar":dict(selection=4,unit_complete=1,move=4,attack=4,charge=0,combat=11,under_fire=0,damage=8,morale=0),
}
def faction_banks(counts):
    def pool(category,offset=0):
        n=counts.get(category,0)
        return [f"{category}-{(offset+i)%n+1}" for i in range(min(n,3))] if n else []
    def choices(*groups): return list(dict.fromkeys(x for group in groups for x in group))[:3]
    hurt=pool("under_fire") or pool("damage")
    morale=pool("morale") or pool("damage",4)
    charge=pool("charge") or pool("attack",2)
    return {
        "horn":pool("selection")[:2],"name":choices(pool("unit_complete"),pool("selection")),
        "shoot":pool("attack"),"win":choices(pool("unit_complete"),pool("selection",1)),"lose":morale,
        "explode":choices(hurt,pool("damage")),"crash":pool("damage",1),
        "plunger":choices(pool("under_fire",1),pool("damage",2),morale),
        "squash":choices(pool("damage",2),morale),"goo":choices(morale,pool("damage",1)),
        "attach":choices(hurt,pool("damage",3)),"zipper":pool("move"),"nitro":choices(pool("move",1),charge),
        "shield":choices(pool("combat"),pool("selection",3)),"swatter":choices(charge,pool("attack",2)),
        "switch":choices(pool("selection",1),pool("combat",4)),"bowling":choices(pool("attack"),pool("combat",1)),
        "cake":choices(pool("attack",1),pool("combat",2)),"rubberball":choices(pool("attack",2),pool("combat",3)),
        "anvil":choices(pool("combat",4),pool("attack")),"parachute":choices(pool("combat",5),pool("attack",1)),
        "bubblegum":choices(pool("combat",6),pool("attack",2)),"pass":choices(pool("move",2),pool("selection",2)),
    }
for kart,counts in COUNTS.items(): BANKS[kart]=faction_banks(counts)

def build(kart_id):
    unit,character=FACTIONS[kart_id]
    out=CODE/"data/karts"/kart_id
    voices=out/"voices"
    voices.mkdir(parents=True,exist_ok=True)
    cache=CACHE/unit
    cache.mkdir(parents=True,exist_ok=True)
    banks=BANKS[kart_id]
    def clip(name):
        url=f"https://www.rtsmuseum.com/dow/sounds/en/{unit}/{name}.mp3"
        source=cache/(name+".mp3")
        if not source.exists():
            for attempt in range(3):
                try:
                    request=urllib.request.Request(url,headers={"User-Agent":"STK-Fan-Mod-Asset-Setup/1.0"})
                    with urllib.request.urlopen(request,timeout=35) as response: data=response.read()
                    if len(data)<500: raise ValueError("Empty audio response: "+url)
                    source.write_bytes(data)
                    break
                except Exception:
                    if attempt==2: raise
                    time.sleep(1+attempt)
        output=voices/(name+".ogg")
        if not output.exists():
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(source),"-vn",
                            "-af","silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-20:TP=-2:LRA=8",
                            "-ac","1","-ar","44100","-c:a","libvorbis","-q:a","5","-threads","1",str(output)],check=True)
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(output)]))
        if not .15<duration<14: raise ValueError(f"Bad duration {name}: {duration}")
        print(kart_id,name,round(duration,2),flush=True)
        return {"file":"voices/"+output.name,"url":url,"catalog_event":name.rsplit("-",1)[0],
                "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"duration_seconds":round(duration,3)}
    names=sorted({name for bank in banks.values() for name in bank})
    with ThreadPoolExecutor(max_workers=4) as pool: sources=list(pool.map(clip,names))
    if kart_id in EXPANSION:
        # Lead rapid gameplay cues with a short response; keep longer variants
        # in rotation, and leave introductions and results in authored order.
        durations={s["file"][7:-4]:s["duration_seconds"] for s in sources}
        banks={event:sorted(clips,key=lambda c:durations[c]>3.8)
               if event not in ("horn","name","win","lose") else clips
               for event,clips in banks.items()}
    root=ET.Element("voices")
    for event,names in banks.items():
        node=ET.SubElement(root,event)
        for name in names: ET.SubElement(node,"clip",file="voices/"+name+".ogg")
    ET.indent(root)
    ET.ElementTree(root).write(out/"voices.xml",encoding="utf-8",xml_declaration=True)
    manifest={"game":"Warhammer 40,000: Dawn of War","character":character,
              "catalog":"https://www.rtsmuseum.com/dow/en/units/"+unit,
              "source_language":"English" if kart_id!="necron_skimmer" else "Non-verbal mechanical responses",
              "rights":"Third-party game recordings; rights remain with their owners. Not GPL or CC audio.",
              "processing":"Original recordings; leading silence trimmed; mono 44.1 kHz Vorbis, -20 LUFS / -2 dBTP; no voice synthesis or cloning",
              "mapping":"Catalog attack/charge for attacks; movement for boosts; under-fire/damage for hits; morale for losses; ready/confident command responses for wins.",
              "banks":banks,"sources":sources}
    (out/"voice-sources.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("VOICE BANK READY:",kart_id,len(sources),"clips",len(banks),"event banks",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--only",choices=list(FACTIONS))
    parser.add_argument("--expansion",action="store_true",help="Fetch only the four additional factions")
    args=parser.parse_args()
    for kart in ([args.only] if args.only else EXPANSION if args.expansion else list(FACTIONS)): build(kart)
