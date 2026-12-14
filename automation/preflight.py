"""Fail-closed configuration checks for creator workflows."""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    name: str
    configured: bool
    detail: str


def _present(name: str) -> bool:
    return bool(os.environ.get(name, "").strip())


def checks_for(mode: str) -> list[Check]:
    if mode == "ugc":
        required = [
            "VIDEO_PROVIDER_API_KEY",
            "VIDEO_PROVIDER_NAME",
            "YOUTUBE_CLIENT_ID",
            "YOUTUBE_CLIENT_SECRET",
            "YOUTUBE_REFRESH_TOKEN",
            "INSTAGRAM_ACCESS_TOKEN",
            "INSTAGRAM_ACCOUNT_ID",
            "NOTIFICATION_WEBHOOK_URL",
        ]
        return [
            Check(key, _present(key), "configured" if _present(key) else "missing")
            for key in required
        ]

    if mode == "campaign":
        required = [
            "VIDEO_PROVIDER_API_KEY",
            "VIDEO_PROVIDER_NAME",
            "NOTIFICATION_WEBHOOK_URL",
        ]
        results = [
            Check(key, _present(key), "configured" if _present(key) else "missing")
            for key in required
        ]
        verified = os.environ.get("CONTENT_REWARDS_BRIEF_VERIFIED", "").lower() == "true"
        brief_path = os.environ.get("CONTENT_REWARDS_BRIEF_FILE", "").strip()
        brief_exists = bool(brief_path and os.path.isfile(brief_path))
        results.extend([
            Check("CONTENT_REWARDS_BRIEF_VERIFIED", verified,
                  "verified" if verified else "live campaign brief not verified"),
            Check("CONTENT_REWARDS_BRIEF_FILE", brief_exists,
                  "brief file found" if brief_exists else "verified brief file missing"),
        ])
        return results

    raise ValueError("mode must be 'ugc' or 'campaign'")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m automation.preflight [ugc|campaign]")
        return 2
    results = checks_for(sys.argv[1])
    print(f"Preflight: {sys.argv[1]}")
    for item in results:
        print(f"- [{'OK' if item.configured else 'BLOCKED'}] {item.name}: {item.detail}")
    blocked = [item for item in results if not item.configured]
    if blocked:
        print(f"\nSTOPPED: {len(blocked)} requirement(s) are not ready. Nothing was generated or published.")
        return 1
    print("\nConfiguration preflight passed. Provider-specific generation and publishing adapters are not implemented yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
