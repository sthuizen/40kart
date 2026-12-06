"""Build a chaptered listening reel from the original, in-game score masters."""
import json
from pathlib import Path
import subprocess
from create_faction_music import SCORES,CODE,OUT,CACHE


if __name__=="__main__":
    order=["menu"]+[key for key in SCORES if key!="menu"]
    segment=12
    crossfade=.65
    command=["ffmpeg","-v","error","-y"]
    filters=[]
    chapters=[]
    metadata=";FFMETADATA1\ntitle=Tiny Wheels, Big Galaxy - Original Score Preview\nartist=sthuizen's Warhammer Kart mod\n"
    for i,key in enumerate(order):
        command.extend(["-ss","8","-t",str(segment),"-i",str(OUT/("wh_"+key+".ogg"))])
        filters.append(f"[{i}:a]asetpts=PTS-STARTPTS[a{i}]")
        start=round(i*(segment-crossfade)*1000)
        end=round((i*(segment-crossfade)+segment)*1000)
        title=SCORES[key]["faction"]+" - "+SCORES[key]["title"]
        metadata+=f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={start}\nEND={end}\ntitle={title}\n"
        chapters.append(dict(start_seconds=start/1000,title=title))
    for i in range(1,len(order)):
        left="a0" if i==1 else "mix"+str(i-1)
        filters.append(f"[{left}][a{i}]acrossfade=d={crossfade}:c1=tri:c2=tri[mix{i}]")
    filters.append(f"[mix{len(order)-1}]alimiter=limit=0.90:level=false[preview]")
    meta=CACHE/"preview-metadata.txt";meta.write_text(metadata)
    command.extend(["-i",str(meta),"-filter_complex",";".join(filters),"-map","[preview]","-map_metadata",str(len(order)),
        "-map_chapters",str(len(order)),"-c:a","libmp3lame","-q:a","2",str(CODE/"mods/previews/faction-soundtrack-preview.mp3")])
    subprocess.run(command,check=True)
    (CODE/"mods/previews/faction-soundtrack-preview.json").write_text(json.dumps(chapters,indent=2)+"\n")
    print("Created 103-second, nine-theme preview with chapter titles")
