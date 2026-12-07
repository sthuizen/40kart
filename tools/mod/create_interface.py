"""Build the original 40-K(art) brand, complete native skin and icon family.

Uses the existing STK skin contract (including its nine-slice dimensions) and
original SVG sources. Runtime images are rasterized with Inkscape.
"""
from pathlib import Path
import html
import json
import math
import random
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image

CODE=Path(__file__).resolve().parents[2]
SKIN=CODE/"data/skins/40kart"
ICONS=SKIN/"data/gui/icons"
SOURCE=CODE/"mods/source/interface"
BRAND=CODE/"data/warhammer/ui"
for p in (SKIN,ICONS,SOURCE,BRAND):p.mkdir(parents=True,exist_ok=True)
C={"bg":"#101923","panel":"#1b2a35","light":"#30434c","brass":"#b89959","darkbrass":"#625438",
   "ink":"#081118","text":"#eee3c8","cyan":"#70d9de","red":"#a04c43","disabled":"#54616a"}


def svg(name,body,size=(256,256),target=None):
    w,h=size
    path=SOURCE/(name+".svg")
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>\n')
    target=target or ICONS/(name+".png")
    subprocess.run(["inkscape",str(path),"--export-filename="+str(target)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return target


def wheel(cx=128,cy=128,r=68,color=None):
    color=color or C["brass"]
    body=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["ink"]}" stroke="{color}" stroke-width="10"/>'
    for i in range(8):
        a=i*math.tau/8
        body+=f'<path d="M{cx+math.cos(a)*r*.25} {cy+math.sin(a)*r*.25} {cx+math.cos(a)*r*.8} {cy+math.sin(a)*r*.8}" stroke="{color}" stroke-width="5"/>'
    body+=f'<circle cx="{cx}" cy="{cy}" r="{r*.17}" fill="{C["cyan"]}"/>'
    return body


def icon_art(kind,label="",focus=False):
    edge=C["cyan"] if focus else C["brass"]
    body=f'<path d="M40 12h176l28 28v176l-28 28H40l-28-28V40Z" fill="{C["bg"]}" stroke="{edge}" stroke-width="7"/>'
    body+=f'<path d="M44 28h168M28 45v166M228 45v166M44 228h168" stroke="{C["darkbrass"]}" stroke-width="2"/>'
    for x in (34,222):
        for y in (34,222):body+=f'<circle cx="{x}" cy="{y}" r="4" fill="{edge}"/>'
    stroke=f'fill="none" stroke="{C["text"]}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"'
    if kind=="race":
        body+=wheel(128,120,67)
        body+=f'<path d="m91 63 36-23 37 23m-68 105 31 21 31-21" {stroke}/>'
    elif kind=="circuit":
        body+=f'<path d="M80 164C35 137 49 73 95 68h66c51 0 62 68 17 95l-29 18H99Z" {stroke}/>'
        for i in range(8):
            a=i*math.tau/8
            body+=f'<circle cx="{128+math.cos(a)*70}" cy="{126+math.sin(a)*55}" r="8" fill="{C["cyan"]}"/>'
        body+=f'<path d="M116 101h30v42h-30z" fill="{edge}"/>'
    elif kind=="multi":
        for x in (82,174):
            body+=f'<path d="M{x-27} 158v-49q0-43 27-43t27 43v49Z" fill="{C["panel"]}" stroke="{edge}" stroke-width="7"/>'
            body+=f'<path d="M{x-21} 111h42v16h-42Z" fill="{C["cyan"]}"/>'
        body+=f'<path d="M128 56v128" stroke="{C["text"]}" stroke-width="3"/>'
    elif kind=="options":
        body+=wheel(128,124,64)
        for i in range(8):
            a=i*math.tau/8
            x,y=128+math.cos(a)*76,124+math.sin(a)*76
            body+=f'<rect x="{x-9}" y="{y-9}" width="18" height="18" fill="{edge}" transform="rotate({i*45} {x} {y})"/>'
    elif kind=="audio":
        body+=f'<path d="M65 103h25l40-32v109l-40-32H65Z" fill="{edge}"/><path d="M151 94q40 30 0 60m24-80q67 50 0 100" {stroke}/>'
    elif kind=="video":
        body+=f'<rect x="55" y="61" width="146" height="108" rx="8" {stroke}/><path d="M104 189h48m-24-19v19" {stroke}/>'
        body+=f'<path d="m91 134 24-29 24 16 25-33" fill="none" stroke="{edge}" stroke-width="7"/>'
    elif kind=="controls":
        body+=f'<path d="M72 91q-19 9-24 65t43 7l18-16h38l18 16q48 48 43-7t-24-65Z" {stroke}/><path d="M75 108v36m-18-18h36" {stroke}/><circle cx="166" cy="119" r="9" fill="{edge}"/><circle cx="189" cy="141" r="9" fill="{C["cyan"]}"/>'
    elif kind=="flag":
        body+=f'<path d="M83 187V63h102v74H83" {stroke}/>'
        for i in range(4):
            for j in range(3):
                if (i+j)%2:body+=f'<rect x="{88+i*22}" y="{68+j*21}" width="22" height="21" fill="{edge}"/>'
    elif kind=="quit":
        body+=f'<path d="M128 55v72m-34-51a63 63 0 1 0 68 0" {stroke}/>'
    elif kind=="energy":
        body+=f'<path d="m141 45-69 91h49l-11 62 77-106h-50Z" fill="{C["cyan"]}" stroke="{edge}" stroke-width="6"/>'
    elif kind=="clock":
        body+=f'<circle cx="128" cy="132" r="64" {stroke}/><path d="M128 88v47l31 20M108 44h40m-20 0v22" {stroke}/>'
    elif kind=="target":
        body+=f'<circle cx="128" cy="128" r="59" {stroke}/><circle cx="128" cy="128" r="26" stroke="{edge}" stroke-width="9" fill="none"/><path d="M128 45v41m0 84v41M45 128h41m84 0h41" {stroke}/>'
    elif kind=="soccer":
        body+=f'<circle cx="128" cy="128" r="69" {stroke}/><path d="m128 95 32 23-12 38h-40l-12-38Z" fill="{edge}"/><path d="m128 95 0-34m32 57 33-8m-45 46 20 25m-60-25-20 25m8-63-33-8" {stroke}/>'
    elif kind=="back":
        body+=f'<path d="m117 67-58 57 58 57m-52-57h128" {stroke}/>'
    elif kind=="check":
        body+=f'<path d="m66 124 38 38 86-87" {stroke}/>'
    elif kind=="lock":
        body+=f'<rect x="72" y="106" width="112" height="80" rx="7" fill="{C["panel"]}" stroke="{edge}" stroke-width="8"/><path d="M92 105V88q0-39 36-39t36 39v17" {stroke}/><circle cx="128" cy="141" r="12" fill="{C["cyan"]}"/>'
    elif kind=="helmet":
        body+=f'<path d="M70 178v-66q0-53 58-53t58 53v66l-38 18h-40Z" fill="{C["panel"]}" stroke="{edge}" stroke-width="8"/><path d="M79 116h98v19H79Z" fill="{C["cyan"]}"/><path d="M112 161h32m-16-10v31" {stroke}/>'
    elif kind=="question":
        body+=f'<path d="M99 91q4-33 38-29t24 43l-30 27v17" {stroke}/><circle cx="131" cy="176" r="7" fill="{edge}"/>'
    elif kind=="trophy":
        body+=f'<path d="M90 62h76v42q0 52-38 52t-38-52Zm-3 14H60v24q0 27 33 27m76-51h27v24q0 27-33 27m-35 30v29m-31 4h62" {stroke}/>'
    elif kind=="network":
        body+=f'<circle cx="128" cy="125" r="64" {stroke}/><ellipse cx="128" cy="125" rx="28" ry="64" {stroke}/><path d="M65 125h126M77 91h102M77 159h102" {stroke}/>'
    else:
        body+=f'<path d="M77 57h102v137H77Z" fill="{C["panel"]}" stroke="{edge}" stroke-width="7"/><path d="M94 81h68M94 99h68M94 117h41M94 151h68M94 169h43" stroke="{C["text"]}" stroke-width="6"/>'
    if label:
        body+=f'<text x="128" y="225" text-anchor="middle" font-family="Liberation Sans" font-weight="bold" font-size="22" fill="{C["text"]}">{html.escape(label)}</text>'
    return body


def panel(element,index):
    kind,state=element.get("type"),element.get("state","")
    original=(CODE/"data/skins/common" if element.get("common")=="y" else CODE/"data/skins/classic")/element.get("image")
    with Image.open(original) as image:w,h=image.size
    focused=any(s in state for s in ("focus","down","selected"))
    disabled="deactivated" in state
    edge=C["disabled"] if disabled else C["cyan"] if focused else C["brass"]
    fill=C["light"] if focused else C["panel"]
    border=max(1,min(4,min(w,h)//12))
    body=f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{min(7,min(w,h)//5)}" fill="{fill}" fill-opacity=".97" stroke="{edge}" stroke-width="{border}"/>'
    if "checkbox" in kind:
        if "checked" in state and "unchecked" not in state:
            body+=f'<path d="M{w*.22} {h*.48} {w*.43} {h*.71} {w*.80} {h*.26}" fill="none" stroke="{C["cyan"]}" stroke-width="{max(2,w*.10)}"/>'
    elif "arrow" in kind or "sort" in kind:
        direction=-1 if "left" in kind else 1
        if "sort" in kind:
            pts=f'{w*.25},{h*.65} {w*.5},{h*.3} {w*.75},{h*.65}' if "up" in kind else f'{w*.25},{h*.35} {w*.5},{h*.7} {w*.75},{h*.35}'
        else:pts=f'{w*(.5+direction*.2)},{h*.5} {w*(.5-direction*.15)},{h*.2} {w*(.5-direction*.15)},{h*.8}'
        body+=f'<polygon points="{pts}" fill="{C["text"]}"/>'
    elif "rating" in kind:
        body+=wheel(w/2,h/2,min(w,h)*.32,edge)
    elif kind.startswith("spinner"):
        # The native spinner draws its arrows from the left/right slices of
        # this texture; separate arrow widget images aren't used here.
        center_fill = fill
        gradient = ""
        if kind == "spinner_rainbow":
            gradient='<defs><linearGradient id="rainbow">'+''.join(f'<stop offset="{i/6}" stop-color="{c}"/>' for i,c in enumerate(("#ef6666","#e5cd65","#72cf7c","#70d9de","#698be1","#b782de","#ef6666")))+'</linearGradient></defs>'
            center_fill="url(#rainbow)"
        body=gradient+f'<rect x="93" y="7" width="70" height="114" rx="8" fill="{center_fill}" stroke="{edge}" stroke-width="5"/>'
        for points in ("25,64 82,18 82,110", "231,64 174,18 174,110"):
            body+=f'<polygon points="{points}" fill="{C["disabled"] if disabled else C["text"]}" stroke="{edge}" stroke-width="6" stroke-linejoin="round"/>'
    else:
        margin=min(8,min(w,h)*.18)
        body+=f'<path d="M{margin} {margin}H{w-margin}M{margin} {h-margin}H{w-margin}" stroke="{C["darkbrass"]}" stroke-width="1"/>'
        if w>50 and h>35:
            for x in (margin,w-margin):
                for y in (margin,h-margin):body+=f'<circle cx="{x}" cy="{y}" r="1.7" fill="{edge}"/>'
    if kind=="progress" and state=="fill":body=f'<rect width="{w}" height="{h}" fill="{C["cyan"]}"/>'
    filename=f'panel-{index:02}-{kind}-{state or "neutral"}.png'
    svg(filename[:-4],body,(w,h),SKIN/filename)
    element.attrib.pop("common",None)
    element.set("image",filename)


def build():
    # Native widget geometry comes from the established nine-slice contract.
    original=(CODE/"data/skins/classic/stkskin.xml").read_text()
    root=ET.fromstring(re.sub(r"&(?!amp;|lt;|gt;|quot;|apos;|#)","&amp;",original))
    root.attrib=dict(base_theme_name="40-K(art)",variant_name="Command Deck",author="sthuizen's kart mod")
    for i,element in enumerate(root.findall("element")):
        if element.get("type")=="background":
            element.attrib.pop("common",None);element.set("image","background.jpg")
            element.set("horizontal-cut","true");element.set("vertical-cut","true")
        else:panel(element,i)
    for color in root.findall("color"):
        kind,state=color.get("type"),color.get("state","")
        key="text"
        if kind in ("brighttext","emphasis_text"):key="cyan" if state=="focused" else "brass"
        elif "background" in kind or kind=="tips_background":key="ink"
        elif kind=="text_field":key="panel" if "background" in state else "text"
        elif kind=="font":key="text" if state!="bottom" else "brass"
        elif kind=="list_red":key="red"
        elif kind=="list_blue":key="cyan"
        c=C[key]
        for axis,offset in zip(("r","g","b"),(1,3,5)):color.set(axis,str(int(c[offset:offset+2],16)))
    fontdir=SKIN/"data/ttf";fontdir.mkdir(parents=True,exist_ok=True)
    for name in ("LiberationSans-Regular.ttf","LiberationSans-Bold.ttf"):
        shutil.copy2(Path("/usr/share/fonts/liberation")/name,fontdir/name)
    font_license=Path("/usr/share/licenses/ttf-liberation/LICENSE").read_text()
    (fontdir/"LICENSE").write_text("\n".join(line.rstrip() for line in font_license.splitlines()).rstrip()+"\n")
    ET.SubElement(root,"advanced",normal_ttf="LiberationSans-Regular.ttf",digit_ttf="LiberationSans-Bold.ttf")
    ET.indent(root);ET.ElementTree(root).write(SKIN/"stkskin.xml",encoding="utf-8",xml_declaration=True)
    rng=random.Random(4040)
    bg='<defs><radialGradient id="b"><stop stop-color="#23333e"/><stop offset="1" stop-color="#0a1018"/></radialGradient></defs><rect width="1920" height="1080" fill="url(#b)"/>'
    for i in range(150):
        bg+=f'<circle cx="{rng.randrange(1920)}" cy="{rng.randrange(1080)}" r="{rng.choice((.7,1,1.5))}" fill="#a8bbc2" opacity="{rng.uniform(.06,.28):.2f}"/>'
    for side in (0,1):
        x=side*1920
        bg+=f'<path d="M{x} 0h{150 if not side else -150}v1080H{x}" fill="#0c141c" opacity=".7"/>'
    for y in (38,1042):bg+=f'<path d="M38 {y}h1844" stroke="{C["darkbrass"]}" stroke-width="2"/>'
    for x in (38,1882):bg+=f'<path d="M{x} 38v1004" stroke="{C["darkbrass"]}" stroke-width="2"/>'
    for x in range(180,1800,130):
        bg+=f'<path d="M{x} 1080l{(960-x)*.25} -210" stroke="#32424a" stroke-width="1" opacity=".32"/>'
    bg+=f'<path d="M160 912h1600M130 987h1660" stroke="#354750" stroke-width="1" opacity=".35"/>'
    temp=svg("background",bg,(1920,1080),SKIN/"background.png")
    with Image.open(temp) as image:image.convert("RGB").save(SKIN/"background.jpg",quality=93)
    temp.unlink()
    logo=f'<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#f8e7bd"/><stop offset=".5" stop-color="#ccac68"/><stop offset="1" stop-color="#846438"/></linearGradient></defs><path d="M90 55h1420l45 45v208l-45 35H90l-45-35V100Z" fill="#0d1721" stroke="#9d814b" stroke-width="8"/>'
    logo+='<text x="800" y="273" text-anchor="middle" font-family="Liberation Sans" font-weight="bold" font-size="255" letter-spacing="-11" fill="url(#g)" stroke="#0a1118" stroke-width="3">40-K(art)</text>'
    logo+=f'<text x="800" y="387" text-anchor="middle" font-family="Liberation Sans" font-weight="bold" font-size="31" letter-spacing="10" fill="{C["text"]}">TINY WHEELS. BIG GALAXY.</text>'
    svg("logo",logo,(1600,420),ICONS/"logo.png")
    shutil.copy2(ICONS/"logo.png",ICONS/"logo_slim.png")
    shutil.copy2(ICONS/"logo.png",BRAND/"logo.png")
    app=icon_art("race","")
    svg("app-icon",app,(256,256),BRAND/"app-icon.png")
    for size in (16,32,48,64,128,256,512,1024):
        with Image.open(BRAND/"app-icon.png") as image:
            image.resize((size,size),Image.Resampling.LANCZOS).save(CODE/"data"/f"40kart_{size}.png")
    mapping={"menu_race":"race","menu_story":"circuit","menu_multi":"multi","menu_online":"network","menu_addons":"circuit",
        "main_options":"options","main_help":"question","main_about":"slate","main_quit":"quit","tutorial":"helmet","crown":"trophy",
        "gp_copy":"trophy","gpeditor":"circuit","options_general":"options","options_display":"video","options_video":"video",
        "options_audio":"audio","options_ui":"slate","options_players":"multi","options_input":"controls","options_language":"network",
        "back":"back","green_check":"check","red_mark":"quit","track_random":"circuit","gp_new":"circuit","kart_random":"helmet",
        "random_kart":"helmet","random_kart_icon":"helmet","random_kart_focused":"helmet","lock":"lock","locked":"lock","gift":"slate",
        "banana":"slate","story_mode_book":"circuit","mass":"helmet","main_race":"race","lap_flag":"flag","cup_gold":"trophy",
        "cup_silver":"trophy","cup_bronze":"trophy","race_giveup":"quit","help":"question","pause":"slate","restart":"circuit"}
    for path in (CODE/"data/gui/icons").glob("mode_*.png"):mapping[path.stem]="circuit" if "time" in path.stem or "lap" in path.stem else "race"
    for path in (CODE/"data/gui/icons").glob("kart_class*.png"):mapping[path.stem]="helmet"
    for path in (CODE/"data/gui/icons").glob("difficulty_*.png"):mapping[path.stem]="helmet"
    mapping.update(mode_normal="flag",mode_tt="clock",mode_laptrial="clock",mode_ftl="trophy",
        mode_3strikes="target",mode_weapons="target",mode_soccer="soccer",mode_ghost="helmet",
        mode_easter="circuit",speed="race",power="energy",gui_lock="check",mystery_unlock="helmet",challenge="circuit")
    for name,kind in mapping.items():
        label={"difficulty_easy":"I","difficulty_medium":"II","difficulty_hard":"III","difficulty_best":"IV"}.get(name,"")
        svg(name,icon_art(kind,label),target=ICONS/(name+".png"))
        if name.startswith("menu_"):svg(name+"_focus",icon_art(kind,label,True),target=ICONS/(name+"_focus.png"))
    for target,source in {"gift":"bonus-box","banana":"banana","nitro":"nitro-small"}.items():
        shutil.copy2(CODE/"data/gui/icons"/("wh40k-"+source+".png"),ICONS/(target+".png"))
    # Match the existing HUD's alpha silhouettes and texture dimensions.
    import numpy as np
    for name in ("speedback","speedfore","gauge_full","gauge_empty","gauge_full_bright"):
        source=CODE/"data/gui/icons"/(name+".png")
        if not source.exists():continue
        image=Image.open(source).convert("RGBA");a=np.array(image)
        luminance=a[:,:,:3].mean(axis=2)/255
        if name=="speedfore" or "full" in name:
            lo,hi=np.array([26,88,98]),np.array([116,224,230])
        else:lo,hi=np.array([9,18,27]),np.array([154,126,72])
        a[:,:,:3]=(lo+(hi-lo)*luminance[:,:,None]).astype(np.uint8)
        Image.fromarray(a).save(ICONS/(name+".png"))
    manifest={"name":"40-K(art)","skin":"40kart","sources":"mods/source/interface","icons":sorted(p.name for p in ICONS.glob("*.png")),
        "skin_images":len(root.findall("element")),"palette":C,"roster":"data/warhammer/roster.xml"}
    (BRAND/"interface-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    (SKIN/"ASSET-CREDITS.txt").write_text("40-K(art) Command Deck skin and vector icon artwork: sthuizen's kart mod, CC BY-SA 4.0.\nNative skin layout adapted from STK Classic by Dakal and Marianne Gagnon (CC BY-SA 3.0+).\nHUD alpha silhouettes adapted from STK's existing GUI assets; underlying attribution retained in data/gui/icons/licenses.txt.\nFonts: Liberation Sans, SIL Open Font License; see data/skins/40kart/data/ttf/LICENSE.\nOriginal hero racers, vehicles and requisition/plasma/mine icons: the faction kart mod; CC BY-SA 4.0.\nWarhammer is a Games Workshop property. Unofficial fan project, built on SuperTuxKart.\n")
    print("INTERFACE READY",len(manifest["icons"]),"icons;",manifest["skin_images"],"skinned elements")


if __name__=="__main__":build()
