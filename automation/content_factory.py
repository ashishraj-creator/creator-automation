"""Offline short-form script and vertical video draft generator.

This is deterministic template-based generation, not a hosted AI model or filmed UGC.
Use only campaign-approved source material and verify claims before publishing.
"""
from __future__ import annotations
import argparse, json, re, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HASHTAGS = "#creator #reels #shorts #branddiscovery #ugc"

def make_script(title: str, summary: str = "", angle: str = "explainer") -> dict:
    title = re.sub(r"\s+", " ", title).strip()
    summary = re.sub(r"\s+", " ", summary).strip()
    if not title:
        raise ValueError("A topic or campaign-approved product description is required")
    context = summary or "Here is the key context behind this story."
    hooks = [
        f"Here's what you should know about {title}.",
        f"Before you scroll past {title}, here's the detail that matters.",
        f"What makes {title} worth a closer look? Let's break it down."
    ]
    scenes = [
        {"time": "0-3s", "role": "hook", "voiceover": hooks[0], "overlay": title},
        {"time": "3-10s", "role": "context", "voiceover": context[:220], "overlay": "THE CONTEXT"},
        {"time": "10-22s", "role": "value", "voiceover": f"The useful takeaway: check the source, compare the details, and decide whether {title} is relevant to you.", "overlay": "WHAT TO TAKE AWAY"},
        {"time": "22-30s", "role": "close", "voiceover": "Follow for more clear, useful breakdowns. Check the original source for full details.", "overlay": "SAVE THIS • FOLLOW FOR MORE"}
    ]
    narration = " ".join(s["voiceover"] for s in scenes)
    return {
        "topic": title, "angle": angle, "duration_seconds": 30,
        "format": "9:16 vertical, 1080x1920", "hooks": hooks,
        "scenes": scenes, "voiceover_script": narration,
        "caption": f"A quick, clear breakdown of {title}. Verify the original details before making a decision.\n\n{HASHTAGS}",
        "hashtags": HASHTAGS.split(),
        "disclosure_placeholder": "Add #ad / paid partnership disclosure only when required by the campaign and applicable rules.",
        "review_required": True,
        "limitations": "Template-generated copy, not AI-generated factual research. Not campaign-approved UGC. Add licensed/approved visuals and human voiceover if needed."
    }

def _font(size: int):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"):
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def _frame(title: str, label: str, text: str, path: Path):
    im=Image.new("RGB",(1080,1920),(12,18,32)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((58,90,1022,1830),radius=42,outline=(80,180,220),width=4)
    d.text((105,160),"UGCAIVERSE  /  CREATOR DRAFT",font=_font(28),fill=(100,220,255))
    d.text((105,330),label.upper(),font=_font(34),fill=(170,190,220))
    y=520
    for line in textwrap.wrap(text,width=25)[:9]:
        d.text((105,y),line,font=_font(62),fill=(250,252,255)); y+=88
    d.text((105,1600),"REVIEW FACTS • USE APPROVED ASSETS",font=_font(25),fill=(140,210,230))
    path.parent.mkdir(parents=True,exist_ok=True); im.save(path,quality=90)

def render_script(script: dict, output: str):
    out=Path(output); out.parent.mkdir(parents=True,exist_ok=True)
    temp=out.parent/(out.stem+"_frames"); temp.mkdir(exist_ok=True)
    concat= temp/"clips.txt"
    with concat.open("w",encoding="utf-8") as f:
        for i,scene in enumerate(script["scenes"]):
            frame=temp/f"scene-{i:02d}.jpg"
            _frame(script["topic"],scene["role"],scene["overlay"]+"\n\n"+scene["voiceover"],frame)
            f.write(f"file '{frame.resolve()}'\n")
            f.write("duration 7.5\n")
        f.write(f"file '{(temp / 'scene-03.jpg').resolve()}'\n")
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-vf","scale=1080:1920,format=yuv420p","-r","30","-c:v","libx264","-preset","ultrafast","-movflags","+faststart",str(out)],check=True,capture_output=True,text=True)
    return str(out)

def main():
    p=argparse.ArgumentParser(); p.add_argument("--title",required=True); p.add_argument("--summary",default=""); p.add_argument("--out",default="out/content-draft"); a=p.parse_args()
    script=make_script(a.title,a.summary); base=Path(a.out); base.parent.mkdir(parents=True,exist_ok=True)
    script_path=base.with_suffix(".json"); script_path.write_text(json.dumps(script,indent=2,ensure_ascii=False),encoding="utf-8")
    video=render_script(script,str(base.with_suffix(".mp4")))
    print(json.dumps({"script":str(script_path),"video":video},indent=2))
if __name__=="__main__": main()
