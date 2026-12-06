"""Check original MIDI, rendered audio, map bindings and actual mixer captures."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
from create_faction_music import SCORES,CODE,OUT,SOURCE,midi_bytes


def decode(path,rate=44100,mono=False):
    command=["ffmpeg","-v","error","-i",str(path),"-ar",str(rate)]
    if mono:command.extend(["-ac","1"])
    raw=subprocess.check_output(command+["-f","f32le","-"])
    a=np.frombuffer(raw,dtype="<f4")
    return a if mono else a.reshape(-1,2)


def correlation(capture,reference):
    reference=reference.astype(np.float64)-np.mean(reference)
    size=1<<int(np.ceil(np.log2(len(capture)+len(reference)-1)))
    conv=np.fft.irfft(np.fft.rfft(capture,size)*np.conj(np.fft.rfft(reference,size)),size)[:len(capture)-len(reference)+1]
    sq=np.concatenate(([0.0],np.cumsum(capture.astype(np.float64)**2)))
    sums=np.concatenate(([0.0],np.cumsum(capture.astype(np.float64))))
    length=len(reference)
    energy=sq[length:]-sq[:-length]-(sums[length:]-sums[:-length])**2/length
    denominator=np.sqrt(np.maximum(energy,1e-12)*np.sum(reference*reference))
    return conv/denominator


def check_live(track_id,entry):
    log=(CODE.parent/"logs"/(track_id+"-music-audit.log")).read_text()
    if track_id=="menu":
        assert "VoiceSettingsAudit" in log and "Cannot load title music" not in log
        capture=decode(CODE.parent/".local/music-audit-menu/music.wav",11025,True)
        reference=decode(OUT/entry["normal"]["audio"],11025,True)[11025:33075]
        values=correlation(capture,reference)
        assert float(np.max(values))>.72,('menu',float(np.max(values)))
        print(f"  native menu: correlation {np.max(values):.3f}")
        return
    assert "MusicAudit: normal=" in log and "playing=true" in log,track_id
    assert entry["normal"]["audio"] in log and entry["fast"]["audio"] in log,track_id
    assert "MusicAudit: queued final-lap=" in log,track_id
    assert not re.search(r"\[error|\[fatal|Unable to load music|music not found",log,re.I),track_id
    rate=11025
    wave=CODE.parent/".local"/("music-audit-"+track_id)/"music.wav"
    capture=decode(wave,rate,True)
    assert len(capture)>23*rate and np.isfinite(capture).all()
    assert .008<float(np.sqrt(np.mean(capture*capture)))<.3
    assert np.max(np.abs(capture))<.95
    positions=[]
    for mode in ("normal","fast"):
        reference=decode(OUT/entry[mode]["audio"],rate,True)[2*rate:5*rate]
        values=correlation(capture,reference)
        best=int(np.argmax(values))
        assert values[best]>.72,(track_id,mode,float(values[best]))
        positions.append(best/rate)
        print(f"  mixer {mode}: correlation {values[best]:.3f} at {best/rate:.2f}s")
        if mode=="fast" and len(capture)/rate>entry["fast"]["duration"]+22:
            # The fast arrangement must repeat at its encoded musical duration.
            first=positions[-1]
            duration=entry["fast"]["duration"]
            window=np.arange(len(values))/rate
            early=np.where(window<40,values,-1)
            first=int(np.argmax(early))/rate
            target=first+duration
            lo,hi=int((target-.25)*rate),int((target+.25)*rate)
            assert hi<len(values),(track_id,"loop capture too short")
            repeat=lo+int(np.argmax(values[lo:hi]))
            assert values[repeat]>.72,(track_id,"loop fingerprint missing",float(values[repeat]))
            assert abs(repeat/rate-first-duration)<.03,(track_id,"loop timing drift")
            print(f"  full fast loop: {repeat/rate-first:.4f}s, correlation {values[repeat]:.3f}")
    assert positions[1]>positions[0]+7,(track_id,"final-lap arrangement did not follow normal music")


def check(track_id,entry,live=False):
    spec=SCORES[track_id]
    descriptor=ET.parse(OUT/("wh_"+track_id+".music")).getroot()
    assert descriptor.get("title")==spec["title"] and descriptor.get("loop-start")=="0"
    assert descriptor.get("loop-end") is None,"Use whole-file EOF looping"
    if track_id!="menu":
        assert descriptor.get("fast")=="true" and descriptor.get("fast-loop-end") is None
        assert ET.parse(CODE/"data/tracks"/track_id/"track.xml").getroot().get("music")=="wh_"+track_id+".music"
    else:assert ET.parse(CODE/"data/stk_config.xml").getroot().find("music").get("title")=="wh_menu.music"
    for mode,info in entry.items():
        path=CODE/info["midi"]
        assert path.read_bytes()[:4]==b"MThd"
        assert hashlib.sha256(path.read_bytes()).hexdigest()==info["midi_sha256"]
        score=json.loads(path.with_suffix(".json").read_text())
        assert path.read_bytes()==midi_bytes(score)
        assert len(score["tracks"])==9 and len(score["sections"])==5
        assert sum(len(t["notes"]) for t in score["tracks"])==info["notes"]>900
        assert len({t["channel"] for t in score["tracks"]})==9
        for t in score["tracks"]:
            for start,duration,key,velocity in t["notes"]:
                assert start>=0 and duration>0 and start+duration<=score["beats"]+.0001
                assert 20<=key<=105 and 1<=velocity<=127
        expected=round(spec["bpm"]*1.17) if mode=="fast" else spec["bpm"]
        assert score["bpm"]==expected==info["bpm"]
        audio=OUT/info["audio"]
        assert hashlib.sha256(audio.read_bytes()).hexdigest()==info["audio_sha256"]
        assert descriptor.get("fast-filename" if mode=="fast" else "file")==audio.name
        probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(audio)]))["streams"][0]
        assert probe["codec_name"]=="vorbis" and probe["sample_rate"]=="44100" and probe["channels"]==2
        a=decode(audio)
        assert abs(len(a)/44100-info["duration"])<.002
        assert np.isfinite(a).all() and .04<float(np.sqrt(np.mean(a*a)))<.20
        assert np.max(np.abs(a))<.95 and np.sqrt(np.mean((a[:,0]-a[:,1])**2))>.002
        assert np.max(np.abs(a[0]-a[-1]))<.008,(track_id,mode,"loop seam")
    if live:check_live(track_id,entry)
    print(f"PASS {track_id}: original MIDI + stereo Ogg, valid map/menu binding"+("; mixer transition verified" if live and track_id!="menu" else ""))


if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--only",choices=SCORES,nargs="+");parser.add_argument("--live",action="store_true")
    args=parser.parse_args()
    manifest=json.loads((OUT/"soundtrack-manifest.json").read_text())
    assert set(manifest["scores"])==set(SCORES)
    hashes=[v["midi_sha256"] for s in manifest["scores"].values() for v in s.values()]
    assert len(hashes)==len(set(hashes))==17
    for key in args.only or SCORES:check(key,manifest["scores"][key],args.live)
