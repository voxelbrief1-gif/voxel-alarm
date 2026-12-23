"""Read-only: list the authorised channel's latest uploads. Public log, so titles only for public videos."""
import collections
from yt_auth import call
D = "https://www.googleapis.com/youtube/v3/"
ch = call(D + "channels", {"part": "snippet,contentDetails,statistics", "mine": "true"})["items"][0]
print("VB: channel", ch["snippet"]["title"], ch["id"], "| subs", ch["statistics"].get("subscriberCount"), "| videos", ch["statistics"].get("videoCount"))
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
import os, re
if os.environ.get("ALL"):
    ids, tok = [], None
    while True:
        q = {"part": "contentDetails", "playlistId": up, "maxResults": 50}
        if tok: q["pageToken"] = tok
        r = call(D + "playlistItems", q); ids += [i["contentDetails"]["videoId"] for i in r["items"]]; tok = r.get("nextPageToken")
        if not tok: break
else:
    ids = [i["contentDetails"]["videoId"] for i in call(D + "playlistItems", {"part": "contentDetails", "playlistId": up, "maxResults": 15})["items"]]
vids = []
for k in range(0, len(ids), 50):
    vids += call(D + "videos", {"part": "snippet,status,statistics,contentDetails", "id": ",".join(ids[k:k+50])})["items"]
def secs(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or ""); return sum(int(x or 0) * f for x, f in zip(m.groups(), (3600, 60, 1))) if m else 0
cnt = collections.Counter()
for v in vids:
    st = v["status"]; p = st["privacyStatus"]; sched = st.get("publishAt")
    k = "scheduled" if (p == "private" and sched) else p; cnt[k] += 1
    name = v["snippet"]["title"] if p == "public" else "(not public yet)"
    print(f"VB: {v['id']} | {k}{' at ' + sched if sched else ''} | {v['snippet']['publishedAt'][:10]} | {secs(v['contentDetails'].get('duration'))}s | views {v['statistics'].get('viewCount', '0')} | {name}")
print("VB: latest", len(vids), "uploads:", dict(cnt))
