"""Free public-source opportunity discovery and campaign-brief extraction.

This module never logs in to Content Rewards or claims that a public news item
is an active paid campaign. It produces research leads that must be verified.
"""
from __future__ import annotations

import argparse
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

FEEDS = [
    "https://news.google.com/rss/search?q=" + urllib.parse.quote(q) + "&hl=en-IN&gl=IN&ceid=IN:en"
    for q in (
        'brand launch India startup product',
        'creator campaign influencer brand partnership',
        'new app launch consumer brand India',
    )
]
HEADERS = {"User-Agent": "CreatorAutomation/1.0 (public RSS research)"}
KEYWORDS = {
    "brand_or_product_launch": ("launch", "launches", "unveils", "introduces", "new product"),
    "creator_marketing_signal": ("creator", "influencer", "campaign", "partnership", "ambassador"),
    "consumer_or_app": ("app", "beauty", "fashion", "fitness", "food", "consumer", "tech"),
}


def _text(node: ET.Element, name: str) -> str:
    child = node.find(name)
    return (child.text or "").strip() if child is not None else ""


def discover(timeout: int = 20) -> list[dict]:
    """Fetch public Google News RSS feeds and rank potential research leads."""
    found: dict[str, dict] = {}
    for feed_url in FEEDS:
        request = urllib.request.Request(feed_url, headers=HEADERS)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                root = ET.fromstring(response.read())
        except Exception as exc:  # a failed feed should not hide other sources
            continue
        for item in root.findall(".//item"):
            title = _text(item, "title")
            link = _text(item, "link")
            description = re.sub(r"<[^>]+>", " ", _text(item, "description"))
            pub_date = _text(item, "pubDate")
            if not title or not link:
                continue
            haystack = (title + " " + description).lower()
            matched = [label for label, words in KEYWORDS.items()
                       if any(word in haystack for word in words)]
            score = sum(2 if label == "creator_marketing_signal" else 1 for label in matched)
            if score < 1:
                continue
            key = link.split("&")[0]
            found[key] = {
                "title": title,
                "url": link,
                "published": pub_date,
                "description": re.sub(r"\s+", " ", description).strip()[:500],
                "signals": matched,
                "research_score": score,
                "verification": "Research lead only. Confirm brand, campaign, eligibility and payment terms manually.",
            }
    return sorted(found.values(), key=lambda x: (-x["research_score"], x["title"].lower()))


RULES = [
    ("duration", r"\b\d+\s*(?:-|to)\s*\d+\s*(?:seconds?|secs?|minutes?|mins?)\b|\b\d+\s*(?:seconds?|secs?|minutes?|mins?)\b"),
    ("aspect_ratio_or_resolution", r"\b(?:9:16|16:9|1080\s*[x×]\s*1920|vertical|portrait|landscape)\b"),
    ("disclosure", r"(?:#ad\b|#sponsored\b|paid partnership|disclosure|sponsored content)"),
    ("approved_assets", r"(?:approved footage|approved assets|provided clips|use only|do not use other footage)"),
    ("music_and_audio", r"(?:music|audio|soundtrack|voice.?over|no music)"),
    ("platforms", r"(?:instagram|youtube|tiktok|facebook)"),
    ("submission_and_deadline", r"(?:submit|submission|post link|deadline|within\s+\d+\s+days?)"),
    ("eligibility_and_restrictions", r"(?:eligible|eligibility|restricted|prohibited|must not|cannot|not allowed)"),
]


def analyze_brief(text: str) -> dict:
    """Extract evidence snippets, marking absent requirements for human review."""
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]
    results = []
    for name, pattern in RULES:
        rx = re.compile(pattern, re.IGNORECASE)
        matches = [line for line in lines if rx.search(line)]
        results.append({
            "requirement": name,
            "status": "found" if matches else "not_found_review_required",
            "evidence": matches[:5],
        })
    return {
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "source_text_characters": len(text),
        "checks": results,
        "warning": "Keyword extraction only. Read the full original brief; this is not campaign approval or legal advice.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("discover")
    d.add_argument("--out", default="artifacts/opportunity-leads.json")
    a = sub.add_parser("analyze")
    a.add_argument("--brief", required=True)
    a.add_argument("--out", default="artifacts/brief-analysis.json")
    args = parser.parse_args()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    if args.command == "discover":
        payload = {"generated_at": datetime.now(timezone.utc).isoformat(),
                   "source": "Google News public RSS", "leads": discover()}
    else:
        payload = analyze_brief(Path(args.brief).read_text(encoding="utf-8"))
    Path(args.out).write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {args.out}")
    if args.command == "discover":
        print(f"Research leads: {len(payload['leads'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
