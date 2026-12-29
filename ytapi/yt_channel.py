"""Channel settings audit. Read-only except mode=channel_set.
MODE=channel  : own channel (OAuth): branding, sections, playlists, trailer, last videos' settings, YPP progress -> channel_<name>.json (Drive only, never the log)
MODE=channel_refs : public settings of the channels behind VIDS (API key) -> log + pictures artifact
MODE=channel_set  : JOB = repo path of a JSON {"expect": {...old values...}, "set": {...}} ; updates brandingSettings.channel, reads back"""
import os, json, sys, re, datetime as dt, urllib.request, urllib.parse
D = "https://www.googleapis.com/youtube/v3/"; UP = "https://www.googleapis.com/upload/youtube/v3/channelBanners/insert"; ANA = "https://youtubeanalytics.googleapis.com/v2/reports"
mode = os.environ["MODE"]; name = os.environ.get("CHANNEL", "voxelbrief")
def secs(d):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or ""); return sum(int(x or 0) * f for x, f in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0
def pic(url, path):
    try:
        os.makedirs("pics", exist_ok=True); open("pics/" + path, "wb").write(urllib.request.urlopen(url, timeout=60).read())
    except Exception as e: print("pic failed", path, str(e)[:80])
if mode == "channel_refs":
    K = os.environ["YOUTUBE_API_KEY"]
    def get(ep, **p):
        p["key"] = K; return json.load(urllib.request.urlopen(D + ep + "?" + urllib.parse.urlencode(p), timeout=60))
    ids = [v.strip() for v in os.environ["VIDS"].split(",") if v.strip()]
    seen = []
    for v in get("videos", part="snippet", id=",".join(ids))["items"]:
        if v["snippet"]["channelId"] not in seen: seen.append(v["snippet"]["channelId"])
    for c in get("channels", part="snippet,statistics,contentDetails,brandingSettings,status", id=",".join(seen))["items"]:
        s = c["snippet"]; b = c.get("brandingSettings", {}); bc = b.get("channel", {}); st = c["statistics"]; cid = c["id"]
        print(f"\n### {s['title']} | {s.get('customUrl')} | {cid} | made {s['publishedAt'][:10]} | country {s.get('country')} | subs {st.get('subscriberCount')} | videos {st.get('videoCount')} | views {st.get('viewCount')}")
        print("about:", json.dumps(s.get("description", "")[:900], ensure_ascii=False)); print("keywords:", (bc.get("keywords") or "NONE")[:400])
        print("trailer:", bc.get("unsubscribedTrailer") or "NONE", "| banner:", "yes" if b.get("image", {}).get("bannerExternalUrl") else "NO", "| defaultLanguage", bc.get("defaultLanguage"))
        pic(s["thumbnails"]["high"]["url"], cid + "_pic.jpg")
        if b.get("image", {}).get("bannerExternalUrl"): pic(b["image"]["bannerExternalUrl"] + "=w1707", cid + "_banner.jpg")
        try:
            pl = get("playlists", part="snippet,contentDetails", channelId=cid, maxResults=50)["items"]
            print("playlists", len(pl), [(p["snippet"]["title"][:50], p["contentDetails"]["itemCount"]) for p in pl][:8])
            se = get("channelSections", part="snippet,contentDetails", channelId=cid)["items"]
            print("home sections:", [(x["snippet"]["type"], x["snippet"].get("title", "")) for x in se])
            up = get("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=12)["items"]
            for v in get("videos", part="snippet,statistics,contentDetails,status", id=",".join(i["contentDetails"]["videoId"] for i in up))["items"]:
                z = v["snippet"]; print(f"  {v['id']} {z['publishedAt'][:16]} {secs(v['contentDetails']['duration'])}s views {v['statistics'].get('viewCount')} cat {z.get('categoryId')} lang {z.get('defaultLanguage')}/{z.get('defaultAudioLanguage')} tags {len(z.get('tags', []))} cap {v['contentDetails'].get('caption')} desc {len(z.get('description',''))} | {z['title'][:80]}")
        except Exception as e: print("partly unread:", str(e)[:120])
    # contact sheet: every picture at 160, 48 and 24 px (24 is about what a Shorts viewer sees), banner cut to the phone-safe area
    from PIL import Image, ImageDraw
    import glob, zipfile, subprocess
    own = {"UC-L887lbfM2DsW5RoH--Jew": "OURS VoxelBrief", "UCavG0YJXc25KSWhZY2IG7vw": "OURS Playnox"}
    for c in get("channels", part="snippet,brandingSettings", id=",".join(own))["items"]:
        pic(c["snippet"]["thumbnails"]["high"]["url"].split("=")[0] + "=s0", c["id"] + "_pic.jpg"); pic(c["brandingSettings"]["image"]["bannerExternalUrl"] + "=s0", c["id"] + "_banner.jpg")
    r = subprocess.run(["rclone", "cat", "vbdrive:VB_analytics/meta_profiles.json"], capture_output=True, text=True)
    for a, d in (json.loads(r.stdout) if r.stdout else {}).items():
        u = d.get("profile_picture_url") or ((d.get("picture") or {}).get("data") or {}).get("url")
        if u: own[a] = "OURS " + a; pic(u, a + "_pic.jpg")
        if (d.get("cover") or {}).get("source"): pic(d["cover"]["source"], a + "_banner.jpg")
    ids = list(own) + [c for c in seen]
    W = Image.new("RGB", (900, 170 * len(ids)), "white"); dr = ImageDraw.Draw(W)
    for n, c in enumerate(ids):
        y = 170 * n + 5; dr.text((5, y), own.get(c, c), fill="black")
        try:
            im = Image.open("pics/" + c + "_pic.jpg").convert("RGB"); x = 5
            for z in (130, 48, 24): W.paste(im.resize((z, z), Image.LANCZOS), (x, y + 15)); x += z + 10
        except Exception as e: print("no pic", c)
        try:
            b = Image.open("pics/" + c + "_banner.jpg").convert("RGB"); w, h = b.size
            if abs(w / h - 16 / 9) < 0.05: b = b.crop((int(w * .198), int(h * .353), int(w * .802), int(h * .647)))
            b.thumbnail((620, 150)); W.paste(b, (250, y + 5))
        except Exception as e: dr.text((250, y + 40), "no banner", fill="red")
    W.save("contact.jpg", quality=88)
    with zipfile.ZipFile("ours.zip", "w") as zf:
        for c in own:
            for f in glob.glob("pics/" + c + "_*.jpg"): zf.write(f, os.path.basename(f))
    for f in ("contact.jpg", "ours.zip"): subprocess.run(["rclone", "copyto", f, "vbdrive:VB_analytics/channel_" + f, "-q"])
    sys.exit()
from yt_auth import call as call1
import time
def call(*a, **k):
    for n in range(5):
        try: return call1(*a, **k)
        except RuntimeError as e:
            if n == 4 or not any(f"-> {c}" in str(e) for c in ((404, 409, 500, 503) if mode == "channel_playlists" else (500, 503))): raise
            time.sleep(6)
ch = call(D + "channels", {"part": "snippet,statistics,contentDetails,brandingSettings,status,localizations", "mine": "true"})["items"][0]
want = {"voxelbrief": "UC-L887lbfM2DsW5RoH--Jew", "playnox": "UCavG0YJXc25KSWhZY2IG7vw"}[name]
if ch["id"] != want: print("VB STOP: token is for another channel"); sys.exit(1)
if mode == "channel_banner":
    # text input = jpg name in the private Drive folder VB_covers, banner_<first 12 of sha256>.jpg ; keeps the old banner on Drive, sets the new one, touches no other setting
    import subprocess, hashlib
    f = os.environ["VIDS"].strip()
    if not re.fullmatch(r"banner_[0-9a-f]{12}\.jpg", f): print("VB STOP: banner file name"); sys.exit(1)
    subprocess.run(["rclone", "copyto", "vbdrive:VB_covers/" + f, "new.jpg", "-q"], check=True); raw = open("new.jpg", "rb").read()
    if hashlib.sha256(raw).hexdigest()[:12] != f[7:19] or len(raw) > 6e6: print("VB STOP: banner did not arrive whole"); sys.exit(1)
    bs = ch["brandingSettings"]; old = (bs.get("image") or {}).get("bannerExternalUrl")
    if old:
        open("old.jpg", "wb").write(urllib.request.urlopen(old + "=s0", timeout=60).read())
        subprocess.run(["rclone", "copyto", "old.jpg", f"vbdrive:VB_analytics/banner_before_{dt.date.today()}_{name}.jpg", "-q"], check=True); print("VB: old banner kept on Drive")
    url = call(UP, {"uploadType": "media"}, method="POST", raw=raw, headers={"Content-Type": "image/jpeg"})["url"]
    call(D + "channels", {"part": "brandingSettings"}, method="PUT", body={"id": ch["id"], "brandingSettings": {"channel": bs["channel"], "image": {"bannerExternalUrl": url}}})
    time.sleep(15)
    n = call(D + "channels", {"part": "brandingSettings", "mine": "true"})["items"][0]["brandingSettings"]; now = (n.get("image") or {}).get("bannerExternalUrl")
    print("VB: banner", "changed" if now and now != old else "NOT CHANGED"); print("VB: other settings", "same" if n["channel"] == bs["channel"] else "DIFFER in " + ",".join(k for k in set(n["channel"]) | set(bs["channel"]) if n["channel"].get(k) != bs["channel"].get(k)))
    sys.exit()
if mode == "channel_set":
    job = json.load(open("../" + os.environ["JOB"])); bs = ch["brandingSettings"]; cur = bs["channel"]
    if job.get("channel") != name: print("VB STOP: job is for another channel"); sys.exit(1)
    for k, v in job["expect"].items():
        if (cur.get(k) or "") != v: print("VB STOP:", k, "changed since it was read, nothing written"); sys.exit(1)
    if job["set"].get("unsubscribedTrailer"):   # the video for new visitors: ours and public, or nothing is written
        v = (call(D + "videos", {"part": "snippet,status", "id": job["set"]["unsubscribedTrailer"]})["items"] or [None])[0]
        if not v or v["snippet"]["channelId"] != ch["id"] or v["status"]["privacyStatus"] != "public": print("VB STOP: that video is not ours or not public, nothing written"); sys.exit(1)
        print("VB: video is public:", v["snippet"]["title"])
    cur.update(job["set"])
    call(D + "channels", {"part": "brandingSettings"}, method="PUT", body={"id": ch["id"], "brandingSettings": {"channel": cur}})
    import time; time.sleep(20)
    new = call(D + "channels", {"part": "brandingSettings", "mine": "true"})["items"][0]["brandingSettings"]["channel"]
    import shlex
    def nz(k, x): return sorted(shlex.split(x or "")) if k == "keywords" else " ".join((x or "").split())
    for k, v in job["set"].items(): print("VB:", k, "saved OK" if nz(k, new.get(k)) == nz(k, v) else f"MISMATCH now starts: {(new.get(k) or '')[:80]!r}")
    sys.exit()
out = {"read_utc": dt.datetime.utcnow().isoformat(timespec="seconds"), "channel": ch}
def tryget(label, f):
    try: out[label] = f()
    except Exception as e: out[label] = {"error": str(e)[:300]}
tryget("sections", lambda: call(D + "channelSections", {"part": "snippet,contentDetails", "mine": "true"})["items"])
tryget("playlists", lambda: call(D + "playlists", {"part": "snippet,contentDetails,status", "mine": "true", "maxResults": 50})["items"])
def pl_items(pid):
    o, t = [], None
    while True:
        q = {"part": "snippet,contentDetails", "playlistId": pid, "maxResults": 50}
        if t: q["pageToken"] = t
        r = call(D + "playlistItems", q); o += [{"item": i["id"], "video": i["contentDetails"]["videoId"], "pos": i["snippet"]["position"]} for i in r["items"]]; t = r.get("nextPageToken")
        if not t: return o
if mode == "channel_sections":
    # JOB: {"channel":..., "at": first position, "playlists":[ids in order]} ; adds one home page row per playlist that has none yet, deletes nothing
    job = json.load(open("../" + os.environ["JOB"]))
    if job.get("channel") != name: print("VB STOP: job is for another channel"); sys.exit(1)
    T = {p["id"]: p["snippet"]["title"] for p in out["playlists"]}
    def rows(): return sorted(call(D + "channelSections", {"part": "snippet,contentDetails", "mine": "true"})["items"], key=lambda x: x["snippet"]["position"])
    def show(l, r):
        for x in r: print("VB:", l, x["snippet"]["position"], x["snippet"]["type"], x["id"].split(".")[-1], [T.get(q, q) for q in x.get("contentDetails", {}).get("playlists", [])])
    if job.get("group"):
        # one row that shows several lists side by side; "replace" = id of a row this tool added earlier (YouTube allows 10 rows), only if it holds just the list named in "holds"
        g = job["group"]; r0 = rows(); show("before", r0); old = next((x for x in r0 if x["id"].endswith("." + g["replace"])), None)
        if not old or old["snippet"]["type"].lower() != "singleplaylist" or old["contentDetails"]["playlists"] != [g["holds"]]: print("VB STOP: the row to replace is not the one expected"); sys.exit(1)
        body = {"snippet": {"type": "multiplePlaylists", "position": job.get("at", 0), "title": g["title"]}, "contentDetails": {"playlists": job["playlists"]}}
        try: call(D + "channelSections", {"part": "snippet,contentDetails"}, method="PUT", body={"id": old["id"], **body})
        except RuntimeError as e:
            print("VB: change in place refused, row is made new:", str(e)[:200].replace("\n", " "))
            call(D + "channelSections", {"id": old["id"]}, method="DELETE"); call(D + "channelSections", {"part": "snippet,contentDetails"}, method="POST", body=body)
        time.sleep(6); show("after", rows()); sys.exit()
    r0 = rows(); show("before", r0); have = [q for x in r0 for q in x.get("contentDetails", {}).get("playlists", [])]
    for n, q in enumerate(job["playlists"]):
        if q in have: continue
        try: call(D + "channelSections", {"part": "snippet,contentDetails"}, method="POST", body={"snippet": {"type": "singlePlaylist", "position": job.get("at", 0) + n}, "contentDetails": {"playlists": [q]}})
        except RuntimeError as e: print("VB STOP at", T.get(q), str(e)[:400].replace("\n", " ")); break
        time.sleep(1)
    time.sleep(6); show("after", rows()); sys.exit()
if mode == "channel_brief":
    b = ch["brandingSettings"]["channel"]; print("VB: keywords", b.get("keywords")); print("VB: trailer", b.get("unsubscribedTrailer")); print("VB: about", (b.get("description") or "")[:110].replace("\n", " "))
    for p in out["playlists"]: print("VB: list", p["id"], p["snippet"]["title"], "|", " ".join(i["video"] for i in sorted(pl_items(p["id"]), key=lambda i: i["pos"])))
    sys.exit()
if mode == "channel_fixdesc":
    # JOB: {"channel":..., "edits":[{"video": id, "swap": [[old text, new text], ...]}]}
    job = json.load(open("../" + os.environ["JOB"]))
    for e in job["edits"]:
        v = call(D + "videos", {"part": "snippet", "id": e["video"]})["items"][0]; z = v["snippet"]; t = z["description"]
        if job["channel"] != name or z["channelId"] != want or any(t.count(o) != 1 for o, _ in e["swap"]): print("VB STOP:", e["video"], "text not found once, left alone"); continue
        for o, n in e["swap"]: t = t.replace(o, n)
        b = {k: z[k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in z}; b["description"] = t
        call(D + "videos", {"part": "snippet"}, method="PUT", body={"id": v["id"], "snippet": b}); time.sleep(8)
        n = call(D + "videos", {"part": "snippet", "id": v["id"]})["items"][0]["snippet"]; print("VB:", e["video"], "description", "saved OK" if n["description"].split() == t.split() else "MISMATCH", "| title same", n["title"] == z["title"], "| tags same", sorted(n.get("tags", [])) == sorted(z.get("tags", [])))
    sys.exit()
if mode == "channel_baseline":
    # starting line: public counts + Analytics; written to Drive only, never to the public log
    t = dt.date.today(); A = lambda d, **p: call(ANA, {"ids": "channel==MINE", "startDate": (t - dt.timedelta(days=d)).isoformat(), "endDate": t.isoformat(), **p})
    B = {"read_utc": out["read_utc"], "statistics": ch["statistics"]}
    for k, d in (("d7", 7), ("d28", 28), ("d90", 90), ("d365", 365)):
        for n, q in (("total", {}), ("by_type", {"dimensions": "creatorContentType"})):
            try: B[f"{k}_{n}"] = A(d, metrics="views,estimatedMinutesWatched,averageViewPercentage" + ("" if n == "by_type" else ",subscribersGained,subscribersLost,comments"), **q).get("rows")
            except Exception as e: B[f"{k}_{n}"] = str(e)[:200]
    try: B["lastday"] = A(12, metrics="views,subscribersGained", dimensions="day", sort="-day").get("rows")
    except Exception as e: B["lastday"] = str(e)[:200]
    json.dump(B, open("channel_out.json", "w"), indent=1); print("VB: baseline read"); sys.exit()
if mode == "channel_playlists":
    # JOB: {"channel":..., "playlists":[{"id": existing or null, "title":..., "description":..., "videos":[ids in order]}]} ; adds missing videos, puts them in order, never removes
    job = json.load(open("../" + os.environ["JOB"]))
    if job.get("channel") != name: print("VB STOP: job is for another channel"); sys.exit(1)
    have = {p["snippet"]["title"]: p["id"] for p in call(D + "playlists", {"part": "snippet", "mine": "true", "maxResults": 50})["items"]}
    for p in job["playlists"]:
        pid = p.get("id") or have.get(p["title"])
        body = {"snippet": {"title": p["title"], "description": p["description"], "defaultLanguage": "en"}, "status": {"privacyStatus": "public"}}
        if pid: body["id"] = pid; call(D + "playlists", {"part": "snippet,status"}, method="PUT", body=body)
        else: pid = call(D + "playlists", {"part": "snippet,status"}, method="POST", body=body)["id"]
        if not body.get("id"): time.sleep(8)
        cur = sorted(pl_items(pid), key=lambda i: i["pos"])
        manual = True
        for n, v in enumerate(p["videos"]):
            rid = {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": v}}
            at = next((k for k, i in enumerate(cur) if i["video"] == v), None)
            if at == n or (at is not None and not manual): continue
            ex = {} if at is None else {"id": cur[at]["item"]}; m = "POST" if at is None else "PUT"
            try: r = call(D + "playlistItems", {"part": "snippet"}, method=m, body={**ex, "snippet": {**rid, **({"position": n} if manual else {})}})
            except RuntimeError as e:
                if "manualSortRequired" not in str(e): raise
                manual = False; print("VB: this list sorts itself, videos added without a fixed order")
                if at is not None: continue
                r = call(D + "playlistItems", {"part": "snippet"}, method="POST", body={"snippet": rid})
            if at is None: cur.insert(n, {"item": r["id"], "video": v})
            else: cur.insert(n, cur.pop(at))
        time.sleep(4)
        end = [i["video"] for i in sorted(pl_items(pid), key=lambda i: i["pos"])]
        print("VB: playlist", pid, " ".join(end), "|", p["title"], "|", len(end), "videos | order", "OK" if end[:len(p["videos"])] == p["videos"] else ("automatic, all in" if not manual and set(p["videos"]) <= set(end) else "MISMATCH"))
    sys.exit()
ids, tok = [], None
while True:
    q = {"part": "contentDetails", "playlistId": ch["contentDetails"]["relatedPlaylists"]["uploads"], "maxResults": 50}
    if tok: q["pageToken"] = tok
    r = call(D + "playlistItems", q); ids += [i["contentDetails"]["videoId"] for i in r["items"]]; tok = r.get("nextPageToken")
    if not tok: break
vids = []
for k in range(0, len(ids), 50): vids += call(D + "videos", {"part": "snippet,status,statistics,contentDetails", "id": ",".join(ids[k:k+50])})["items"]
out["videos"] = vids
t = dt.date.today()
def rep(start, **p):
    p.update(ids="channel==MINE", startDate=start, endDate=t.isoformat()); return call(ANA, p)
tryget("playlist_items", lambda: {p["id"]: pl_items(p["id"]) for p in out["playlists"]})
tryget("retention_90d", lambda: rep((dt.date.today() - dt.timedelta(days=90)).isoformat(), dimensions="video", metrics="views,averageViewPercentage,averageViewDuration", sort="-views", maxResults=100))
def rep(start, **p):
    p.update(ids="channel==MINE", startDate=start, endDate=t.isoformat()); return call(ANA, p)
tryget("last90_by_type", lambda: rep((t - dt.timedelta(days=90)).isoformat(), dimensions="creatorContentType", metrics="views,estimatedMinutesWatched"))
tryget("last365_by_type", lambda: rep((t - dt.timedelta(days=365)).isoformat(), dimensions="creatorContentType", metrics="views,estimatedMinutesWatched"))
tryget("country28", lambda: rep((t - dt.timedelta(days=28)).isoformat(), dimensions="country", metrics="views,averageViewPercentage", sort="-views", maxResults=15))
tryget("traffic28", lambda: rep((t - dt.timedelta(days=28)).isoformat(), dimensions="insightTrafficSourceType", metrics="views", sort="-views"))
tryget("lastday", lambda: rep((t - dt.timedelta(days=7)).isoformat(), dimensions="day", metrics="views,subscribersGained", sort="-day"))
json.dump(out, open("channel_out.json", "w"), indent=1, ensure_ascii=False); print("VB: channel settings read,", len(vids), "videos")
