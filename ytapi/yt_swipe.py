"""Read-only pull for the Shorts swipe study: totals + engaged views, traffic, day views, country, retention. Numbers never printed (public repo)."""
import json, datetime as dt, re, os
from concurrent.futures import ThreadPoolExecutor
from yt_auth import call, token
DATA="https://www.googleapis.com/youtube/v3/"; ANA="https://youtubeanalytics.googleapis.com/v2/reports"
token()
ch=call(DATA+"channels",{"part":"id,snippet,statistics,contentDetails","mine":"true"})["items"][0]
up=ch["contentDetails"]["relatedPlaylists"]["uploads"]; ids=[];pt=None
while True:
    p={"part":"contentDetails","playlistId":up,"maxResults":50}
    if pt:p["pageToken"]=pt
    r=call(DATA+"playlistItems",p); ids+=[i["contentDetails"]["videoId"] for i in r["items"]]; pt=r.get("nextPageToken")
    if not pt or len(ids)>=150: break
vids=[]
for i in range(0,len(ids),50): vids+=call(DATA+"videos",{"part":"snippet,statistics,contentDetails,status","id":",".join(ids[i:i+50])})["items"]
def rep(**p):
    p.update({"ids":"channel==MINE","startDate":"2026-09-01","endDate":dt.date.today().isoformat()})
    try:
        r=call(ANA,p); c=[x["name"] for x in r.get("columnHeaders",[])]; return [dict(zip(c,w)) for w in r.get("rows") or []]
    except Exception as e: return {"error":str(e)[:200]}
def one(v):
    f="video=="+v["id"]; o={"id":v["id"],"title":v["snippet"]["title"],"published":v["snippet"]["publishedAt"],"duration":v["contentDetails"]["duration"],"public":v["statistics"]}
    o["totals"]=rep(filters=f,metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained")
    o["traffic"]=rep(filters=f,dimensions="insightTrafficSourceType",metrics="views,engagedViews,averageViewDuration",sort="-views")
    o["days"]=rep(filters=f,dimensions="day",metrics="views,engagedViews")
    o["country"]=rep(filters=f,dimensions="country",metrics="views,averageViewPercentage",sort="-views",maxResults=6)
    o["retention"]=rep(filters=f,dimensions="elapsedVideoTimeRatio",metrics="audienceWatchRatio,relativeRetentionPerformance")
    return o
pubv=[v for v in vids if v["status"]["privacyStatus"]=="public"][:60]
with ThreadPoolExecutor(5) as ex: out=list(ex.map(one,pubv))
json.dump({"generated_utc":dt.datetime.utcnow().isoformat(),"channel":ch["snippet"]["title"],"videos":out},open("yt_swipe.json","w"))
print("VB: swipe pull OK,",len(out),"videos,",sum(isinstance(o["retention"],list) and len(o["retention"])>50 for o in out),"with a curve")
