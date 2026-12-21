"""Daily analytics pull for the authorised channel (YouTube Data + Analytics APIs, free).
Writes yt_analytics.json (kept OUT of git: repo is public; uploaded as a workflow artifact)."""
import json, datetime as dt, sys, os
from yt_auth import call
DATA = "https://www.googleapis.com/youtube/v3/"; ANA = "https://youtubeanalytics.googleapis.com/v2/reports"
N = int(os.environ.get("YT_N_VIDEOS", "12")); OUT = os.environ.get("YT_OUT", "yt_analytics.json")
today = dt.date.today(); start = "2026-11-01"; end = today.isoformat()
ch = call(DATA + "channels", {"part": "id,snippet,statistics,contentDetails", "mine": "true"})["items"][0]
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [i["contentDetails"]["videoId"] for i in call(DATA + "playlistItems", {"part": "contentDetails", "playlistId": up, "maxResults": 50})["items"]]
vids = call(DATA + "videos", {"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids)})["items"]
def rep(**p):
    p.setdefault("ids", "channel==MINE"); p.setdefault("startDate", start); p.setdefault("endDate", end)
    try:
        r = call(ANA, p); cols = [c["name"] for c in r.get("columnHeaders", [])]
        return [dict(zip(cols, row)) for row in r.get("rows", []) or []]
    except Exception as e:
        return {"error": str(e)[:300]}
out = {"generated_utc": dt.datetime.utcnow().isoformat(timespec="seconds"), "channel": {"id": ch["id"], "title": ch["snippet"]["title"],
       "subs": ch["statistics"].get("subscriberCount"), "views": ch["statistics"].get("viewCount")},
       "note": "Analytics lag 1-3 days. CTR/impressions are not in this API (Studio or Reporting API).", "videos": []}
out["channel_last28"] = rep(startDate=(today - dt.timedelta(days=28)).isoformat(), metrics="views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost")
out["channel_traffic_last28"] = rep(startDate=(today - dt.timedelta(days=28)).isoformat(), dimensions="insightTrafficSourceType", metrics="views,estimatedMinutesWatched", sort="-views")
for v in vids[:N]:
    vid = v["id"]; f = f"video=={vid}"
    pub = v["snippet"].get("publishedAt"); sched = v["status"].get("publishAt")
    row = {"id": vid, "title": v["snippet"]["title"], "published": pub, "privacy": v["status"]["privacyStatus"], "publishAt": sched,
           "duration": v["contentDetails"]["duration"], "public_stats": v.get("statistics", {})}
    if v["status"]["privacyStatus"] == "public":
        row["totals"] = rep(filters=f, metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained")
        row["traffic"] = rep(filters=f, dimensions="insightTrafficSourceType", metrics="views,averageViewDuration", sort="-views")
        row["search_terms"] = rep(filters=f + ";insightTrafficSourceType==YT_SEARCH", dimensions="insightTrafficSourceDetail", metrics="views", sort="-views", maxResults=15)
        row["retention"] = rep(filters=f, dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio,relativeRetentionPerformance")
    out["videos"].append(row)
json.dump(out, open(OUT, "w"), indent=1)
ok = [v for v in out["videos"] if isinstance(v.get("totals"), list)]
errs = [v["id"] for v in out["videos"] if any(isinstance(v.get(k), dict) and "error" in v[k] for k in ("totals", "traffic", "search_terms", "retention"))]
# public repo: log only counts, never the numbers
print(f"VB: analytics OK, {len(out['videos'])} videos, {len(ok)} with analytics, {len(errs)} with errors")
