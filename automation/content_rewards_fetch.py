"""Fetch public, non-locked text from a Content Rewards campaign page."""
from __future__ import annotations
import argparse
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ALLOWED_HOSTS = {"contentrewards.com", "www.contentrewards.com"}
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; CreatorAutomation/1.0)"}

class VisibleText(HTMLParser):
    BLOCKED = {"script", "style", "noscript", "svg"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in self.BLOCKED:
            self.hidden += 1
        elif tag in {"p", "div", "section", "article", "h1", "h2", "h3", "li", "br"}:
            self.parts.append("\\n")
    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in self.BLOCKED and self.hidden:
            self.hidden -= 1
        elif tag in {"p", "div", "section", "article", "h1", "h2", "h3", "li"}:
            self.parts.append("\\n")
    def handle_data(self, data):
        if not self.hidden and data.strip():
            self.parts.append(data.strip())
    def text(self):
        return re.sub(r"\\n[ \\t]*\\n+", "\\n", "\\n".join(self.parts)).strip()

def fetch_campaign(url: str, timeout: int = 25) -> str:
    parsed = urlsplit((url or "").strip())
    if parsed.scheme != "https" or not parsed.hostname or parsed.hostname.lower() not in ALLOWED_HOSTS:
        raise ValueError("Only HTTPS Content Rewards campaign URLs are accepted.")
    if not parsed.path.startswith("/c/campaigns/"):
        raise ValueError("The URL must point to a Content Rewards campaign.")
    request = Request(url, headers=HEADERS)
    with urlopen(request, timeout=timeout) as response:
        final = urlsplit(response.geturl())
        if final.scheme != "https" or not final.hostname or final.hostname.lower() not in ALLOWED_HOSTS:
            raise ValueError("Campaign page redirected outside Content Rewards.")
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Campaign page is unexpectedly large.")
    parser = VisibleText()
    parser.feed(raw.decode("utf-8", errors="replace"))
    text = parser.text()
    if len(text) < 180 or "campaign" not in text.lower():
        raise RuntimeError("The campaign page did not expose enough public text. It may require JavaScript, login, or joining the campaign. Locked creator-only content was not accessed.")
    return text[:30000]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    content = fetch_campaign(args.url)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(content, encoding="utf-8")
    print("Fetched public campaign page text. Locked creator-only content is not accessed.")

if __name__ == "__main__":
    main()
