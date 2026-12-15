"""Fail-closed YouTube and Instagram Reels publishing adapters.

This module publishes an already-rendered video. It does not generate videos or
discover Content Rewards campaigns. Never place credentials in manifests or source.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import requests

YOUTUBE_SCOPE = ["https://www.googleapis.com/auth/youtube.upload"]


def _required(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def notify(message: str, url: str | None = None) -> None:
    target = (url or os.environ.get("NOTIFICATION_WEBHOOK_URL", "")).strip()
    if not target:
        raise RuntimeError("NOTIFICATION_WEBHOOK_URL is missing")
    response = requests.post(target, json={"text": message}, timeout=30)
    response.raise_for_status()


def publish_youtube(video_path: str, title: str, description: str) -> str:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    client_id = _required("YOUTUBE_CLIENT_ID")
    client_secret = _required("YOUTUBE_CLIENT_SECRET")
    refresh_token = _required("YOUTUBE_REFRESH_TOKEN")
    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=YOUTUBE_SCOPE,
    )
    credentials.refresh(Request())
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    body = {
        "snippet": {"title": title[:100], "description": description, "categoryId": "22"},
        "status": {"privacyStatus": os.environ.get("YOUTUBE_PRIVACY_STATUS", "public")},
    }
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True)
    result = youtube.videos().insert(part="snippet,status", body=body, media_body=media).execute()
    video_id = result.get("id")
    if not video_id:
        raise RuntimeError("YouTube API did not return a video ID")
    return f"https://www.youtube.com/watch?v={video_id}"


def publish_instagram_reel(video_url: str, caption: str) -> str:
    account_id = _required("INSTAGRAM_ACCOUNT_ID")
    token = _required("INSTAGRAM_ACCESS_TOKEN")
    version = os.environ.get("META_GRAPH_VERSION", "v22.0")
    base = f"https://graph.facebook.com/{version}"
    response = requests.post(
        f"{base}/{account_id}/media",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "access_token": token,
        },
        timeout=60,
    )
    response.raise_for_status()
    creation_id = response.json().get("id")
    if not creation_id:
        raise RuntimeError("Instagram did not return a media container ID")

    # Meta processes the remote video asynchronously.
    deadline = time.time() + int(os.environ.get("IG_PROCESSING_TIMEOUT_SECONDS", "600"))
    while time.time() < deadline:
        status_response = requests.get(
            f"{base}/{creation_id}",
            params={"fields": "status_code", "access_token": token},
            timeout=30,
        )
        status_response.raise_for_status()
        status = status_response.json().get("status_code")
        if status == "FINISHED":
            break
        if status == "ERROR":
            raise RuntimeError("Instagram video processing failed")
        time.sleep(10)
    else:
        raise TimeoutError("Instagram video processing timed out")

    publish_response = requests.post(
        f"{base}/{account_id}/media_publish",
        data={"creation_id": creation_id, "access_token": token},
        timeout=60,
    )
    publish_response.raise_for_status()
    media_id = publish_response.json().get("id")
    if not media_id:
        raise RuntimeError("Instagram did not return a published media ID")
    # The API does not always return a permalink immediately; fetch it.
    permalink_response = requests.get(
        f"{base}/{media_id}",
        params={"fields": "permalink", "access_token": token},
        timeout=30,
    )
    permalink_response.raise_for_status()
    return permalink_response.json().get("permalink") or f"https://www.instagram.com/reel/{media_id}/"


def publish_manifest(path: str) -> dict[str, str]:
    manifest_path = Path(path)
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest not found: {path}")
    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    video_file = str(manifest.get("video_file", "")).strip()
    video_url = str(manifest.get("video_url", "")).strip()
    title = str(manifest.get("title", "")).strip()
    caption = str(manifest.get("caption", "")).strip()
    description = str(manifest.get("description", caption)).strip()
    platforms = manifest.get("platforms", [])
    if not video_file or not Path(video_file).is_file():
        raise RuntimeError("Manifest video_file must point to an existing rendered video")
    if "instagram" in platforms and not video_url.startswith("https://"):
        raise RuntimeError("Manifest video_url must be a publicly accessible HTTPS URL when publishing to Instagram")
    if not title or not caption or not isinstance(platforms, list) or not platforms:
        raise RuntimeError("Manifest requires title, caption and a non-empty platforms list")
    unknown = set(platforms) - {"youtube", "instagram"}
    if unknown:
        raise RuntimeError(f"Unsupported platforms: {sorted(unknown)}")

    links: dict[str, str] = {}
    if "youtube" in platforms:
        links["youtube"] = publish_youtube(video_file, title, description)
    if "instagram" in platforms:
        links["instagram"] = publish_instagram_reel(video_url, caption)
    message = "Publication complete:\n" + "\n".join(f"{k}: {v}" for k, v in links.items())
    if os.environ.get("NOTIFICATION_WEBHOOK_URL", "").strip():
        notify(message)
    else:
        print("Publication succeeded, but notification was skipped: NOTIFICATION_WEBHOOK_URL is not configured.")
    return links


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m automation.publishing path/to/manifest.json")
        return 2
    links = publish_manifest(sys.argv[1])
    print(json.dumps(links, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
