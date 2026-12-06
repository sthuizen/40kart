"""Make menu thumbnails and a contact sheet from verified native captures."""
import json
from pathlib import Path
import shutil
import subprocess
from PIL import Image,ImageDraw,ImageFont,ImageOps
from faction_tracks import TRACKS

CODE=Path(__file__).resolve().parents[2]
PREVIEWS=CODE/"mods/previews"
SELECTION={"ork_scrapyard":3,"eldar_spirit_garden":1,"necron_tombway":2,
           "chaos_warpforge":1,"tau_orbital_port":1,"guard_supply_depot":1,"sisters_convent":1}


def crop(image):
    w,h=image.size
    # Retain the road, driver and architecture; remove the profiling HUD.
    image=image.crop((int(w*220/1024),int(h*140/768),w,int(h*570/768)))
    return ImageOps.fit(image,(800,450),method=Image.Resampling.LANCZOS)


if __name__=="__main__":
    cards=[("Ultramarines","Macragge Motor Pool",crop(Image.open(PREVIEWS/"macragge-outpost-start.jpg").convert("RGB")),"#507ac1")]
    for track_id,theme in TRACKS.items():
        paths=json.loads((CODE.parent/"logs"/(track_id+"-captures.json")).read_text())
        image=crop(Image.open(paths[SELECTION[track_id]]).convert("RGB"))
        path=PREVIEWS/(track_id+"-cover.jpg")
        image.save(path,quality=92)
        shutil.copy2(path,CODE/"data/tracks"/track_id/"faction-cover.jpg")
        cards.append((theme["faction"],theme["name"],image,theme["trim"]))
    sheet=Image.new("RGB",(1040,1408),"#141a22")
    draw=ImageDraw.Draw(sheet)
    font_path=subprocess.check_output(["fc-match","-f","%{file}","sans"],text=True).strip()
    title_font=ImageFont.truetype(str(font_path),22)
    small_font=ImageFont.truetype(str(font_path),15)
    for i,(faction,title,image,color) in enumerate(cards):
        x,y=16+(i%2)*520,14+(i//2)*352
        draw.text((x,y),faction.upper(),font=small_font,fill=color)
        draw.text((x,y+21),title,font=title_font,fill="#f3f0e7")
        sheet.paste(ImageOps.fit(image,(504,284)),(x,y+55))
    sheet.save(PREVIEWS/"faction-tracks.jpg",quality=93)
    print("Updated seven native menu thumbnails and faction-tracks.jpg")
