"""On-demand reference pull: top videos for queries (title, description start, tags, length, views, age) + our own last uploads. Uses YOUTUBE_API_KEY."""
import os, sys, json, re, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
KEY = os.environ["YOUTUBE_API_KEY"]; OUR = os.environ.get("CHANNEL_ID", "UC-L887lbfM2DsW5RoH--Jew")
def g(path, **p):
    p["key"] = KEY
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(p), timeout=30) as r: return json.load(r)
def dur(s):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or ""); h, mi, se = [int(x or 0) for x in m.groups()] if m else (0, 0, 0)
    return h * 3600 + mi * 60 + se
def details(ids):
    out = []
    for i in range(0, len(ids), 50):
        for v in g("videos", part="snippet,contentDetails,statistics", id=",".join(ids[i:i+50])).get("items", []):
            s, st = v["snippet"], v.get("statistics", {})
            out.append({"id": v["id"], "ch": s["channelTitle"], "title": s["title"], "pub": s["publishedAt"][:10],
                        "sec": dur(v["contentDetails"]["duration"]), "views": int(st.get("viewCount", 0)),
                        "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0)),
                        "tags": s.get("tags", [])[:25], "desc": s.get("description", "")[:600]})
    return out
res = {}
after = (datetime.now(timezone.utc) - timedelta(days=int(os.environ.get("DAYS", "35")))).strftime("%Y-%m-%dT%H:%M:%SZ")
for q in [x.strip() for x in os.environ["QUERIES"].split("|") if x.strip()]:
    ids = [it["id"]["videoId"] for it in g("search", part="id", q=q, type="video", order="viewCount", publishedAfter=after, maxResults=15, regionCode="US", relevanceLanguage="en").get("items", [])]
    res[q] = sorted(details(ids), key=lambda x: -x["views"])
up = g("channels", part="contentDetails", id=OUR)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [it["contentDetails"]["videoId"] for it in g("playlistItems", part="contentDetails", playlistId=up, maxResults=10)["items"]]
res["_OURS"] = details(ids)
json.dump(res, open("refs_out.json", "w"), indent=1, ensure_ascii=False)
for q, vs in res.items():
    print("\n#####", q)
    for v in vs:
        print("\n[%s] %s | %s | %ss | %s views | %s likes | %s cmts | %s" % (v["id"], v["title"], v["ch"], v["sec"], v["views"], v["likes"], v["comments"], v["pub"]))
        print("  TAGS:", ", ".join(v["tags"]))
        print("  DESC:", v["desc"].replace("\n", " / ")[:400])
