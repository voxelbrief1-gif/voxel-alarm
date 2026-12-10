import re, os, json, statistics, datetime as dt, urllib.request, urllib.parse
KEY=os.environ["YOUTUBE_API_KEY"]; CH=os.environ.get("CHANNEL_ID","UC-L887lbfM2DsW5RoH--Jew")
HOOK=os.environ.get("DISCORD_WEBHOOK"); HIST="yt_history.json"; REP="yt_report.md"
def api(path,**p):
    p["key"]=KEY
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/"+path+"?"+urllib.parse.urlencode(p),timeout=30) as r: return json.load(r)
now=dt.datetime.now(dt.timezone.utc)
ch=api("channels",part="statistics,contentDetails",id=CH)["items"][0]
up=ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids=[i["contentDetails"]["videoId"] for i in api("playlistItems",part="contentDetails",playlistId=up,maxResults=50)["items"]]
vids=api("videos",part="snippet,statistics,contentDetails",id=",".join(ids))["items"]
H=json.load(open(HIST)) if os.path.exists(HIST) else {"snaps":[],"alerted":{}}
snap={"t":now.isoformat(),"subs":int(ch["statistics"]["subscriberCount"]),"views":int(ch["statistics"]["viewCount"]),
      "v":{x["id"]:[int(x["statistics"].get("viewCount",0)),int(x["statistics"].get("likeCount",0)),int(x["statistics"].get("commentCount",0))] for x in vids}}
H["snaps"].append(snap); H["snaps"]=H["snaps"][-700:]
def at(vid,hours_ago):
    tgt=now-dt.timedelta(hours=hours_ago); best=None
    for s in H["snaps"]:
        if vid in s["v"]:
            t=dt.datetime.fromisoformat(s["t"])
            if t<=tgt: best=s
    return best["v"][vid][0] if best else None
rows=[]; alerts=[]
for x in vids:
    vid=x["id"]; pub=dt.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z","+00:00"))
    age=(now-pub).total_seconds()/3600; v,l,c=snap["v"][vid]
    v3=at(vid,3); vel=(v-v3)/3 if v3 is not None else None
    prev=[s["v"][vid] for s in H["snaps"][:-1] if vid in s["v"]]
    newc=c-(prev[-1][2] if prev else c)
    rows.append((age,vid,x["snippet"]["title"][:48],v,l,c,vel,v/max(age,1)))
    if newc>0: alerts.append(f"NEW COMMENTS +{newc} on '{x['snippet']['title'][:40]}' ({vid}): reply within the hour")
rows.sort()
done=[r for r in rows if r[0]>=24]; med=statistics.median([r[3] for r in done[:8]]) if len(done)>=3 else None
for age,vid,t,v,l,c,vel,vph in rows:
    key=None
    if age<6 and v<40 and age>=1.5: key=("slow",f"SLOW START (age {age:.1f}h, {v} views): check title/thumbnail, share link now")
    elif vel is not None and vel>=25 and age<48: key=("hot",f"TAKING OFF ({vel:.0f} views/h now, {v} total): promote now + make a follow-up Short on the same topic")
    elif age>=24 and med and v<0.5*med and age<72: key=("weak",f"BELOW AVERAGE ({v} vs median {med:.0f} at >24h): note the hook/topic as weaker")
    if key and H["alerted"].get(vid+key[0]) is None:
        H["alerted"][vid+key[0]]=now.isoformat(); alerts.append(f"{key[1]} - '{t}' ({vid})")
def secs(d):
    m=re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",d); h,mi,sc=[int(g or 0) for g in m.groups()]; return h*3600+mi*60+sc
sv=sum(int(x["statistics"].get("viewCount",0)) for x in vids if secs(x["contentDetails"]["duration"])<=60 and (now-dt.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z","+00:00"))).days<=90)
subs=int(ch["statistics"]["subscriberCount"])
MON=["","## Monetization progress (public numbers)",f"- Subscribers: {subs} / 500 early access ({subs*100//500}%) / 1000 full ({subs*100//1000}%)",f"- Shorts views, last 90 days (public, Shorts up to 60 s, last 50 uploads): {sv:,} / 3,000,000 early access / 10,000,000 full",f"- Watch hours: not in the public API, check Studio"]
day=[s for s in H["snaps"] if (now-dt.datetime.fromisoformat(s["t"])).total_seconds()>=23*3600]
d_subs=snap["subs"]-day[-1]["subs"] if day else None; d_views=snap["views"]-day[-1]["views"] if day else None
L=[f"# VoxelBrief YouTube report (UTC {now:%Y-%m-%d %H:%M})",f"Subs {snap['subs']} (24h change: {d_subs}), channel views {snap['views']} (24h change: {d_views})","",
"| age h | video | views | likes | comments | views/h now | avg views/h |","|---|---|---|---|---|---|---|"]
for age,vid,t,v,l,c,vel,vph in rows[:12]: L.append(f"| {age:.0f} | {t} ({vid}) | {v} | {l} | {c} | {'-' if vel is None else f'{vel:.1f}'} | {vph:.1f} |")
L+=MON+["","## Alerts"]+(["- "+a for a in alerts] if alerts else ["- none"])
open(REP,"w").write("\n".join(L)); json.dump(H,open(HIST,"w"))
print("\n".join(L))
if alerts and HOOK:
    try:
        req=urllib.request.Request(HOOK,data=json.dumps({"content":"**YT tracker**\n"+"\n".join("- "+a for a in alerts)[:1800]}).encode(),headers={"Content-Type":"application/json","User-Agent":"vb"})
        urllib.request.urlopen(req,timeout=15)
    except Exception as e: print("discord fail",e)
