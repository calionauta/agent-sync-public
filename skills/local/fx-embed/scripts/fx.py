#!/usr/bin/env python3
"""FxEmbed public API CLI: X/Twitter + Bluesky. stdlib only, no auth."""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request

FX = {"x": "https://api.fxtwitter.com/2", "bsky": "https://api.fxbsky.app/2"}

def get(url, tries=3):
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": "fx-cli/1.0", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r), None
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            try:
                data = json.loads(body)
            except Exception:
                data = None
            last = (e.code, data or body[:500])
            if e.code in (404, 500) and i < tries - 1:
                time.sleep(0.8 * (i + 1)); continue
            return None, last
        except Exception as e:
            last = (0, str(e))
            if i < tries - 1:
                time.sleep(0.8 * (i + 1)); continue
            return None, last
    return None, last

def xid(s):
    m = re.search(r"/status/(\d+)", s) or re.fullmatch(r"(\d+)", s)
    if not m: sys.exit("need a tweet id or status URL")
    return m.group(1)

def bsky_path(s):
    s = s.strip().lstrip("@")
    m = re.search(r"bsky\.app/profile/([^/]+)/post/([^/?#]+)", s)
    if m: return f"{m.group(1)}/{m.group(2)}"
    if "/" in s: return s
    sys.exit("need <handle-or-did>/<rkey> or a bsky.app post URL")

def resolve_did(actor):
    if actor.startswith("did:"): return actor
    url = "https://public.api.bsky.app/xrpc/com.atproto.identity.resolveHandle?handle=" + urllib.parse.quote(actor)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "fx-cli/1.0"}), timeout=10) as r:
            return json.load(r).get("did")
    except Exception:
        return None

def main(argv):
    if len(argv) < 3 or argv[1] not in FX:
        print(__doc__ or "usage: fx x|bsky <command> ...", file=sys.stderr); return 2
    net, cmd, args = argv[1], argv[2], argv[3:]
    base = FX[net]
    if net == "x":
        if cmd == "status": path = f"/status/{xid(args[0])}"
        elif cmd == "thread": path = f"/thread/{xid(args[0])}"
        elif cmd == "conversation": path = f"/conversation/{xid(args[0])}"
        elif cmd == "reposts": path = f"/status/{xid(args[0])}/reposts"
        elif cmd == "quotes": path = f"/status/{xid(args[0])}/quotes"
        elif cmd == "user": path = f"/profile/{args[0].lstrip('@')}"
        elif cmd == "trends": path = "/trends"
        else: sys.exit("unknown x command: " + cmd)
        data, err = get(base + path)
    else:
        if cmd in ("status", "thread", "conversation"):
            pair = bsky_path(args[0])
            actor, rkey = pair.split("/", 1)
            path = f"/{cmd}/{actor}/{rkey}"
            data, err = get(base + path)
            if err and err[0] == 404:
                did = resolve_did(actor)
                if did and did != actor:
                    data, err = get(f"{base}/{cmd}/{did}/{rkey}")
        elif cmd in ("user", "statuses", "followers", "following"):
            actor = args[0].lstrip("@")
            seg = "profile" if cmd in ("user", "statuses") else "profile"
            tail = "" if cmd in ("user", "followers", "following") else "/statuses"
            if cmd == "followers": tail = "/followers"
            if cmd == "following": tail = "/following"
            data, err = get(f"{base}/{seg}/{actor}{tail}")
        elif cmd == "trends":
            data, err = get(base + "/trends")
        else: sys.exit("unknown bsky command: " + cmd)
    if err:
        print(json.dumps({"ok": False, "http": err[0], "error": err[1]}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
