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

# Convenience groups used by scheduled workflows.
ALIASES = {
    "ugc": ("youtube", "instagram", "video_generation"),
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
    valid_groups = set(GROUPS) | set(ALIASES)
    unknown = requested - valid_groups
    if unknown:
        print("Unknown readiness group(s): " + ", ".join(sorted(unknown)), file=sys.stderr)
        return 2

    expanded = set()
    for group in requested:
        expanded.update(ALIASES.get(group, (group,)))
    return 0 if all(result[group]["ready"] for group in expanded) else 1


if __name__ == "__main__":
    raise SystemExit(main())
