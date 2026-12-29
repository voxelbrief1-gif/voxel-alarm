"""One-off read-only breakdown of every public VoxelBrief video (Dec 30 2026).
Writes vb_breakdown.json (kept out of git; copied to private Drive). Comments: ONLY timestamps + like/reply counts, no text, no authors."""
import json, datetime as dt, os
from yt_auth import call
DATA = "https://www.googleapis.com/youtube/v3/"; ANA = "https://youtubeanalytics.googleapis.com/v2/reports"
today = dt.date.today()
ch = call(DATA + "channels", {"part": "statistics,contentDetails", "mine": "true"})["items"][0]
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]; ids = []; tok = None
while True:
    q = {"part": "contentDetails", "playlistId": up, "maxResults": 50}
    if tok: q["pageToken"] = tok
    r = call(DATA + "playlistItems", q); ids += [i["contentDetails"]["videoId"] for i in r["items"]]; tok = r.get("nextPageToken")
    if not tok or len(ids) >= 200: break
vids = []
for i in range(0, len(ids), 50):
    vids += call(DATA + "videos", {"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids[i:i+50])})["items"]
def rep(**p):
    p.setdefault("ids", "channel==MINE"); p.setdefault("startDate", "2026-11-01"); p.setdefault("endDate", today.isoformat())
    try:
        r = call(ANA, p); cols = [c["name"] for c in r.get("columnHeaders", [])]
        return [dict(zip(cols, row)) for row in r.get("rows", []) or []]
    except Exception as e:
        return {"error": str(e)[:200]}
def comment_times(vid):
    out = []; tok = None; n = 0
    while n < 10:
        q = {"part": "snippet,replies", "videoId": vid, "maxResults": 100, "order": "time", "textFormat": "plainText"}
        if tok: q["pageToken"] = tok
        try: r = call(DATA + "commentThreads", q)
        except Exception as e: return {"error": str(e)[:200]}
        for t in r.get("items", []):
            s = t["snippet"]; top = s["topLevelComment"]["snippet"]
            row = {"at": top["publishedAt"], "likes": top.get("likeCount", 0), "n_replies": s.get("totalReplyCount", 0),
                   "own": top.get("authorChannelId", {}).get("value") == ch_id, "reply_at": []}
            if row["n_replies"]:
                try:
                    rr = call(DATA + "comments", {"part": "snippet", "parentId": t["id"], "maxResults": 100})
                    row["reply_at"] = [[c["snippet"]["publishedAt"], c["snippet"].get("authorChannelId", {}).get("value") == ch_id] for c in rr.get("items", [])]
                except Exception: pass
            out.append(row)
        tok = r.get("nextPageToken"); n += 1
        if not tok: break
    return out
ch_id = call(DATA + "channels", {"part": "id", "mine": "true"})["items"][0]["id"]
res = {"generated_utc": dt.datetime.utcnow().isoformat(timespec="seconds"), "subs": ch["statistics"].get("subscriberCount"), "videos": []}
for v in vids:
    if v["status"]["privacyStatus"] != "public": continue
    vid = v["id"]; f = f"video=={vid}"; st = v.get("statistics", {})
    row = {"id": vid, "title": v["snippet"]["title"], "published": v["snippet"]["publishedAt"], "duration": v["contentDetails"]["duration"],
           "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)), "comments": int(st.get("commentCount", 0))}
    t = rep(filters=f, metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained")
    if isinstance(t, dict): t = rep(filters=f, metrics="views,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained")
    row["totals"] = t
    row["traffic"] = rep(filters=f, dimensions="insightTrafficSourceType", metrics="views", sort="-views")
    row["daily"] = rep(filters=f, dimensions="day", metrics="views", sort="day")
    row["retention"] = rep(filters=f, dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio")
    if row["views"] >= 15000 or row["comments"] >= 20: row["comment_times"] = comment_times(vid)
    res["videos"].append(row)
json.dump(res, open("vb_breakdown.json", "w"))
print(f"VB: breakdown OK, {len(res['videos'])} public videos, {sum(1 for v in res['videos'] if 'comment_times' in v)} with comment times")
