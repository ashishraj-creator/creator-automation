"""Zero-cost short-form draft factory using public RSS feeds and local rendering.

It creates reviewable vertical MP4 drafts. It does not claim to create human-shot UGC.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import textwrap
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

import requests
from PIL import Image, ImageDraw, ImageFont

FEEDS = [
    ("India startups and brands", "startup brand launch India"),
    ("New consumer brands", "new consumer brand launch"),
    ("Global startups", "emerging startup brand launch"),
    ("Creator economy", "creator economy brand launch"),
]
RSS = "https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"


def parse_rss(xml_text: str, category: str) -> list[dict[str, str]]:
    root = ET.fromstring(xml_text)
    items = []
    for node in root.findall("./channel/item"):
        title = html.unescape((node.findtext("title") or "").strip())
        link = (node.findtext("link") or "").strip()
        description = html.unescape(re.sub(r"<[^>]+>", " ", node.findtext("description") or ""))
        description = re.sub(r"\s+", " ", description).strip()
        if title and link:
            items.append({"title": title, "link": link, "description": description[:400], "category": category})
    return items


def discover(limit: int = 10) -> list[dict[str, str]]:
    found: list[dict[str, str]] = []
    seen: set[str] = set()
    for category, query in FEEDS:
        url = RSS.format(query=urllib.parse.quote(query))
        response = requests.get(url, timeout=25, headers={"User-Agent": "CreatorAutomation/1.0"})
        response.raise_for_status()
        for item in parse_rss(response.text, category):
            key = item["title"].casefold()
            if key not in seen:
                seen.add(key)
                found.append(item)
                if len(found) >= limit:
                    return found
    return found


def _font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render_card(item: dict[str, str], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    width, height = 1080, 1920
    image = Image.new("RGB", (width, height), (16, 22, 36))
    draw = ImageDraw.Draw(image)
    # Subtle geometric background, generated locally without external assets.
    for y in range(0, height, 8):
        shade = 22 + int(18 * y / height)
        draw.line((0, y, width, y), fill=(12, shade, min(65, shade + 24)), width=8)
    draw.rounded_rectangle((70, 130, 1010, 1790), radius=42, outline=(95, 160, 210), width=4)
    draw.text((120, 220), "BRAND RADAR  /  DAILY DISCOVERY", font=_font(34, True), fill=(130, 220, 255))
    draw.text((120, 340), item["category"].upper(), font=_font(30), fill=(190, 205, 220))
    title = item["title"]
    lines = textwrap.wrap(title, width=27)
    y = 560
    for line in lines[:7]:
        draw.text((120, y), line, font=_font(64, True), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
        y += 90
    summary = item.get("description") or "A developing story worth tracking. Check the source for the full context."
    y = max(y + 70, 1200)
    for line in textwrap.wrap(summary[:240], width=48)[:5]:
        draw.text((120, y), line, font=_font(32), fill=(220, 230, 240))
        y += 48
    draw.text((120, 1580), "Source: open the linked article before relying on details.", font=_font(24), fill=(170, 190, 205))
    draw.text((120, 1660), "UGCAIVERSE  •  DISCOVERY DRAFT", font=_font(28, True), fill=(130, 220, 255))
    image.save(output, quality=92)


def render_video(item: dict[str, str], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    still = output.with_suffix(".jpg")
    render_card(item, still)
    command = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(still), "-t", "18",
        "-vf", "scale=1080:1920,format=yuv420p", "-r", "30",
        "-c:v", "libx264", "-preset", "ultrafast", "-movflags", "+faststart",
        str(output),
    ]
    subprocess.run(command, check=True, capture_output=True, text=True)
    still.unlink(missing_ok=True)


def build_batch(output_dir: str = "out/daily", limit: int = 10) -> list[dict[str, str]]:
    items = discover(limit=limit)
    results = []
    for index, item in enumerate(items, start=1):
        slug = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")[:55] or f"story-{index}"
        video = Path(output_dir) / f"{index:02d}-{slug}.mp4"
        render_video(item, video)
        results.append({**item, "video_file": str(video)})
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    Path(output_dir, "manifest.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return results


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="out/daily")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    rows = build_batch(args.output, max(1, min(args.limit, 10)))
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    return 0 if rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
