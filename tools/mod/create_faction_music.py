"""Compose original faction MIDI scores and render seamless game-ready loops.

The commercial soundtrack catalog in references.json informs instrumentation
and mood. All melodies, harmony, note events and arrangements here are original.
Uses the pinned TinySoundFont renderer and GeneralUser GS instrument bank.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET

import numpy as np
from setup_music_tools import setup,CACHE,CODE

SOURCE=CODE/"mods/source/music"
OUT=CODE/"data/warhammer/music"
RATE=44100
PPQ=480

SCORES={
 "macragge_outpost":dict(title="Pauldron Parade",faction="Ultramarines",bpm=112,bars=32,beats=4,meter=(4,4),root=50,
   scale=[0,2,3,5,7,8,10],progression=[0,0,5,3,0,5,4,4],motif=[0,4,7,6,4,2,3,1,0,2,4,5,4,2,1,0],
   programs=[34,19,48,60,52,14,61,47],wet=.18,description="Brass fanfare, cathedral organ, low choir and crisp marching snare."),
 "ork_scrapyard":dict(title="Da Brake Pedal Is Optional",faction="Orks",bpm=138,bars=40,beats=4,meter=(4,4),root=52,
   scale=[0,3,5,7,10],progression=[0,0,2,0,3,2,0,3],motif=[0,0,2,1,0,3,2,0,4,3,2,0,1,2,1,0],
   programs=[34,30,29,63,54,115,28,47],wet=.055,description="Scrap-yard drums, distorted guitar riffs, brass shouts and syncopated bass."),
 "eldar_spirit_garden":dict(title="Runes in the Racing Line",faction="Eldar",bpm=100,bars=40,beats=3,meter=(6,8),root=52,
   scale=[0,2,3,5,7,9,10],progression=[0,3,5,1,0,5,3,4],motif=[7,6,4,5,3,4,2,0,2,3,5,4,6,5,2,0],
   programs=[35,46,48,73,89,98,11,47],wet=.25,description="Flowing 6/8 harp, breathy flute, spirit bells and airy strings."),
 "necron_tombway":dict(title="Sixty Million Second Pit Stop",faction="Necrons",bpm=110,bars=32,beats=4,meter=(4,4),root=49,
   scale=[0,1,3,5,7,8,10],progression=[0,0,1,0,5,1,4,0],motif=[0,7,1,4,0,6,3,1,0,4,5,1,3,1,4,0],
   programs=[38,81,95,80,54,10,103,47],wet=.13,description="Mechanical bass clock, metallic pulses, glass sequences and tomb drones."),
 "chaos_warpforge":dict(title="Warp Speed Wobble",faction="Chaos",bpm=116,bars=40,beats=3.5,meter=(7,8),root=45,
   scale=[0,1,3,5,6,8,10],progression=[0,1,4,0,5,1,6,0],motif=[0,1,4,3,1,6,4,0,7,6,4,1,3,1,4,0],
   programs=[39,29,50,62,54,14,89,47],wet=.19,description="Lurching 7/8 drums, uneasy choir, distorted bass and furnace bells."),
 "tau_orbital_port":dict(title="Greater Grid Position",faction="T'au",bpm=126,bars=40,beats=4,meter=(4,4),root=54,
   scale=[0,2,4,5,7,9,10],progression=[0,5,3,4,0,1,3,4],motif=[0,2,4,7,6,4,5,2,0,4,3,5,7,6,4,2],
   programs=[38,80,90,62,91,99,81,47],wet=.12,description="Precise electronic beat, clean synth brass, bright arpeggios and spacious pads."),
 "guard_supply_depot":dict(title="Tea Break at Full Throttle",faction="Imperial Guard",bpm=120,bars=40,beats=4,meter=(4,4),root=46,
   scale=[0,2,3,5,7,9,10],progression=[0,3,0,4,5,3,4,0],motif=[0,2,4,4,3,2,1,0,4,5,4,2,3,2,1,0],
   programs=[32,45,48,56,60,9,57,47],wet=.10,description="Parade-ground snare, sturdy trumpet and trombone, pizzicato pulse and a jaunty hook."),
 "sisters_convent":dict(title="Hymn for the School Run",faction="Sisters of Battle",bpm=108,bars=40,beats=3,meter=(3,4),root=55,
   scale=[0,2,3,5,7,8,10],progression=[0,5,3,4,0,3,5,4],motif=[4,5,7,6,4,3,2,4,0,2,3,5,4,2,1,0],
   programs=[42,19,48,52,53,14,46,47],wet=.30,description="Processional 3/4 organ, layered choir, sanctuary bells and soaring strings."),
 "menu":dict(title="Tiny Wheels, Big Galaxy",faction="Menu",bpm=108,bars=24,beats=4,meter=(4,4),root=50,
   scale=[0,2,3,5,7,8,10],progression=[0,5,3,4,0,3,5,4],motif=[0,4,5,7,6,4,2,3,0,2,4,6,5,3,1,0],
   programs=[34,19,48,60,52,8,46,47],wet=.22,description="A warm brass-and-choir overture with a small, playful celesta answering phrase.")
}


def vlq(value):
    assert 0<=value<0x10000000
    result=[value&127];value>>=7
    while value:result.insert(0,(value&127)|128);value>>=7
    return bytes(result)


def meta(kind,value): return b"\xff"+bytes([kind])+vlq(len(value))+value


def midi_bytes(score,repeats=1):
    length=round(score["beats"]*PPQ)
    tempo=round(60000000/score["bpm"])
    numerator,denominator=score["meter"]
    conductor=[(0,meta(3,score["title"].encode())),(0,meta(2,b"Original score for sthuizen's Warhammer Kart mod; CC BY 4.0")),
        (0,meta(0x51,tempo.to_bytes(3,"big"))),(0,meta(0x58,bytes([numerator,int(math.log2(denominator)),24,8])))]
    for label,beat in score["sections"]:
        for repeat in range(repeats): conductor.append((round((beat+repeat*score["beats"])*PPQ),meta(6,label.encode())))
    all_tracks=[conductor]
    for track in score["tracks"]:
        ch=track["channel"]
        events=[(0,meta(3,track["name"].encode())),(0,bytes([0xc0|ch,track["program"]])),
            (0,bytes([0xb0|ch,7,track["volume"]])),(0,bytes([0xb0|ch,10,track["pan"]])),
            (0,bytes([0xb0|ch,91,30])),(0,bytes([0xb0|ch,93,8]))]
        for repeat in range(repeats):
            offset=repeat*length
            for start,duration,key,velocity in track["notes"]:
                events.append((offset+round(start*PPQ),bytes([0x90|ch,key,velocity])))
                events.append((offset+round((start+duration)*PPQ),bytes([0x80|ch,key,0])))
            for beat,expression in track.get("expression",[]):
                events.append((offset+round(beat*PPQ),bytes([0xb0|ch,11,expression])))
        all_tracks.append(events)
    result=b"MThd"+struct.pack(">IHHH",6,1,len(all_tracks),PPQ)
    for events in all_tracks:
        # Note-offs precede new note-ons at shared boundaries on the same channel.
        events.sort(key=lambda e:(e[0],0 if e[1][0]&0xf0==0x80 else 1))
        data=bytearray();last=0
        for tick,payload in events:
            assert tick>=last and tick<=length*repeats
            data.extend(vlq(tick-last));data.extend(payload);last=tick
        data.extend(vlq(length*repeats-last));data.extend(b"\xff\x2f\x00")
        result+=b"MTrk"+struct.pack(">I",len(data))+data
    return result


def compose(track_id,fast=False):
    spec=SCORES[track_id]
    bpm=round(spec["bpm"]*1.17) if fast else spec["bpm"]
    bars,bar=spec["bars"],spec["beats"]
    score=dict(title=spec["title"]+(" - Final Lap" if fast else ""),bpm=bpm,beats=bars*bar,
        meter=spec["meter"],faction=spec["faction"],description=spec["description"],tracks=[],
        sections=[("Grid procession",0),("Racing theme",4*bar),("Contrasting phrase",int(bars*.5)*bar),
                  ("Pit-lane breath",(bars-8)*bar),("Last straight",(bars-4)*bar)])
    roles=["Bass foundation","Rhythmic engine","Harmony","Lead motif","Choir / atmosphere","Bells / sparkle","Answering voice","Timpani"]
    volumes=[92,77,61,86,58,65,66,74]
    pans=[64,44,28,63,88,93,77,51]
    for ch,(program,name,volume,pan) in enumerate(zip(spec["programs"],roles,volumes,pans)):
        score["tracks"].append(dict(name=name,channel=ch,program=program,volume=volume,pan=pan,notes=[],expression=[]))
    drumkit=24 if track_id in ("necron_tombway","tau_orbital_port") else 8 if track_id=="ork_scrapyard" else 0
    score["tracks"].append(dict(name="Percussion",channel=9,program=drumkit,volume=94,pan=64,notes=[]))
    tracks=score["tracks"]
    scale=spec["scale"]
    def pitch(degree,octave=0):
        return spec["root"]+12*(degree//len(scale)+octave)+scale[degree%len(scale)]
    def note(role,start,duration,key,velocity):
        duration=min(duration,score["beats"]-start)
        if duration>.015:
            assert 20<=key<=105,(track_id,key)
            tracks[role]["notes"].append([round(start,5),round(duration,5),key,max(1,min(127,round(velocity)))])
    def drum(start,key,velocity): note(8,start,.10,key,velocity)

    for b in range(bars):
        start=b*bar
        degree=spec["progression"][b%len(spec["progression"])]
        last=b>=bars-4
        intro=b<4
        breath=bars-8<=b<bars-4
        contrasting=bars//2<=b<bars-8
        energy=.68 if intro else .64 if breath else 1.0 if last else .88
        for ch in range(8):
            tracks[ch]["expression"].append([start,round(78+energy*30)])
        # Low roots and alternating fifths anchor the harmony without masking voices.
        for beat in np.arange(0,bar,1.0 if breath else .5):
            if track_id=="eldar_spirit_garden" and int(beat*2)%3: continue
            bass=pitch(degree,-2)+(7 if int(beat)%2 and track_id in ("guard_supply_depot","ork_scrapyard") else 0)
            note(0,start+float(beat),.40 if not breath else .83,bass,82*energy+(int(beat*2)%3)*3)
        # Sustained middle-register harmony has a clear gap for the next attack.
        chord=[pitch(degree+i) for i in (0,2,4)]
        if track_id=="ork_scrapyard": chord=[pitch(degree,-1),pitch(degree,-1)+7]
        if track_id=="chaos_warpforge" and b%4==2: chord=[pitch(degree),pitch(degree)+6,pitch(degree)+12]
        for key in chord:
            note(2,start,bar-.12,key,53*energy)
            if not intro and not breath: note(4,start+.04,bar-.18,min(key+12,100),45*energy)
        # Each faction's engine part uses its own rhythm and register.
        if track_id in ("macragge_outpost","menu","sisters_convent"):
            for beat in range(math.ceil(bar)):
                for key in chord:
                    note(1,start+beat,.72 if track_id=="sisters_convent" else .36,key,62*energy)
        elif track_id=="ork_scrapyard":
            for i,beat in enumerate([0,.75,1,1.75,2.5,3,3.5]):
                key=pitch(degree,-1)+(3 if i in (2,5) else 0)
                for k in (key,key+7):note(1,start+beat,.22 if i%2 else .32,k,89*energy)
        elif track_id=="eldar_spirit_garden":
            for i in range(6 if not fast else 12):
                span=.5 if not fast else .25
                key=pitch(degree+[0,2,4,7,4,2][i%6])
                note(1,start+i*span,.65,key,65*energy+(i%3)*4)
        elif track_id=="necron_tombway":
            for i,interval in enumerate([0,7,12,1,0,7,10,3]):
                note(1,start+i*.5,.22,pitch(degree,-1)+interval,75*energy+(i%2)*7)
        elif track_id=="chaos_warpforge":
            for i,beat in enumerate([0,.5,1,1.5,2.25,2.5,3]):
                note(1,start+beat,.20,pitch(degree,-1)+(6 if i==4 else 0),81*energy)
        else:
            for i in range(8 if fast else 4):
                span=.5 if fast else 1
                offset=.25 if i%2 else 0
                note(1,start+i*span+offset,.22,pitch(degree+[0,2,4,2][i%4]),70*energy)
        # Original two-bar motifs; B phrases change contour and answer the lead.
        if b>=2 and not breath:
            steps=4 if bar>=3.5 else 3
            for j in range(steps):
                phrase=(b%4)*4+j
                melodic_degree=spec["motif"][phrase%16]
                if contrasting: melodic_degree=spec["motif"][(15-phrase)%16]+2
                beat=j*bar/steps
                duration=bar/steps*(.78 if track_id in ("ork_scrapyard","guard_supply_depot","tau_orbital_port") else .94)
                note(3,start+beat,duration,pitch(melodic_degree,1),78*energy+(j%2)*5)
                if last or (fast and b%2==1):
                    note(6,start+beat+.08,duration*.75,pitch(max(0,melodic_degree-2),1),42*energy)
        elif breath:
            for j in range(2):note(4,start+j*bar/2,bar/2-.12,pitch(degree+4-j,1),55)
        # Sparkle stays sparse, leaving the faction's main instrument in focus.
        if b%4==0 or last or (fast and b%2==0):
            for j in range(3 if track_id=="eldar_spirit_garden" else 2):
                note(5,start+j*bar/3,.7,pitch(degree+[7,4,9][j],1),50*energy)
        if b%8 in (0,7):
            note(7,start,.65,pitch(degree,-1),78*energy)
            if b%8==7:note(7,start+bar-.5,.35,pitch(degree,-1)+7,67*energy)
        # Different meters and drum patterns make the racers feel distinct.
        if track_id=="chaos_warpforge":
            kicks=[0,1.5,2.5];snares=[1,3]
        elif track_id in ("eldar_spirit_garden","sisters_convent"):
            kicks=[0,1.5] if track_id=="eldar_spirit_garden" else [0]
            snares=[2.5] if track_id=="eldar_spirit_garden" else [1,2]
        elif track_id=="ork_scrapyard":
            kicks=[0,.75,2,2.75];snares=[1,3]
        else:kicks=[0,2];snares=[1,3]
        for beat in kicks:
            if beat<bar:drum(start+beat,36,90*energy)
        for beat in snares:
            if beat<bar:drum(start+beat,38 if track_id!="sisters_convent" else 41,73*energy)
        if not breath:
            span=.25 if fast and track_id in ("orks","ork_scrapyard","tau_orbital_port","necron_tombway") else .5
            for j,beat in enumerate(np.arange(0,bar,span)):
                key=76 if track_id=="necron_tombway" else 42 if track_id!="eldar_spirit_garden" else 70
                drum(start+float(beat),key,(39 if j%2 else 54)*energy)
        if track_id=="guard_supply_depot" and not breath:
            for beat in (1.5,2.5,3.5):drum(start+beat,38,36*energy)
        if track_id=="ork_scrapyard" and b%2:
            for beat,key in ((1.75,56),(2.5,45),(3.5,43)):drum(start+beat,key,70*energy)
        if b%8==7 and not breath:
            for j in range(4):drum(start+bar-1+j*.25,[45,47,43,41][j],58+j*6)
        if (b%8==0 and not intro) or last:drum(start,49,48*energy)
    score["duration_seconds"]=round(score["beats"]*60/bpm,9)
    return score


def render(track_id,fast,binary):
    spec=SCORES[track_id]
    score=compose(track_id,fast)
    stem="wh_"+track_id+("_fast" if fast else "")
    midi=SOURCE/(stem+".mid")
    midi.write_bytes(midi_bytes(score))
    (SOURCE/(stem+".json")).write_text(json.dumps(score,indent=2)+"\n")
    render_midi=CACHE/(stem+"-three-cycles.mid")
    render_midi.write_bytes(midi_bytes(score,3))
    raw=CACHE/(stem+".f32")
    frames=round(score["duration_seconds"]*RATE)
    # Warm up sample releases and modulation, then keep the middle full cycle.
    subprocess.run([str(binary),str(CACHE/"GeneralUser-GS.sf2"),str(render_midi),str(raw),str(frames*3/RATE),"-9"],check=True)
    audio=np.memmap(raw,dtype="<f4",mode="r",shape=(frames*3,2))[frames:frames*2].copy()
    assert np.isfinite(audio).all() and np.max(np.abs(audio))>1e-5
    # Circular room reflections carry naturally across the loop boundary.
    wet=spec["wet"]
    dry=audio.copy()
    for tap in range(1,45):
        delay=round((.029*tap+.00037*(tap%7)**2)*RATE)
        level=wet*math.exp(-tap/13)/4
        audio[:,0]+=np.roll(dry[:,1 if tap%2 else 0],delay)*level
        audio[:,1]+=np.roll(dry[:,0 if tap%2 else 1],delay+173)*level
    fade=round(.009*RATE)
    audio[:fade]*=np.linspace(0,1,fade,dtype=np.float32)[:,None]
    audio[-fade:]*=np.linspace(1,0,fade,dtype=np.float32)[:,None]
    mixed=CACHE/(stem+"-mixed.f32")
    audio.astype("<f4").tofile(mixed)
    ogg=OUT/(stem+".ogg")
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(RATE),"-ac","2","-i",str(mixed),
        "-af",f"highpass=f=38,lowpass=f=15500,acompressor=threshold=0.22:ratio=2:attack=15:release=160,loudnorm=I=-19:TP=-2:LRA=9,afade=t=in:st=0:d=0.025,afade=t=out:st={frames/RATE-.025:.9f}:d=0.025",
        "-ar",str(RATE),"-c:a","libvorbis","-q:a","5","-metadata","title="+score["title"],
        "-metadata","artist=sthuizen's Warhammer Kart mod","-metadata","copyright=Original music - CC BY 4.0",str(ogg)],check=True)
    for path in (raw,mixed,render_midi):path.unlink()
    result=dict(title=score["title"],bpm=score["bpm"],duration=frames/RATE,meter=score["meter"],
        midi=str(midi.relative_to(CODE)),audio=ogg.name,midi_sha256=hashlib.sha256(midi.read_bytes()).hexdigest(),
        audio_sha256=hashlib.sha256(ogg.read_bytes()).hexdigest(),notes=sum(len(t["notes"]) for t in score["tracks"]))
    print("SCORE READY",stem,score["bpm"],f"{frames/RATE:.2f}s",result["notes"],"notes",flush=True)
    return track_id,fast,result


def apply_tracks():
    for track_id in SCORES:
        if track_id=="menu":continue
        path=CODE/"data/tracks"/track_id/"track.xml"
        tree=ET.parse(path);tree.getroot().set("music","wh_"+track_id+".music")
        ET.indent(tree);tree.write(path,encoding="utf-8",xml_declaration=True)
    if (OUT/"wh_menu.music").exists():
        config=CODE/"data/stk_config.xml"
        config.write_text(config.read_text().replace('title="main_theme.music"','title="wh_menu.music"',1))


def build(only=None,jobs=2):
    SOURCE.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
    binary=setup()
    selected=[only] if only else list(SCORES)
    tasks=[(name,fast) for name in selected for fast in ([False] if name=="menu" else [False,True])]
    entries={}
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for track_id,fast,result in pool.map(lambda task:render(*task,binary),tasks):
            entries.setdefault(track_id,{})["fast" if fast else "normal"]=result
    manifest_path=OUT/"soundtrack-manifest.json"
    manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else dict(version=1,license="CC BY 4.0",scores={})
    manifest["scores"].update(entries)
    manifest["soundfont"]={"name":"GeneralUser GS 2.0.3","author":"S. Christian Collins","url":"https://www.schristiancollins.com/generaluser.php"}
    for name in selected:
        info=entries[name]
        attrs=dict(title=SCORES[name]["title"],composer="sthuizen's Warhammer Kart mod",gain="0.85",
            file=info["normal"]["audio"],**{"loop-start":"0"})
        if "fast" in info:
            attrs.update(fast="true",**{"fast-filename":info["fast"]["audio"],"fast-loop-start":"0"})
        # Whole-file EOF looping preserves Vorbis's final partial buffer. An
        # explicit end at EOF makes the legacy player discard that last buffer.
        root=ET.Element("music",attrs);ET.indent(root)
        ET.ElementTree(root).write(OUT/("wh_"+name+".music"),encoding="utf-8",xml_declaration=True)
    manifest_path.write_text(json.dumps(manifest,indent=2)+"\n")
    for license_name in ("TinySoundFont-LICENSE.txt","GeneralUser-GS-LICENSE.txt"):
        shutil.copy2(CACHE/license_name,SOURCE/license_name)
    shutil.copy2(CACHE/"dependencies.json",SOURCE/"toolchain.json")
    (OUT/"MUSIC-CREDITS.txt").write_text("Original faction racing compositions and MIDI arrangements for sthuizen's Warhammer Kart mod.\nAll melodies, harmony, rhythms and arrangements authored by the project's procedural score generator.\nOriginal scores and rendered recordings: Creative Commons Attribution 4.0.\nhttps://creativecommons.org/licenses/by/4.0/\nInstrument samples: GeneralUser GS 2.0.3 by S. Christian Collins. https://www.schristiancollins.com/generaluser.php\nSynthesizer: TinySoundFont by Bernhard Schelling, based on SFZero by Steve Folta (MIT).\nSee mods/source/music for editable MIDI, note-event JSON, dependency hashes and sample/synth licenses.\nListening references in references.json inform the musical palette. Commercial recordings and their melodies are not included.\nWarhammer is a Games Workshop property; unofficial fan project.\n")
    apply_tracks()


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--only",choices=SCORES);parser.add_argument("--jobs",type=int,choices=range(1,5),default=2)
    args=parser.parse_args();build(args.only,args.jobs)
