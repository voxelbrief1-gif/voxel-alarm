"""Read-only: list the authorised channel's latest uploads. Public log, so titles only for public videos."""
import collections
from yt_auth import call
D = "https://www.googleapis.com/youtube/v3/"
ch = call(D + "channels", {"part": "snippet,contentDetails,statistics", "mine": "true"})["items"][0]
print("VB: channel", ch["snippet"]["title"], ch["id"], "| subs", ch["statistics"].get("subscriberCount"), "| videos", ch["statistics"].get("videoCount"))
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [i["contentDetails"]["videoId"] for i in call(D + "playlistItems", {"part": "contentDetails", "playlistId": up, "maxResults": 15})["items"]]
vids = call(D + "videos", {"part": "snippet,status,statistics", "id": ",".join(ids)})["items"] if ids else []
cnt = collections.Counter()
for v in vids:
    st = v["status"]; p = st["privacyStatus"]; sched = st.get("publishAt")
    k = "scheduled" if (p == "private" and sched) else p; cnt[k] += 1
    name = v["snippet"]["title"] if p == "public" else "(not public yet)"
    print(f"VB: {v['id']} | {k}{' at ' + sched if sched else ''} | views {v['statistics'].get('viewCount', '0')} | {name}")
print("VB: latest", len(vids), "uploads:", dict(cnt))
