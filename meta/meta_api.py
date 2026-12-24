"""Free Meta route (Dec 23): Instagram API with Instagram Login (vb_ig, px_ig) + Pages API (vb_fb).
Tokens live only in the PRIVATE Drive folder VB_keys (meta_<account>.json), never in this public repo or the log.
Modes: exchange | list | dryrun | schedule | due | refresh.  Public log: status lines only, no captions, no tokens."""
import os, sys, json, time, uuid, subprocess, datetime, urllib.request, urllib.parse, urllib.error

V = "v25.0"
REDIRECT = "https://voxelbrief1-gif.github.io/voxel-alarm/oauth.html"
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "accounts.json")))
ACC = CFG["accounts"]
DRV = os.environ.get("DRV", "vbdrive")            # rclone remote name
KEYS = DRV + ":VB_keys/"
QUEUE = DRV + ":VB_meta/queue.json"
LOG = DRV + ":VB_meta/log.jsonl"
PREP_MIN = 25                                      # IG: start upload this many minutes before publish time

def say(*a): print("VB:", *a, flush=True)
def stop(msg): print("VB STOP:", msg, flush=True); sys.exit(1)
def mask(v):
    if v: print("::add-mask::" + str(v), flush=True)
def env(k):
    v = (os.environ.get(k) or CFG.get("app", {}).get(k) or "").strip().strip('"').strip("'").strip()
    return v
def now(): return datetime.datetime.now(datetime.timezone.utc)
def ts(s):
    d = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    if d.tzinfo is None: stop("publish_at needs a timezone, e.g. 2026-12-24T13:30:00Z or +05:30")
    return d.astimezone(datetime.timezone.utc)

# ---------- Drive (rclone) ----------
def rc(*a, inp=None, check=True):
    r = subprocess.run(["rclone", *a, "-q"], input=inp, capture_output=True, text=isinstance(inp, str) or inp is None)
    if check and r.returncode: stop("Drive step failed: " + " ".join(a[:1]))
    return r
def drive_json(path, default=None):
    r = subprocess.run(["rclone", "cat", path], capture_output=True, text=True)
    if r.returncode or not r.stdout.strip(): return default
    return json.loads(r.stdout)
def drive_put_json(path, obj):
    fn = "/tmp/_vb_%s.json" % uuid.uuid4().hex
    fd = os.open(fn, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f: json.dump(obj, f, indent=1)
    rc("copyto", fn, path); os.remove(fn)
def tok_load(acct):
    t = drive_json(KEYS + "meta_%s.json" % acct)
    if not t: stop("no token for %s yet (run mode=exchange with its sign-in code)" % acct)
    for k in ("token", "page_token", "user_token"): mask(t.get(k))
    if ACC[acct]["kind"] == "ig": ig_base(t)
    return t
def tok_save(acct, t): drive_put_json(KEYS + "meta_%s.json" % acct, t)   # unified_raw -> meta_unified_raw.json
def log(entry):
    entry["at"] = now().isoformat(timespec="seconds")
    old = subprocess.run(["rclone", "cat", LOG], capture_output=True, text=True).stdout
    fn = "/tmp/_vb_log.jsonl"
    with open(fn, "w") as f: f.write(old + json.dumps(entry) + "\n")
    rc("copyto", fn, LOG, check=False); os.remove(fn)

# ---------- HTTP ----------
def http(method, url, params=None, data=None, headers=None, body=None, timeout=120):
    if params: url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    if data is not None: body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try: err = json.loads(raw).get("error", {})
        except Exception: err = {"message": raw[:200].decode("utf8", "replace")}
        if isinstance(err, dict):
            msg = "%s %s (code %s/%s)" % (err.get("type", ""), err.get("message", ""), err.get("code", ""), err.get("error_subcode", ""))
        else: msg = str(err)
        raise RuntimeError("HTTP %s: %s" % (e.code, msg[:300]))
IG0 = "https://graph.instagram.com/" + V + "/"
FB = "https://graph.facebook.com/" + V + "/"
IG = IG0
def ig_base(t):
    """Unified-login tokens (host=fb) talk to graph.facebook.com; Instagram-login tokens to graph.instagram.com."""
    global IG
    IG = FB if t.get("host") == "fb" else IG0
    return IG

def get_video(drive_id, name, url=None):
    os.makedirs("/tmp/vbm", exist_ok=True); p = "/tmp/vbm/" + name
    if url:
        subprocess.run(["curl", "-sSfL", "--retry", "3", "-o", p, url], check=True)
    else:
        rc("backend", "copyid", DRV + ":", drive_id, p)
    return p

def cover_file(it):
    """cover image from repo path, https url, or Drive id"""
    if it.get("cover_path"): return it["cover_path"]
    if it.get("cover_url"): return get_video(None, "cov_" + uuid.uuid4().hex[:6] + ".jpg", it["cover_url"])
    return get_video(it["image_drive_id"], "cov_" + uuid.uuid4().hex[:6] + ".jpg")

def set_cover(acct, nm, vid, img):
    pt = tok_load(acct)["page_token"]
    b = "----vb" + uuid.uuid4().hex
    parts = [("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode()
             for k, v in (("is_preferred", "true"), ("access_token", pt))]
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"source\"; filename=\"cover.jpg\"\r\n"
                  "Content-Type: image/jpeg\r\n\r\n" % b).encode() + open(img, "rb").read() + b"\r\n")
    parts.append(("--%s--\r\n" % b).encode())
    try:
        res = http("POST", FB + vid + "/thumbnails", body=b"".join(parts), headers={"Content-Type": "multipart/form-data; boundary=" + b}, timeout=300)
        say("%s %s: cover set on %s -> %s" % (acct, nm, vid, res.get("success", res)))
    except RuntimeError as ex: say("%s %s: cover FAILED %s" % (acct, nm, str(ex)[:250]))

# ---------- exchange (sign-in code -> stored token) ----------
def read_code():
    ev = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
    c = ((ev.get("inputs") or {}).get("code") or "").strip()
    if "code=" in c: c = urllib.parse.unquote(c.split("code=")[-1].split("&")[0])
    c = c.split("#")[0].strip()
    if not c: stop("no code given")
    mask(c); return c

def exchange_unified():
    """Unified login (Facebook Login for Business config). Saves the raw token first (private Drive),
    then finds our accounts (see discover)."""
    code = read_code(); cid, sec = env("META_APP_ID"), env("META_APP_SECRET")
    if not (cid and sec): stop("META_APP_ID / META_APP_SECRET missing")
    try:
        s = http("GET", FB + "oauth/access_token", {"client_id": cid, "client_secret": sec, "redirect_uri": REDIRECT, "code": code})
    except RuntimeError as e: stop("code exchange failed: " + str(e))
    tk = s["access_token"]; mask(tk)
    if s.get("expires_in"):    # a user token: make it long-lived (a system-user token has no expiry)
        try:
            l = http("GET", FB + "oauth/access_token", {"grant_type": "fb_exchange_token", "client_id": cid, "client_secret": sec, "fb_exchange_token": tk})
            tk = l["access_token"]; mask(tk)
        except RuntimeError as e: say("long-lived swap skipped:", str(e)[:120])
    say("token ok | expires:", s.get("expires_in") or "never")
    raw = drive_json(KEYS + "meta_unified_raw.json", {}) or {}
    raw.setdefault("tokens", []).append({"token": tk, "issued": int(time.time())})
    tok_save("unified_raw", raw)
    discover(tk)

def token_input():
    """mode=token: a user token from Graph API Explorer, pasted by the user in the code box (event file, never printed)."""
    tk = read_code(); cid, sec = env("META_APP_ID"), env("META_APP_SECRET")
    try:
        l = http("GET", FB + "oauth/access_token", {"grant_type": "fb_exchange_token", "client_id": cid, "client_secret": sec, "fb_exchange_token": tk})
        tk = l["access_token"]; mask(tk); say("long-lived user token ok, days:", int((l.get("expires_in") or 0) / 86400) or "never")
    except RuntimeError as e: stop("token swap failed: " + str(e)[:200])
    raw = drive_json(KEYS + "meta_unified_raw.json", {}) or {}
    raw.setdefault("tokens", []).append({"token": tk, "issued": int(time.time()), "kind": "user"})
    tok_save("unified_raw", raw)
    discover(tk)

def try_get(path, params, tk, label):
    try: return http("GET", FB + path, dict(params, access_token=tk))
    except RuntimeError as e: say("  %s: %s" % (label, str(e)[:160])); return {}

def discover(tk):
    cid, sec = env("META_APP_ID"), env("META_APP_SECRET")
    mask(cid + "|" + sec); page_ids, ig_ids = set(), set()
    dbg = try_get("debug_token", {"input_token": tk}, cid + "|" + sec, "debug_token").get("data", {})
    say("token type:", dbg.get("type"), "| scopes:", ",".join(dbg.get("scopes", [])))
    for g in dbg.get("granular_scopes", []):
        for t in g.get("target_ids", []) or []:
            (ig_ids if g["scope"].startswith("instagram") else page_ids if g["scope"].startswith("pages") else set()).add(t)
    me = try_get("me", {"fields": "id,name,client_business_id"}, tk, "me") or try_get("me", {"fields": "id,name"}, tk, "me basic")
    biz = me.get("client_business_id") or dbg.get("profile_id")
    say("me:", me.get("id"), "| business:", biz)
    pages = {}
    for path in ["me/accounts"] + (["%s/owned_pages" % biz, "%s/client_pages" % biz] if biz else []):
        for p in try_get(path, {"fields": "id,name,access_token,instagram_business_account{id,username}", "limit": 100}, tk, path).get("data", []):
            mask(p.get("access_token")); pages[p["id"]] = p
            if p.get("instagram_business_account"): ig_ids.add(p["instagram_business_account"]["id"])
    for path in (["%s/owned_instagram_accounts" % biz, "%s/instagram_accounts" % biz, "%s/client_instagram_assets" % biz] if biz else []) + ["me/instagram_accounts"]:
        for x in try_get(path, {"fields": "id,username", "limit": 50}, tk, path).get("data", []): ig_ids.add(x["id"])
    for pid in page_ids - set(pages):
        p = try_get(pid, {"fields": "id,name,access_token"}, tk, "page " + pid)
        if p.get("id"): mask(p.get("access_token")); pages[pid] = p
    igs = {}
    for a in ACC.values():          # IDs shown on the login screen (asset ids)
        if a.get("asset_id"):
            x = try_get(a["asset_id"], {"fields": "id,username"}, tk, "asset " + a["asset_id"])
            if x.get("username"): ig_ids.add(x["id"])
            for path in ("%s?fields=instagram_business_account{id,username}" % a["asset_id"],):
                pass
    for p in try_get("me/assigned_pages", {"fields": "id,name"}, tk, "assigned_pages").get("data", []):
        say("  assigned page:", p["id"], p.get("name"))
        for f in ("instagram_business_account{id,username}", "connected_instagram_account{id,username}", "access_token"):
            r = try_get(p["id"], {"fields": f}, tk, "page %s %s" % (p["id"], f.split("{")[0]))
            for k in ("instagram_business_account", "connected_instagram_account"):
                if r.get(k): say("   ", k, r[k].get("id"), r[k].get("username")); ig_ids.add(r[k]["id"])
            if r.get("access_token"): mask(r["access_token"]); say("    page token readable"); pages[p["id"]] = dict(p, access_token=r["access_token"])
    say("granular:", [(g.get("scope"), len(g.get("target_ids") or [])) for g in dbg.get("granular_scopes", [])])
    for iid in ig_ids:
        igs[iid] = try_get(iid, {"fields": "username"}, tk, "ig " + iid).get("username")
    say("pages found:", [(p["id"], p.get("name")) for p in pages.values()])
    say("instagram found:", ["@%s" % u for u in igs.values()])
    found = {}
    for acct, a in ACC.items():
        if a["kind"] == "fb":
            p = pages.get(a.get("page_id"))
            if p and p.get("access_token"):
                tok_save(acct, {"page_token": p["access_token"], "user_token": tk, "page_id": p["id"], "page_name": p.get("name"), "issued": int(time.time())})
                found[acct] = p.get("name")
        else:
            m = [i for i, u in igs.items() if (u or "").lower() == a["username"].lower()]
            if m:
                # IG calls accept the linked Page's token, which never expires (the user token lasts ~60 days)
                lp = [p for p in pages.values() if (p.get("instagram_business_account") or {}).get("id") == m[0] and p.get("access_token")]
                itk = lp[0]["access_token"] if lp else tk
                tok_save(acct, {"token": itk, "token_kind": "page" if lp else "user", "user_id": m[0], "username": a["username"], "host": "fb", "issued": int(time.time()), "business_id": biz})
                found[acct] = "@" + a["username"]
    if not found: stop("none of our accounts found yet (raw token kept on Drive; fix discovery and run mode=probe)")
    say("saved on Drive VB_keys:", found)

def probe():
    raw = drive_json(KEYS + "meta_unified_raw.json", {}) or {}
    for t in raw.get("tokens", []): mask(t["token"])
    for t in raw.get("tokens", [])[::-1]:
        say("probing token from", time.strftime("%H:%M UTC", time.gmtime(t["issued"])))
        try: discover(t["token"])
        except SystemExit: pass

def exchange(acct):
    if acct == "auto": return exchange_unified()
    a = ACC[acct]; code = read_code()
    if a["kind"] == "ig":
        cid, sec = env("IG_APP_ID"), env("IG_APP_SECRET")
        if not (cid and sec): stop("IG_APP_ID / IG_APP_SECRET missing")
        try:
            s = http("POST", "https://api.instagram.com/oauth/access_token", data={"client_id": cid, "client_secret": sec,
                     "grant_type": "authorization_code", "redirect_uri": REDIRECT, "code": code})
        except RuntimeError as e: stop("code exchange failed: " + str(e))
        st = s.get("access_token") or (s.get("data") or [{}])[0].get("access_token"); mask(st)
        say("short token ok, permissions:", s.get("permissions") or (s.get("data") or [{}])[0].get("permissions"))
        l = http("GET", "https://graph.instagram.com/access_token", {"grant_type": "ig_exchange_token", "client_secret": sec, "access_token": st})
        lt = l["access_token"]; mask(lt)
        me = http("GET", IG + "me", {"fields": "user_id,username,account_type", "access_token": lt})
        say("signed in as", me.get("username"), "|", me.get("account_type"))
        if me.get("username", "").lower() != a["username"].lower():
            stop("this sign-in is @%s, not @%s: token NOT saved" % (me.get("username"), a["username"]))
        tok_save(acct, {"token": lt, "user_id": me["user_id"], "username": me["username"], "issued": int(time.time()),
                        "expires_in": l.get("expires_in")})
        say("token stored on Drive VB_keys for", acct, "| valid days:", int((l.get("expires_in") or 0) / 86400))
    else:
        cid, sec = env("META_APP_ID"), env("META_APP_SECRET")
        if not (cid and sec): stop("META_APP_ID / META_APP_SECRET missing")
        try:
            s = http("GET", FB + "oauth/access_token", {"client_id": cid, "client_secret": sec, "redirect_uri": REDIRECT, "code": code})
        except RuntimeError as e: stop("code exchange failed: " + str(e))
        mask(s["access_token"])
        l = http("GET", FB + "oauth/access_token", {"grant_type": "fb_exchange_token", "client_id": cid, "client_secret": sec,
                                                     "fb_exchange_token": s["access_token"]})
        ut = l["access_token"]; mask(ut)
        pages = http("GET", FB + "me/accounts", {"fields": "id,name,access_token,tasks", "limit": 100, "access_token": ut}).get("data", [])
        for p in pages: mask(p.get("access_token"))
        say("pages on this login:", [(p["id"], p["name"]) for p in pages])
        if a.get("page_id"): pg = [p for p in pages if p["id"] == a["page_id"]]
        else: pg = [p for p in pages if a.get("name_match", "~").lower() in p["name"].lower()]
        if len(pg) != 1: stop("%s page not found once in this sign-in (tick it on the Allow screen): token NOT saved" % acct)
        pg = pg[0]
        if "CREATE_CONTENT" not in (pg.get("tasks") or []): say("warning: this login lacks CREATE_CONTENT on the page")
        tok_save(acct, {"page_token": pg["access_token"], "user_token": ut, "page_id": pg["id"], "page_name": pg["name"],
                        "issued": int(time.time())})
        say("page token stored on Drive VB_keys for", acct, "|", pg["name"])

# ---------- list (read-only) ----------
def list_acct(acct):
    a = ACC[acct]; t = tok_load(acct)
    if a["kind"] == "ig":
        tk = t["token"]
        if t.get("host") == "fb":
            me = http("GET", IG + t["user_id"], {"fields": "username,media_count,followers_count", "access_token": tk}); me["user_id"] = t["user_id"]
        else:
            me = http("GET", IG + "me", {"fields": "user_id,username,account_type,media_count,followers_count", "access_token": tk})
        say("%s: @%s %s | posts %s | followers %s" % (acct, me.get("username"), me.get("account_type"), me.get("media_count"), me.get("followers_count")))
        lim = http("GET", IG + "%s/content_publishing_limit" % me["user_id"], {"fields": "config,quota_usage", "access_token": tk}).get("data", [{}])
        say("publish quota used (24 h):", lim[0].get("quota_usage") if lim else "?", "of", (lim[0].get("config") or {}).get("quota_total") if lim else "?")
        m = http("GET", IG + "%s/media" % me["user_id"], {"fields": "id,media_product_type,timestamp,like_count,comments_count", "limit": 5, "access_token": tk}).get("data", [])
        for x in m: say("  %s | %s | %s | likes %s | comments %s" % (x["id"], x.get("media_product_type"), x.get("timestamp"), x.get("like_count"), x.get("comments_count")))
        age = (time.time() - t.get("issued", 0)) / 86400
        say("token age %.1f days (refresh runs weekly)" % age)
    else:
        pt = t["page_token"]; a = dict(a, page_id=t["page_id"])
        p = http("GET", FB + a["page_id"], {"fields": "name,followers_count,fan_count", "access_token": pt})
        say("%s: %s | followers %s" % (acct, p.get("name"), p.get("followers_count")))
        r = http("GET", FB + a["page_id"] + "/video_reels", {"fields": "id,created_time", "limit": 5, "access_token": pt}).get("data", [])
        say("latest reels:", [(x["id"], x.get("created_time")) for x in r])
        try:
            s = http("GET", FB + a["page_id"] + "/scheduled_posts", {"fields": "id,scheduled_publish_time", "limit": 25, "access_token": pt}).get("data", [])
            say("scheduled posts on page:", len(s))
        except RuntimeError as e: say("scheduled list not readable:", str(e)[:120])
        # read back every video this route uploaded to this page (ids from the job log)
        r = subprocess.run(["rclone", "cat", LOG], capture_output=True, text=True)
        seen = set()
        for ln in (r.stdout or "").splitlines():
            try: e = json.loads(ln)
            except ValueError: continue
            vid = e.get("fb_video_id")
            if e.get("account") != acct or not vid or vid in seen: continue
            seen.add(vid)
            try:
                v = http("GET", FB + vid, {"fields": "status,published,scheduled_publish_time", "access_token": pt})
                st = v.get("status") or {}
                spt = v.get("scheduled_publish_time")
                if isinstance(spt, (int, float)) or (isinstance(spt, str) and spt.isdigit()):
                    spt = datetime.datetime.utcfromtimestamp(int(spt)).isoformat() + "Z"
                say("  %s %s | video %s | published %s | scheduled %s | ready %s" % (e.get("name", ""), e.get("type", ""), vid,
                    v.get("published"), spt, (st.get("video_status") or "?")))
            except RuntimeError as ex: say("  %s video %s not readable: %s" % (e.get("name", ""), vid, str(ex)[:120]))

# ---------- Instagram publish pieces ----------
def ig_container(acct, t, job, path):
    """Create a REELS container and upload the file. Returns container id (not published)."""
    tk, uid = t["token"], t["user_id"]
    p = {"media_type": "REELS", "caption": job.get("caption", ""), "share_to_feed": "true", "access_token": tk}
    if job.get("thumb_offset_ms") is not None: p["thumb_offset"] = str(int(job["thumb_offset_ms"]))
    size = os.path.getsize(path)
    try:
        c = http("POST", IG + uid + "/media", data=dict(p, upload_type="resumable"))
        cid = c["id"]
        up = c.get("uri") or ("https://rupload.facebook.com/ig-api-upload/%s/%s" % (V, cid))
        with open(path, "rb") as f:
            r = http("POST", up, body=f, headers={"Authorization": "OAuth " + tk, "offset": "0", "file_size": str(size),
                                                  "Content-Length": str(size)}, timeout=1800)
        if not r.get("success"): raise RuntimeError("upload said: %s" % str(r)[:120])
        say("%s: uploaded %d MB (resumable)" % (acct, size // 1048576))
        return cid, None
    except RuntimeError as e:
        say("%s: resumable upload not accepted (%s) -> trying temporary Drive link" % (acct, str(e)[:160]))
    # fallback: Meta fetches a temporary anyone-with-link Drive URL; the link is removed right after publish
    http("POST", "https://www.googleapis.com/drive/v3/files/%s/permissions" % job["drive_id"], body=json.dumps({"role": "reader", "type": "anyone"}).encode(),
         headers={"Authorization": "Bearer " + drive_token(), "Content-Type": "application/json"})
    url = "https://drive.usercontent.google.com/download?id=%s&export=download&confirm=t" % job["drive_id"]
    c = http("POST", IG + uid + "/media", data=dict(p, video_url=url))
    return c["id"], job["drive_id"]

def drive_token():
    """rclone keeps the Drive token fresh in its config after any Drive call (we just downloaded the video)."""
    conf = open(os.path.expanduser("~/.config/rclone/rclone.conf")).read()
    tok = json.loads(conf.split("token = ", 1)[1].split("\n", 1)[0])["access_token"]; mask(tok); return tok

def drive_unshare(fid):
    if not fid: return
    try:
        http("DELETE", "https://www.googleapis.com/drive/v3/files/%s/permissions/anyoneWithLink" % fid, headers={"Authorization": "Bearer " + drive_token()})
        say("temporary Drive link removed")
    except Exception as e: say("could not remove temporary Drive link:", str(e)[:120])

def ig_wait(acct, t, cid, limit_min=20):
    for i in range(limit_min * 2):
        s = http("GET", IG + cid, {"fields": "status_code,status", "access_token": t["token"]})
        sc = s.get("status_code")
        if sc == "FINISHED": say("%s: container ready" % acct); return True
        if sc in ("ERROR", "EXPIRED"): say("%s: container %s: %s" % (acct, sc, str(s.get("status"))[:200])); return False
        time.sleep(30)
    say("%s: container still processing after %d min" % (acct, limit_min)); return False

def ig_publish(acct, t, cid):
    r = http("POST", IG + t["user_id"] + "/media_publish", data={"creation_id": cid, "access_token": t["token"]})
    return r.get("id")

# ---------- Facebook Page publish ----------
def fb_job(acct, job):
    a = ACC[acct]; t = tok_load(acct); pt, pid = t["page_token"], t["page_id"]
    path = get_video(job.get("drive_id"), "fb_" + uuid.uuid4().hex[:6] + ".mp4", job.get("url")); size = os.path.getsize(path)
    when = ts(job["publish_at"]) if job.get("publish_at") else None
    if when and (when - now()).total_seconds() < 11 * 60: say("time is under 11 min away -> publishing now"); when = None
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip() or 0)
    if dur <= 90 and not job.get("as_video"):
        s = http("POST", FB + pid + "/video_reels", data={"upload_phase": "start", "access_token": pt})
        vid = s["video_id"]
        with open(path, "rb") as f:
            http("POST", s.get("upload_url") or "https://rupload.facebook.com/video-upload/%s/%s" % (V, vid), body=f,
                 headers={"Authorization": "OAuth " + pt, "offset": "0", "file_size": str(size), "Content-Length": str(size),
                          "Content-Type": "application/octet-stream"}, timeout=1800)
        d = {"upload_phase": "finish", "video_id": vid, "description": job.get("caption", ""), "access_token": pt}
        if job.get("title"): d["title"] = job["title"]
        if when: d.update(video_state="SCHEDULED", scheduled_publish_time=str(int(when.timestamp())))
        else: d["video_state"] = "PUBLISHED"
        r = http("POST", FB + pid + "/video_reels", data=d)
        say("%s: reel %s %s" % (acct, vid, ("scheduled " + when.isoformat()) if when else "published"), "| ok:", r.get("success"))
        if job.get("cover_path") or job.get("cover_url"): set_cover(acct, job.get("name", ""), vid, cover_file(job))
        return {"fb_video_id": vid, "type": "reel"}
    # long video: chunked upload to /videos
    s = http("POST", "https://graph-video.facebook.com/" + V + "/" + pid + "/videos",
             data={"upload_phase": "start", "file_size": str(size), "access_token": pt})
    sid, so, eo = s["upload_session_id"], int(s["start_offset"]), int(s["end_offset"]); lvid = s.get("video_id")
    with open(path, "rb") as f:
        while so < eo:
            f.seek(so); chunk = f.read(eo - so)
            b = "----vb" + uuid.uuid4().hex
            parts = []
            for k, v in (("upload_phase", "transfer"), ("upload_session_id", sid), ("start_offset", str(so)), ("access_token", pt)):
                parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode())
            parts.append(("--%s\r\nContent-Disposition: form-data; name=\"video_file_chunk\"; filename=\"c.mp4\"\r\n"
                          "Content-Type: application/octet-stream\r\n\r\n" % b).encode() + chunk + b"\r\n")
            parts.append(("--%s--\r\n" % b).encode()); body = b"".join(parts)
            r = http("POST", "https://graph-video.facebook.com/" + V + "/" + pid + "/videos", body=body,
                     headers={"Content-Type": "multipart/form-data; boundary=" + b}, timeout=600)
            so, eo = int(r["start_offset"]), int(r["end_offset"])
    d = {"upload_phase": "finish", "upload_session_id": sid, "description": job.get("caption", ""), "access_token": pt}
    if job.get("title"): d["title"] = job["title"]
    if when: d.update(published="false", scheduled_publish_time=str(int(when.timestamp())))
    r = http("POST", "https://graph-video.facebook.com/" + V + "/" + pid + "/videos", data=d)
    say("%s: long video %s %s" % (acct, lvid, ("scheduled " + when.isoformat()) if when else "published"), "| ok:", r.get("success"))
    if lvid and (job.get("cover_path") or job.get("cover_url")): set_cover(acct, job.get("name", ""), lvid, cover_file(job))
    return {"type": "video", "fb_video_id": lvid, "ok": r.get("success")}

# ---------- custom cover on an uploaded FB video/reel ----------
def thumbs(path):
    """job: {"items":[{"account":"px_fb","name":"<name as in log>","image_drive_id":"..."}]}"""
    j = json.load(open(path[5:])) if path.startswith("repo:") else drive_json(DRV + ":" + path.lstrip("/"))
    if not j: stop("job file not found on Drive: " + path)
    r = subprocess.run(["rclone", "cat", LOG], capture_output=True, text=True); ids = {}
    for ln in (r.stdout or "").splitlines():
        try: e = json.loads(ln)
        except ValueError: continue
        if e.get("fb_video_id"): ids[(e.get("account"), e.get("name"))] = e["fb_video_id"]
    for it in j.get("items", []):
        acct, nm = it["account"], it["name"]; vid = it.get("fb_video_id") or ids.get((acct, nm))
        if not vid: say("%s %s: no video id in log, skipped" % (acct, nm)); continue
        pt = tok_load(acct)["page_token"]
        img = cover_file(it)
        b = "----vb" + uuid.uuid4().hex
        parts = [("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode()
                 for k, v in (("is_preferred", "true"), ("access_token", pt))]
        parts.append(("--%s\r\nContent-Disposition: form-data; name=\"source\"; filename=\"cover.jpg\"\r\n"
                      "Content-Type: image/jpeg\r\n\r\n" % b).encode() + open(img, "rb").read() + b"\r\n")
        parts.append(("--%s--\r\n" % b).encode())
        try:
            res = http("POST", FB + vid + "/thumbnails", body=b"".join(parts), headers={"Content-Type": "multipart/form-data; boundary=" + b}, timeout=300)
            ok = res.get("success", res)
            chk = http("GET", FB + vid + "/thumbnails", {"fields": "id,is_preferred", "access_token": pt}).get("data", [])
            pref = [x for x in chk if x.get("is_preferred")]
            say("%s %s: cover set -> %s | preferred thumbs now: %d of %d" % (acct, nm, ok, len(pref), len(chk)))
            log({"name": nm, "account": acct, "result": "cover set"})
        except RuntimeError as ex: say("%s %s: cover FAILED %s" % (acct, nm, str(ex)[:250]))

# ---------- inventory (read only) ----------
def inv(acct):
    t = tok_load(acct)
    if ACC[acct]["kind"] == "ig":
        uid = t["user_id"]; url = IG + uid + "/media"; q = {"fields": "id,media_product_type,timestamp,caption", "limit": 50, "access_token": t["token"]}
        n = 0
        while url:
            r = http("GET", url, q); q = None
            for x in r.get("data", []):
                n += 1; say("IG %s | %s | %s | %s" % (x["id"], x.get("timestamp", "")[:16], x.get("media_product_type"), (x.get("caption") or "").replace("\n", " ")[:90]))
            url = (r.get("paging") or {}).get("next")
        say(acct, "IG media total:", n)
    else:
        pt = t["page_token"]; pid = t["page_id"]
        for edge, f in (("published_posts", "id,message,created_time"), ("videos", "id,title,description,created_time,published"), ("video_reels", "id,description,created_time")):
            url = FB + pid + "/" + edge; q = {"fields": f, "limit": 100, "access_token": pt}; n = 0
            while url:
                r = http("GET", url, q); q = None
                for x in r.get("data", []):
                    n += 1; say("FB %s %s | %s | %s | %s" % (edge, x["id"], x.get("created_time", "")[:16], x.get("published", ""), ((x.get("title") or "") + " / " + (x.get("description") or x.get("message") or "")).replace("\n", " ")[:90]))
                url = (r.get("paging") or {}).get("next")
            say(acct, edge, "total:", n)

# ---------- profile (read; the full record goes to Drive, the log keeps status lines) ----------
IG_F = "username,name,biography,website,profile_picture_url,followers_count,follows_count,media_count"
FB_F = ["name", "username", "about", "description", "bio", "category", "category_list", "website", "link", "emails", "is_published", "followers_count", "cover", "picture.width(400).height(400)"]
def profile(acct):
    t = tok_load(acct); r = {}
    if ACC[acct]["kind"] == "ig":
        ig_base(t); r = http("GET", IG + (t["user_id"] if t.get("host") == "fb" else "me"), {"fields": IG_F, "access_token": t["token"]})
    else:
        for f in FB_F:
            try: r.update(http("GET", FB + t["page_id"], {"fields": f, "access_token": t["page_token"]}))
            except RuntimeError as e: r["ERR " + f.split(".")[0]] = str(e)[:160]
    return r

def profile_set(path):
    """JOB repo:<file>: {"<fb account>": {"expect_about": old, "about": new, "cover": "path in repo or empty"}}. Pages only; Instagram has no API for this."""
    j = json.load(open(path[5:]))
    for a, w in j.items():
        if ACC[a]["kind"] == "ig": stop("Instagram profile text cannot be set by API")
        t = tok_load(a); pid = t["page_id"]; tk = t["page_token"]
        if w.get("about"):
            cur = http("GET", FB + pid, {"fields": "about", "access_token": tk}).get("about", "")
            if cur != w["expect_about"] and cur != w["about"]: say(a, "about text changed since it was read, left alone")
            else:
                try:
                    http("POST", FB + pid, data={"about": w["about"], "access_token": tk})
                    say(a, "about", "saved OK" if http("GET", FB + pid, {"fields": "about", "access_token": tk}).get("about") == w["about"] else "MISMATCH")
                except RuntimeError as e: say(a, "about refused:", str(e)[:200])
        if w.get("cover"):
            try:
                b = uuid.uuid4().hex; img = open(w["cover"], "rb").read()
                body = b"".join([("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (b, k, v)).encode() for k, v in (("published", "false"), ("access_token", tk))])
                body += ("--%s\r\nContent-Disposition: form-data; name=\"source\"; filename=\"cover.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n" % b).encode() + img + ("\r\n--%s--\r\n" % b).encode()
                ph = http("POST", FB + pid + "/photos", headers={"Content-Type": "multipart/form-data; boundary=" + b}, body=body)["id"]
                http("POST", FB + pid, data={"cover": ph, "no_story": "true", "no_feed_story": "true", "access_token": tk})
                c = http("GET", FB + pid, {"fields": "cover", "access_token": tk}).get("cover", {})
                say(a, "cover", "saved OK" if c.get("cover_id") == ph or c.get("id") == ph else "check: page shows another cover id")
            except RuntimeError as e: say(a, "cover refused:", str(e)[:200])

# ---------- jobs ----------
def load_jobs(path):
    j = json.load(open(path[5:])) if path.startswith("repo:") else drive_json(DRV + ":" + path.lstrip("/"))
    if not j: stop("job file not found on Drive: " + path)
    jobs = j.get("jobs", j if isinstance(j, list) else [j])
    for x in jobs:
        if x.get("account") not in ACC: stop("unknown account in job: %s" % x.get("account"))
        if not (x.get("drive_id") or x.get("url")): stop("job without drive_id or url")
    return jobs

def schedule(path):
    jobs = load_jobs(path); q = drive_json(QUEUE, []) or []
    for x in jobs:
        nm = x.get("name", (x.get("drive_id") or "url")[:8])
        if ACC[x["account"]]["kind"] == "fb":
            try: res = fb_job(x["account"], x); log({"name": nm, "account": x["account"], "result": "fb ok", **res})
            except RuntimeError as e: say("%s %s: FAILED %s" % (x["account"], nm, e)); log({"name": nm, "account": x["account"], "result": "fb failed: " + str(e)[:200]})
        else:
            key = (x["account"], x["drive_id"], x.get("publish_at"))
            if any((y["account"], y["drive_id"], y.get("publish_at")) == key for y in q): say("%s %s already queued" % key[:2]); continue
            x["state"] = "queued"; q.append(x)
            say("%s %s queued for %s" % (x["account"], nm, x.get("publish_at") or "next run (now)"))
    drive_put_json(QUEUE, q)

def due():
    q = drive_json(QUEUE, []) or []
    todo = [x for x in q if x.get("state") == "queued" and (not x.get("publish_at") or (ts(x["publish_at"]) - now()).total_seconds() <= PREP_MIN * 60)]
    say("queue: %d items, %d due now" % (len(q), len(todo)))
    for x in sorted(todo, key=lambda y: y.get("publish_at") or ""):
        acct, nm = x["account"], x.get("name", x["drive_id"][:8])
        try:
            t = tok_load(acct)
            path = get_video(x["drive_id"], acct + "_" + uuid.uuid4().hex[:6] + ".mp4")
            cid, shared = ig_container(acct, t, x, path)
            ok = ig_wait(acct, t, cid)
            if not ok: raise RuntimeError("container not ready")
            if x.get("publish_at"):
                wait = (ts(x["publish_at"]) - now()).total_seconds()
                if wait > 0: say("%s %s: waiting %d s for publish time" % (acct, nm, wait)); time.sleep(wait)
            mid = ig_publish(acct, t, cid); drive_unshare(shared)
            x["state"], x["media_id"] = "published", mid
            say("%s %s: PUBLISHED media %s" % (acct, nm, mid)); log({"name": nm, "account": acct, "result": "ig published", "media_id": mid})
        except Exception as e:
            x["tries"] = x.get("tries", 0) + 1
            if x["tries"] >= 3: x["state"] = "failed"
            say("%s %s: FAILED try %d: %s" % (acct, nm, x["tries"], str(e)[:250])); log({"name": nm, "account": acct, "result": "ig failed: " + str(e)[:200]})
        drive_put_json(QUEUE, q)

def dryrun(path):
    """Container + upload + processing check only. Nothing is published; the container expires in 24 h."""
    for x in load_jobs(path):
        if ACC[x["account"]]["kind"] != "ig": say("dryrun skips", x["account"]); continue
        t = tok_load(x["account"]); p = get_video(x["drive_id"], "dry.mp4")
        cid, shared = ig_container(x["account"], t, x, p)
        say("dryrun result:", "READY (not published)" if ig_wait(x["account"], t, cid) else "NOT READY")
        drive_unshare(shared)

def refresh():
    for acct, a in ACC.items():
        if a["kind"] != "ig": continue
        t = drive_json(KEYS + "meta_%s.json" % acct)
        if not t: say(acct, "no token yet"); continue
        mask(t.get("token"))
        if t.get("host") == "fb": say(acct, "unified-login token, no refresh needed"); continue
        if time.time() - t.get("issued", 0) < 86400: say(acct, "token younger than 24 h, skip"); continue
        try:
            r = http("GET", "https://graph.instagram.com/refresh_access_token", {"grant_type": "ig_refresh_token", "access_token": t["token"]})
            mask(r["access_token"]); t.update(token=r["access_token"], issued=int(time.time()), expires_in=r.get("expires_in"))
            tok_save(acct, t); say(acct, "token refreshed, valid days:", int((r.get("expires_in") or 0) / 86400))
        except RuntimeError as e: say(acct, "REFRESH FAILED (sign in again):", str(e)[:200])

if __name__ == "__main__":
    mode = os.environ.get("MODE", "due"); acct = os.environ.get("ACCOUNT", "")
    job = os.environ.get("JOB", "")
    if (mode == "exchange" and acct not in ACC and acct != "auto") or (mode == "list" and acct not in ACC and acct != "all"): stop("account must be one of " + ", ".join(ACC))
    if mode == "exchange": exchange(acct)
    elif mode == "list":
        for a in (ACC if acct == "all" else [acct]):
            try: list_acct(a)
            except SystemExit: pass
            except RuntimeError as e: say(a, "read failed:", str(e)[:200])
    elif mode == "schedule": schedule(job)
    elif mode == "dryrun": dryrun(job)
    elif mode == "thumbs": thumbs(job)
    elif mode == "inv":
        for a in ([acct] if acct in ACC else [k for k in ACC if k.startswith("vb_")]):
            try: inv(a)
            except RuntimeError as e: say(a, "inv failed:", str(e)[:200])
    elif mode == "profile":
        res = {}
        for a in ACC:
            try: res[a] = profile(a); say(a, "profile read")
            except (RuntimeError, SystemExit) as e: res[a] = {"error": str(e)[:200]}; say(a, "profile failed:", str(e)[:200])
        drive_put_json(DRV + ":VB_analytics/meta_profiles.json", res)
    elif mode == "profile_set": profile_set(job)
    elif mode == "baseline":
        res = {}; now = int(time.time())
        for a in ACC:
            t = tok_load(a); r = {}
            try:
                r["profile"] = {k: v for k, v in profile(a).items() if k in ("followers_count", "media_count", "username", "name")}
                ig = ACC[a]["kind"] == "ig"; base = IG + (t["user_id"] if t.get("host") == "fb" else "me") if ig else FB + t["page_id"]; tk = t["token"] if ig else t["page_token"]
                for d in (7, 28):
                    try:
                        if ig: r[f"views_{d}d"] = http("GET", base + "/insights", {"metric": "views,reach", "period": "day", "metric_type": "total_value", "since": now - d * 86400, "until": now, "access_token": tk}).get("data")
                        else: r[f"views_{d}d"] = [(x["name"], sum(v["value"] for v in x["values"])) for x in http("GET", base + "/insights", {"metric": "page_media_view", "period": "day", "since": now - d * 86400, "until": now, "access_token": tk})["data"]]
                    except Exception as e: r[f"views_{d}d"] = "ERR " + str(e)[:200]
                try: r["media"] = http("GET", base + ("/media" if ig else "/videos"), {"fields": "caption,timestamp,permalink,like_count,comments_count,view_count" if ig else "title,description,created_time,permalink_url,views", "limit": 50, "access_token": tk}).get("data")
                except Exception as e:
                    r["media_err"] = str(e)[:200]
                    if ig: r["media"] = http("GET", base + "/media", {"fields": "caption,timestamp,permalink,like_count,comments_count", "limit": 50, "access_token": tk}).get("data")
                if ig:
                    for m in (r.get("media") or [])[:50]:
                        try: m["views"] = http("GET", IG + m["id"] + "/insights", {"metric": "views", "access_token": tk})["data"][0]["values"][0]["value"]
                        except Exception as e: m["views_err"] = str(e)[:80]
            except Exception as e: r["error"] = str(e)[:200]
            res[a] = r; say(a, "baseline read")
        drive_put_json(DRV + ":VB_analytics/meta_baseline_2026-12-24.json", res)
    elif mode == "due": due()
    elif mode == "refresh": refresh()
    elif mode == "probe": probe()
    elif mode == "token": token_input()
    else: stop("unknown mode " + mode)
