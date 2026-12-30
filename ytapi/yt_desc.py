"""Adds ONE guide line under the first line of a VoxelBrief description; every other character stays.
Usage: python yt_desc.py plan|apply ALL|id,id,...   (plan = read only)
Rules: PRIVATE without a time = skipped; a description that already names getvoxelbrief.com = skipped;
only part=snippet is sent, so time, visibility, A.I. and paid-promotion answers are never touched.
Titles and texts of videos that are not public are never printed (public log). Stops at the first check that fails."""
import json, os, re, sys, time
from yt_auth import call
D = "https://www.googleapis.com/youtube/v3/"; CH = "UC-L887lbfM2DsW5RoH--Jew"
RO = {"thumbnails", "channelId", "publishedAt", "channelTitle", "localized", "liveBroadcastContent"}
SITE = "https://getvoxelbrief.com/"
PAGE = {"7wcDkJ484_E": "blog/clean-ps5-dust-vacuum/", "FJQzsRcXDL0": "blog/clean-ps5-dust-vacuum/", "ke17H6eOm3E": "blog/clean-ps5-dust-vacuum/",
        "Tg1xOip1Uo4": "blog/clean-ps5-dust-vacuum/", "yYK0EbSRt2A": "blog/clean-ps5-dust-vacuum/", "EnXKA1fJBGs": "blog/clean-ps5-dust-vacuum/",
        "NxF7WzoaUDE": "guides/ps5-no-signal/", "V2sa8xly-_M": "guides/ps5-no-signal/"}
def secs(d):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or ""); return sum(int(x or 0) * f for x, f in zip(m.groups(), (3600, 60, 1))) if m else 0
def line(vid, short):
    kind = "Free step-by-step guide: " if vid in PAGE else "Free step-by-step console guides: "
    if short: return kind + "getvoxelbrief.com (or tap the link on our channel page)"   # links in Shorts are not clickable, so a name people can type
    return kind + SITE + PAGE.get(vid, "")
OLD = re.compile(r"Free step-by-step (?:guide|console guides): https://getvoxelbrief\.com/\S* \(tap the link on our channel page\)")
def insert(old, ln):
    if not old.strip(): return ln, ln
    m = re.match(r"(\s*[^\n]+)(\n*)", old)
    if re.search(r":\s*$", m.group(1)) or m.group(1).startswith("Gaming News Today"):   # heading of a list: go under the whole list
        m = re.match(r"(\s*[^\n]+(?:\n[^\n]+)*)(\n*)", old); return old[:m.end(1)] + "\n\n" + ln + old[m.end(1):], "\n\n" + ln
    gap = "\n\n" if len(m.group(2)) != 1 else "\n"
    add = gap + ln; return old[:m.end(1)] + add + old[m.end(1):], add
def get(ids):
    out = []
    for k in range(0, len(ids), 50): out += call(D + "videos", {"part": "snippet,status,contentDetails", "id": ",".join(ids[k:k+50])})["items"]
    return out
def all_ids():
    up = call(D + "channels", {"part": "contentDetails", "mine": "true"})["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]; ids, tok = [], None
    while True:
        q = {"part": "contentDetails", "playlistId": up, "maxResults": 50}
        if tok: q["pageToken"] = tok
        r = call(D + "playlistItems", q); ids += [i["contentDetails"]["videoId"] for i in r["items"]]; tok = r.get("nextPageToken")
        if not tok: return ids
def same(a, b, desc):
    A, B = dict(a["snippet"]), dict(b["snippet"]); bad = []
    for k in set(A) | set(B):
        if k in ("description", "localized", "thumbnails"): continue
        if k == "defaultAudioLanguage" and A.get(k) is None and str(B.get(k)).startswith("en"): continue   # YouTube fills in the empty field itself
        if A.get(k) != B.get(k): bad.append(k if k == "title" else f"{k}: {A.get(k)} -> {B.get(k)}")
    if B["description"] != desc: bad.append("description")
    for k in ("privacyStatus", "publishAt", "license", "embeddable", "madeForKids", "selfDeclaredMadeForKids", "containsSyntheticMedia"):
        if a["status"].get(k) != b["status"].get(k): bad.append("status." + k)
    return bad
SHOP = json.load(open("shop_lines.json"))
mode, what = sys.argv[1], sys.argv[2]
vids = get(all_ids() if what == "ALL" else what.split(","))
if mode == "plan": json.dump(vids, open("desc_before.json", "w"), ensure_ascii=False)
done = 0
for v in vids:
    vid, st = v["id"], v["status"]; pub = st["privacyStatus"] == "public"; old = v["snippet"].get("description", "")
    if v["snippet"]["channelId"] != CH: print("VB STOP: other channel", vid); sys.exit(1)
    # branch desc-shop: ONE affiliate block (shop_lines.json) under the guide line, nothing else changes
    short = secs(v["contentDetails"].get("duration")) <= 180
    if vid not in SHOP or short: print("VB skip (no shop line, or a Short)", vid); continue
    if not pub and not st.get("publishAt"): print("VB skip (private, no time)", vid); continue
    if "awin1.com" in old: print("VB skip (has it)", vid); continue
    m = re.search(r"^Free step-by-step [^\n]*getvoxelbrief\.com[^\n]*$", old, re.M)
    if not m: print("VB skip (no guide line)", vid); continue
    add = "\n\n" + SHOP[vid]; new = old[:m.end()] + add + old[m.end():]
    assert new.replace(add, "", 1) == old
    if len(new.encode()) > 5000: print("VB skip (too long)", vid, len(new.encode())); continue
    if mode == "plan":
        print("VB plan", vid, "Short" if short else "long", "len", len(old), "hub" if "vid.site" in old else "-", "|", " // ".join(new.split("\n")[1:7])[:900] if pub else "(not public yet)"); continue
    f = get([vid])[0]
    if f["snippet"].get("description", "") != old: print("VB skip (text just changed)", vid); continue
    sn = {k: x for k, x in f["snippet"].items() if k not in RO}; sn["description"] = new
    try: call(D + "videos", {"part": "snippet"}, "PUT", {"id": vid, "snippet": sn})
    except RuntimeError as ex:
        print("VB REFUSED", vid, str(ex)[:400])
        if "quota" in str(ex).lower(): sys.exit(1)
        continue
    time.sleep(1.5); bad = same(f, get([vid])[0], new)
    if bad: time.sleep(8); bad = same(f, get([vid])[0], new)
    if bad: print("VB CHECK FAIL", vid, bad); sys.exit(1)
    done += 1; print("VB OK", vid, "public" if pub else "scheduled")
print("VB: changed", done, "of", len(vids))
