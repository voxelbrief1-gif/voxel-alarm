"""Daily competitor tracker for VoxelBrief.
Reads YOUTUBE_API_KEY from env, writes competitors.md (and ids_cache.json).
Uses ~3 quota units per channel (free quota is 10,000/day)."""
import json, os, re, statistics, sys, urllib.parse, urllib.request
from datetime import datetime, timezone

KEY = os.environ.get("YOUTUBE_API_KEY", "")
API = "https://www.googleapis.com/youtube/v3/"
PER_CHANNEL = 10
# Edit this list any time: channel id (UC...), @handle, or video:VIDEOID.
COMPETITORS = [
    ("VoxelBrief (us)", "UC-L887lbfM2DsW5RoH--Jew"),
    ("JorRaptor", "@JorRaptor"),
    ("Spawn Wave", "@SpawnWave"),
    ("GameLinked", "@GameLinked"),
    ("Kreek", "@Kreek"),
    ("FNNews", "UCo7ct8ezcgQrg97JQpqlUTA"),
    ("The Stream Scape", "UCMYj537f7ubbqv-n8uNkKbw"),
    ("Vexey", "video:07sC327hoqQ"),
    ("NorZZa", "@NorZZa"),
    ("ZOROisLIVE", "@ZOROisLIVE"),
    ("Kyroc", "@Kyroc"),
    ("Frank The Tank", "@FrankTheTank"),
    ("ChizzyBTW", "@ChizzyBTW"),
]
CACHE = "ids_cache.json"


def get(endpoint, **params):
    params["key"] = KEY
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def resolve(ref, cache):
    if ref.startswith("UC"):
        return ref
    if ref in cache:
        return cache[ref]
    if ref.startswith("video:"):
        items = get("videos", part="snippet", id=ref[6:]).get("items") or []
        if not items:
            return None
        cache[ref] = items[0]["snippet"]["channelId"]
        return cache[ref]
    data = get("channels", part="id", forHandle=ref)
    items = data.get("items") or []
    if not items:
        return None
    cache[ref] = items[0]["id"]
    return cache[ref]


def seconds(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def fmt_dur(sec):
    return f"{sec // 60}:{sec % 60:02d}"


def clean(t):
    return (t or "").replace("|", "/").replace("\n", " ").strip()


def main():
    if not KEY:
        sys.exit("YOUTUBE_API_KEY missing")
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    now = datetime.now(timezone.utc)
    out = [f"# Competitor tracker\n\nUpdated {now:%Y-%m-%d %H:%M} UTC. Last {PER_CHANNEL} uploads per channel. "
           "x = views compared with that channel's median of these uploads. Short = 3 min or less.\n"]
    all_vids, problems = [], []
    for name, ref in COMPETITORS:
        try:
            cid = resolve(ref, cache)
            if not cid:
                problems.append(f"{name}: handle {ref} not found")
                continue
            ch = get("channels", part="snippet,statistics,contentDetails", id=cid)["items"][0]
            st = ch["statistics"]
            uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
            pl = get("playlistItems", part="contentDetails", playlistId=uploads, maxResults=PER_CHANNEL)
            ids = [i["contentDetails"]["videoId"] for i in pl.get("items", [])]
            vids = get("videos", part="snippet,statistics,contentDetails", id=",".join(ids)).get("items", []) if ids else []
        except Exception as e:  # keep going for other channels
            problems.append(f"{name}: {e}")
            continue
        rows = []
        for v in vids:
            sn, vs = v["snippet"], v.get("statistics", {})
            views = int(vs.get("viewCount", 0))
            pub = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            hours = max((now - pub).total_seconds() / 3600, 1)
            sec = seconds(v["contentDetails"].get("duration"))
            rows.append({"name": name, "id": v["id"], "title": clean(sn["title"]), "views": views,
                         "vph": views / hours, "pub": pub, "sec": sec, "short": sec <= 180,
                         "tags": sn.get("tags", [])[:12],
                         "desc1": clean((sn.get("description") or "").split("\n")[0])[:140],
                         "comments": int(vs.get("commentCount", 0))})
        med = statistics.median([r["views"] for r in rows]) if rows else 0
        for r in rows:
            r["x"] = r["views"] / med if med else 0
        all_vids += rows
        shorts = sum(r["short"] for r in rows)
        out.append(f"\n## {name}\n\n{int(st.get('subscriberCount', 0)):,} subs, {int(st.get('viewCount', 0)):,} total views, "
                   f"{st.get('videoCount')} videos. Last {len(rows)}: {shorts} Shorts, {len(rows) - shorts} longs.\n")
        out.append("| Posted (UTC) | Type | Len | Views | x | Title |\n|---|---|---|---|---|---|")
        for r in rows:
            out.append(f"| {r['pub']:%m-%d %H:%M} | {'Short' if r['short'] else 'Long'} | {fmt_dur(r['sec'])} | "
                       f"{r['views']:,} | {r['x']:.1f} | [{r['title']}](https://youtu.be/{r['id']}) |")
        out.append("\nTags and first description line:\n")
        for r in rows:
            out.append(f"- {r['title'][:60]}: tags {', '.join(r['tags']) or 'none'}. Desc: {r['desc1'] or 'empty'}")
    week = [r for r in all_vids if (now - r["pub"]).days < 7 and not r["name"].endswith("(us)")]
    top = sorted(week, key=lambda r: r["x"], reverse=True)[:15]
    head = ["\n## Breakouts this week (highest x, all competitors)\n",
            "| Channel | Type | Views | x | Title |\n|---|---|---|---|---|"]
    head += [f"| {r['name']} | {'Short' if r['short'] else 'Long'} | {r['views']:,} | {r['x']:.1f} | "
             f"[{r['title']}](https://youtu.be/{r['id']}) |" for r in top]
    out[1:1] = head
    if problems:
        out.append("\n## Problems\n\n" + "\n".join(f"- {p}" for p in problems))
    open("competitors.md", "w").write("\n".join(out) + "\n")
    json.dump(cache, open(CACHE, "w"), indent=1)
    print(f"ok: {len(all_vids)} videos, {len(problems)} problems")


if __name__ == "__main__":
    main()
