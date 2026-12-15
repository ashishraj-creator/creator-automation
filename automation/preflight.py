"""Safe publishing readiness checks. Never prints or returns secret values."""
from __future__ import annotations
import json, os, sys
GROUPS={"youtube":["YOUTUBE_CLIENT_ID","YOUTUBE_CLIENT_SECRET","YOUTUBE_REFRESH_TOKEN"],"instagram":["INSTAGRAM_ACCESS_TOKEN","INSTAGRAM_ACCOUNT_ID"],"notifications":["NOTIFICATION_WEBHOOK_URL"]}
def check():
    return {g:{"ready":all(os.environ.get(k,"").strip() for k in ks),"missing":[k for k in ks if not os.environ.get(k,"").strip()]} for g,ks in GROUPS.items()}
def main():
    result=check(); print(json.dumps(result,indent=2))
    requested=set(sys.argv[1:]) or set(GROUPS)
    return 0 if all(result[x]["ready"] for x in requested) else 1
if __name__=="__main__": raise SystemExit(main())
