"""Our own comments on our own PUBLIC videos, from a job file: post one, or change one line of an old one. Reads back.
Usage: python yt_pins.py look|apply jobs/x.json
job: {"post": {vid: text}, "swap": {vid: [find, old line, new line]}, "desc_first": {vid: [old line, new first line]},
"desc_swap": {vid: [old text, new text]} (public video; an empty old text only prints the description),
"reply": {comment id: text}} (only under a viewer's comment on our video, never where we answered already)"""
import json, sys, time
from yt_auth import call
D = "https://www.googleapis.com/youtube/v3/"; CH = "UC-L887lbfM2DsW5RoH--Jew"
RO = {"thumbnails", "channelId", "publishedAt", "channelTitle", "localized", "liveBroadcastContent"}
mode, job = sys.argv[1], json.load(open(sys.argv[2])); ok = True
def vid_(v):
    x = call(D + "videos", {"part": "snippet,status", "id": v})["items"][0]
    assert x["snippet"]["channelId"] == CH and x["status"]["privacyStatus"] == "public", v
    return x
def ours(v, term=None):
    q = {"part": "snippet", "videoId": v, "maxResults": 100, "order": "time", "textFormat": "plainText"}
    if term: q["searchTerms"] = term
    return [i["snippet"]["topLevelComment"] for i in call(D + "commentThreads", q)["items"]
            if i["snippet"]["topLevelComment"]["snippet"].get("authorChannelId", {}).get("value") == CH]
txt = lambda c: c["snippet"].get("textOriginal") or c["snippet"]["textDisplay"]
for v, t in job.get("post", {}).items():
    vid_(v); have = ours(v); print("VB", v, "our comments before:", len(have))
    if have: ok = False; print("VB STOP: already one there, nothing posted"); continue
    if mode == "apply":
        call(D + "commentThreads", {"part": "snippet"}, "POST", {"snippet": {"videoId": v, "topLevelComment": {"snippet": {"textOriginal": t}}}})
        time.sleep(4); print("VB OK posted" if any(txt(c) == t for c in ours(v)) else "VB CHECK: posted, not in the list yet", v)
for v, (term, old, new) in job.get("swap", {}).items():
    vid_(v); c = [x for x in ours(v, term) if old in txt(x)]
    print("VB", v, "found", len(c), "|", txt(c[0]).replace("\n", " // ") if c else "-")
    if len(c) != 1: ok = False; continue
    t = txt(c[0]).replace(old, new)
    if mode == "apply":
        r = call(D + "comments", {"part": "snippet"}, "PUT", {"id": c[0]["id"], "snippet": {"textOriginal": t}})
        good = txt(r) == t; ok &= good; print("VB OK changed" if good else "VB CHECK FAIL", v, "|", txt(r).replace("\n", " // "))
for v, (old, first) in job.get("desc_first", {}).items():
    x = vid_(v); d = x["snippet"]["description"]
    print("VB", v, "line found", d.count(old + "\n\n"))
    if d.count(old + "\n\n") != 1: ok = False; continue
    n = first + "\n\n" + d.replace(old + "\n\n", "")
    if mode == "apply":
        sn = {k: y for k, y in x["snippet"].items() if k not in RO}; sn["description"] = n
        call(D + "videos", {"part": "snippet"}, "PUT", {"id": v, "snippet": sn}); time.sleep(3); a = vid_(v)
        good = a["snippet"]["description"] == n and a["snippet"]["title"] == x["snippet"]["title"] and a["snippet"].get("tags") == x["snippet"].get("tags")
        ok &= good; print("VB OK description" if good else "VB CHECK FAIL description", v)
for v, (old, new) in job.get("desc_swap", {}).items():
    x = vid_(v); d = x["snippet"]["description"]
    if not old:
        for l in d.split("\n"): print("VB |", l)
        continue
    print("VB", v, "text found", d.count(old))
    if d.count(old) != 1: ok = False; continue
    n = d.replace(old, new)
    if mode == "apply":
        sn = {k: y for k, y in x["snippet"].items() if k not in RO}; sn["description"] = n
        call(D + "videos", {"part": "snippet"}, "PUT", {"id": v, "snippet": sn}); time.sleep(5); a = vid_(v)
        good = a["snippet"]["description"] == n and all(a["snippet"].get(k) == x["snippet"].get(k) for k in ("title", "tags", "categoryId"))
        ok &= good; print("VB OK description" if good else "VB CHECK FAIL description", v)
for c, t in job.get("reply", {}).items():
    it = call(D + "comments", {"part": "snippet", "id": c, "textFormat": "plainText"})["items"]
    who = lambda x: x["snippet"].get("authorChannelId", {}).get("value")
    old = lambda: [r for r in call(D + "comments", {"part": "snippet", "parentId": c, "maxResults": 100, "textFormat": "plainText"})["items"]]
    if not it or who(it[0]) == CH: print("VB skip", c[-6:], "gone or our own"); continue
    if any(who(r) == CH for r in old()): print("VB skip", c[-6:], "we answered already"); continue
    print("VB", c[-6:], "free to answer")
    if mode == "apply":
        call(D + "comments", {"part": "snippet"}, "POST", {"snippet": {"parentId": c, "textOriginal": t}})
        time.sleep(8); good = any(who(r) == CH for r in old()); ok &= good; print("VB OK replied" if good else "VB CHECK: sent, not seen yet", c[-6:])
        time.sleep(20)
sys.exit(0 if ok else 1)
