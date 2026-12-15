"""Fail-closed readiness checks. Reports presence only and never prints secret values."""
from __future__ import annotations

import json
import os
import sys

GROUPS = {
    "youtube": [
        "YOUTUBE_CLIENT_ID",
        "YOUTUBE_CLIENT_SECRET",
        "YOUTUBE_REFRESH_TOKEN",
    ],
    "instagram": [
        "INSTAGRAM_ACCESS_TOKEN",
        "INSTAGRAM_ACCOUNT_ID",
    ],
    "notifications": [
        "NOTIFICATION_WEBHOOK_URL",
    ],
    "campaign": [
        "CONTENT_REWARDS_BRIEF_VERIFIED",
        "CONTENT_REWARDS_BRIEF_FILE",
    ],
    "video_generation": [
        "VIDEO_PROVIDER_API_KEY",
        "VIDEO_PROVIDER_NAME",
    ],
}


def check() -> dict:
    report = {}
    for group, names in GROUPS.items():
        missing = [name for name in names if not os.environ.get(name, "").strip()]
        report[group] = {
            "ready": not missing,
            "missing": missing,
        }
    return report


def main() -> int:
    result = check()
    print(json.dumps(result, indent=2))
    requested = set(sys.argv[1:]) or set(GROUPS)
    unknown = requested - set(GROUPS)
    if unknown:
        print("Unknown readiness group(s): " + ", ".join(sorted(unknown)), file=sys.stderr)
        return 2
    return 0 if all(result[group]["ready"] for group in requested) else 1


if __name__ == "__main__":
    raise SystemExit(main())
