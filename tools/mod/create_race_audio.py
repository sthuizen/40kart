"""Original faction vehicle loops and editable MIDI finish scores for 40-K(art)."""
from pathlib import Path
import hashlib
import json
import math
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
from create_faction_music import midi_bytes
from setup_music_tools import CODE, CACHE, setup

RATE = 44100
SOURCE = CODE / "mods/source/race-audio"
MUSIC = CODE / "data/warhammer/music"
ENGINES = {
    "ultramarine_trike": (72, "Armoured gearbox, rattling chain and an occasional tiny-wheel squeak"),
    "ork_scrapbuggy": (39, "Uneven scrap motor, loose metal and chugging exhaust"),
    "eldar_gravbike": (180, "Airy gravitic hum and singing crystal harmonics"),
    "necron_skimmer": (55, "Clocked tomb-drive pulses and metallic electrical ticks"),
    "chaos_minidozer": (45, "Detuned furnace motor and lurching track clatter"),
    "tau_monowheel": (155, "Smooth electric turbine and clean cycling control tones"),
    "guard_scoutwalker": (52, "Alternating piston knocks and a rattling field gearbox"),
    "sister_sidecar": (88, "Chapel-organ motor hum, chain drive and small resonant bells"),
}
CUES = {
    "race_win": ("Laurels for Very Small Wheels", 124, 8, [0,4,7,9,7,4,5,7], True),
    "race_neutral": ("Respectable Tactical Parking", 100, 8, [0,2,4,2,5,4,2,0], True),
    "race_lose": ("A Minor Administrative Defeat", 92, 8, [7,5,4,2,3,2,1,0], False),
    "gp_win": ("The Golden Tricycle Procession", 116, 16, [0,4,7,9,7,5,4,7,9,11,9,7,5,4,2,0], True),
    "gp_lose": ("The Pit Lane of Quiet Reflection", 88, 12, [7,5,3,4,2,0,1,0], False),
    "unlock": ("Requisition Approved", 128, 4, [0,4,7,9,11,9,7,14], True),
}


def encode(audio, target, channels, title):
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = CACHE / (target.stem + "-race-audio.f32")
    np.asarray(audio, dtype="<f4").tofile(raw)
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(RATE),"-ac",str(channels),
        "-i",str(raw),"-c:a","libvorbis","-q:a","5","-metadata","title="+title,
        "-metadata","artist=40-K(art)","-metadata","copyright=Original audio - CC BY 4.0",str(target)], check=True)
    raw.unlink()


def join_loop(audio):
    # Match boundary value and flatten its immediate slope. Preserve the body
    # of each loop; this short circular interpolation avoids a four-second tick.
    samples=round(.018*RATE)
    target=(float(audio[0])+float(audio[-1]))/2
    blend=np.linspace(0,1,samples)**2
    audio[:samples]=target*(1-blend)+audio[:samples]*blend
    audio[-samples:]=audio[-samples:]*blend[::-1]+target*(1-blend[::-1])
    return audio


def vehicle(ident, index):
    duration = 4
    t = np.arange(RATE*duration)/RATE
    base, description = ENGINES[ident]
    def sine(f): return np.sin(2*np.pi*f*t)
    # Integer-cycle partials and periodic noise keep the four-second loops coherent.
    rng = np.random.default_rng(40400+index)
    noise = rng.normal(size=len(t))
    spectrum = np.fft.rfft(noise)
    frequency = np.fft.rfftfreq(len(t),1/RATE)
    spectrum *= np.exp(-frequency/1400)*(1-np.exp(-frequency/100))
    noise = np.fft.irfft(spectrum,n=len(t))
    noise /= np.std(noise)
    tone = sum(sine(base*n)/n**1.4 for n in range(1,8))
    if ident == "ultramarine_trike":
        audio=.55*tone+.12*sine(216)*(1+.4*sine(6))+.055*sine(903)*np.maximum(0,sine(2.25))**12+.04*noise
    elif ident == "ork_scrapbuggy":
        audio=.6*tone*(.65+.35*sine(5.5)*sine(2.25))+.14*noise*(.5+.5*sine(13))+.08*sine(519)*np.maximum(0,sine(7))**14
    elif ident == "eldar_gravbike":
        audio=.50*sine(base)+.22*sine(360)+.12*sine(721)*(1+.2*sine(.5))+.04*noise
    elif ident == "necron_skimmer":
        audio=.5*tone*(.65+.35*np.maximum(0,sine(7))**3)+.12*sine(825)*np.maximum(0,sine(8))**24+.08*sine(110)
    elif ident == "chaos_minidozer":
        audio=.45*tone+.22*sine(63.5)*(1+.4*sine(3.5))+.12*noise*(.6+.4*sine(7))+.06*sine(331)
    elif ident == "tau_monowheel":
        audio=.55*sine(base)+.18*sine(465)+.10*np.sin(2*np.pi*930*t+.5*sine(2))+.06*sine(1240)*np.maximum(0,sine(4))**10
    elif ident == "guard_scoutwalker":
        audio=.50*tone+.15*noise*(.3+np.maximum(0,sine(8))**8)+.13*sine(442)*np.maximum(0,sine(4))**20
    else:
        audio=.45*tone+.16*sine(264)+.09*sine(704)*np.maximum(0,sine(2))**16+.045*noise
    audio -= audio.mean()
    audio *= .15/np.sqrt(np.mean(audio**2))
    encode(join_loop(audio),CODE/"data/karts"/ident/"engine.ogg",1,description)
    skid = .36*noise+.24*sine(base*4)+.12*sine(base*9)*(1+.25*sine(3))
    skid *= .14/np.sqrt(np.mean(skid**2))
    encode(join_loop(skid),CODE/"data/karts"/ident/"skid.ogg",1,description+" - cornering")
    path=CODE/"data/karts"/ident/"kart.xml"
    root=ET.parse(path).getroot()
    sounds=root.find("sounds")
    if sounds is None: sounds=ET.SubElement(root,"sounds")
    sounds.attrib=dict(engine="custom",file="engine.ogg",volume="0.36",rolloff="0.25",max_dist="55")
    for child in list(sounds): sounds.remove(child)
    ET.SubElement(sounds,"skid",name="skid.ogg",volume="0.30",rolloff="0.35",max_dist="40")
    ET.indent(root);ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
    return dict(description=description,base_hz=base,seconds=duration,engine="engine.ogg",skid="skid.ogg",
        rms=float(np.sqrt(np.mean(audio**2))),peak=float(np.max(np.abs(audio))))


def cue(key, binary):
    title,bpm,bars,motif,major=CUES[key]
    beats=bars*4
    scale=[0,2,4,5,7,9,11] if major else [0,2,3,5,7,8,10]
    root=50
    def pitch(degree,octave=0):return root+12*(degree//7+octave)+scale[degree%7]
    score=dict(title=title,bpm=bpm,beats=beats,meter=[4,4],sections=[("Fanfare",0),("Procession",8),("Cadence",beats-8)],tracks=[])
    for channel,(name,program,volume,pan) in enumerate((("Ceremonial brass",60,92,55),("Chapel organ",19,57,78),
        ("Small celesta",8,71,93),("Low strings",42,67,35),("Choir",52,52,69))):
        score["tracks"].append(dict(name=name,channel=channel,program=program,volume=volume,pan=pan,notes=[]))
    score["tracks"].append(dict(name="Marching percussion",channel=9,program=0,volume=72,pan=64,notes=[]))
    def note(role,start,duration,key,velocity):
        if start+duration<=beats:score["tracks"][role]["notes"].append([start,duration,key,velocity])
    progression=[0,3,4,0] if major else [0,5,3,0]
    for bar in range(bars):
        start=bar*4;chord=progression[(bar//2)%4]
        for d in (chord,chord+2,chord+4):
            note(1,start,3.7,pitch(d),52);note(4,start,3.75,pitch(d,1),42)
        note(3,start,3.5,pitch(chord,-1),68)
        for beat in range(4):
            degree=motif[(bar*2+beat)%len(motif)]
            note(0,start+beat,.72,pitch(degree,0),86 if beat%2==0 else 71)
            if beat%2:note(2,start+beat+.25,.35,pitch(degree,1),59)
            note(5,start+beat,.1,38 if beat%2 else 36,65)
        if bar==bars-1:
            for role in (0,1,4):note(role,start,3.8,pitch(0,1 if role==0 else 0),85)
    stem="wh_finish_"+key
    midi=SOURCE/(stem+".mid");midi.write_bytes(midi_bytes(score))
    (SOURCE/(stem+".json")).write_text(json.dumps(score,indent=2)+"\n")
    seconds=beats*60/bpm+1.5
    raw=CACHE/(stem+".f32")
    subprocess.run([str(binary),str(CACHE/"GeneralUser-GS.sf2"),str(midi),str(raw),str(seconds),"-9"],check=True)
    audio=np.fromfile(raw,dtype="<f4").reshape(-1,2);raw.unlink()
    audio *= min(.11/max(1e-6,np.sqrt(np.mean(audio**2))),.65/max(1e-6,np.max(np.abs(audio))))
    fade=round(.03*RATE);audio[:fade]*=np.linspace(0,1,fade)[:,None]
    fadeout=round(.8*RATE);audio[-fadeout:]*=np.linspace(1,0,fadeout)[:,None]
    encode(audio,MUSIC/(stem+".ogg"),2,title)
    element=ET.Element("music",title=title,composer="40-K(art) original score",file=stem+".ogg",gain="1.0",**{"loop-start":"0"})
    ET.ElementTree(element).write(MUSIC/(stem+".music"),encoding="utf-8",xml_declaration=True)
    return dict(title=title,descriptor=stem+".music",audio=stem+".ogg",seconds=len(audio)/RATE,midi=str(midi.relative_to(CODE)),
        sha256=hashlib.sha256((MUSIC/(stem+".ogg")).read_bytes()).hexdigest())


def main():
    SOURCE.mkdir(parents=True,exist_ok=True);MUSIC.mkdir(parents=True,exist_ok=True)
    binary=setup()
    vehicles={ident:vehicle(ident,i) for i,ident in enumerate(ENGINES)}
    cues={key:cue(key,binary) for key in CUES}
    config=CODE/"data/stk_config.xml"
    text=config.read_text()
    import re
    for attribute,key in (("race-win","race_win"),("race-neutral","race_neutral"),("race-lose","race_lose"),
                          ("gp-win","gp_win"),("gp-lose","gp_lose"),("unlock","unlock")):
        text=re.sub(r'('+attribute+r'=)"[^"]+"',r'\1"'+cues[key]["descriptor"]+'"',text)
    config.write_text(text)
    for alias,key in (("win_theme","gp_win"),("lose_theme","race_lose"),("race_win_theme","race_win"),("race_summary","race_neutral")):
        (MUSIC/(alias+".music")).write_bytes((MUSIC/cues[key]["descriptor"]).read_bytes())
    (SOURCE/"manifest.json").write_text(json.dumps(dict(vehicles=vehicles,cues=cues,license="CC BY 4.0",sample_rate=RATE),indent=2)+"\n")
    (SOURCE/"CREDITS.txt").write_text("Original procedural vehicle and skid recordings, finish compositions and MIDI: 40-K(art), CC BY 4.0.\nMIDI rendered using TinySoundFont and GeneralUser GS; instrument and renderer licenses are retained in mods/source/music.\nNo commercial music, samples or engine recordings are included.\n")
    print("RACE AUDIO READY: 8 unique engines, 8 skid loops, 6 original MIDI finish scores",flush=True)


if __name__=="__main__":main()
