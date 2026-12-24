"""Edit existing videos from a job JSON (list): [{"videoId": "...", "title": "...", "tags": [...], "thumbnail": "path.jpg", "comment": "..."}]
Only given fields change. Snippet update keeps description/category/languages; status (schedule) is never touched.
Usage: python yt_edit.py job.json"""
import json, sys, mimetypes
from yt_auth import call
API = "https://www.googleapis.com/youtube/v3/"; UP = "https://www.googleapis.com/upload/youtube/v3/"
RO = {"thumbnails", "channelId", "publishedAt", "channelTitle", "localized", "liveBroadcastContent"}
def show(vid, tag):
    v = call(API + "videos", {"part": "snippet,status", "id": vid})["items"][0]
    s, st = v["snippet"], v["status"]
    print(f"[{tag}] {vid} | title: {s['title']} | tags: {len(s.get('tags', []))} {s.get('tags', [])[:3]} | "
          f"privacy: {st.get('privacyStatus')} publishAt: {st.get('publishAt')} | thumb: {s['thumbnails'].get('maxres', s['thumbnails'].get('high', {})).get('url','').split('?')[0][-30:]}")
    return v
ok = True
for e in json.load(open(sys.argv[1])):
    vid = e["videoId"]
    try:
        v = show(vid, "before")
        if "title" in e or "tags" in e:
            sn = {k: x for k, x in v["snippet"].items() if k not in RO}
            if "title" in e: sn["title"] = e["title"][:100]
            if "tags" in e: sn["tags"] = e["tags"]
            call(API + "videos", {"part": "snippet"}, "PUT", {"id": vid, "snippet": sn}); print("snippet updated")
        if e.get("unschedule"):   # stays on the channel as private, never goes public by itself
            if v["status"]["privacyStatus"] != "private": raise RuntimeError("already public, left as it is")
            keep = {k: x for k, x in v["status"].items() if k in ("embeddable","license","publicStatsViewable","selfDeclaredMadeForKids","containsSyntheticMedia")}
            keep["privacyStatus"] = "private"
            call(API + "videos", {"part": "status"}, "PUT", {"id": vid, "status": keep}); print("schedule taken off")
        if e.get("publishAt"):
            keep = {k: x for k, x in v["status"].items() if k in ("privacyStatus","embeddable","license","publicStatsViewable","selfDeclaredMadeForKids","containsSyntheticMedia")}
            keep["privacyStatus"] = "private"; keep["publishAt"] = e["publishAt"]
            call(API + "videos", {"part": "status"}, "PUT", {"id": vid, "status": keep}); print("schedule set", e["publishAt"])
        if e.get("thumbnail"):
            with open(e["thumbnail"], "rb") as fh:
                call(UP + f"thumbnails/set?videoId={vid}", method="POST", raw=fh.read(),
                     headers={"Content-Type": mimetypes.guess_type(e["thumbnail"])[0] or "image/jpeg"}); print("thumbnail set")
        if e.get("comment"):
            r = call(API + "commentThreads", {"part": "snippet"}, "POST",
                     {"snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": e["comment"]}}}})
            print("comment posted", r["id"], "(pin in Studio)")
        a = show(vid, "after")
        if "title" in e and a["snippet"]["title"] != e["title"][:100]: ok = False; print("VB CHECK FAIL title")
        if e.get("publishAt"):
            from datetime import datetime as D
            f=lambda t: D.fromisoformat(t.replace("Z","+00:00"))
            if not a["status"].get("publishAt") or f(a["status"]["publishAt"]) != f(e["publishAt"]): ok = False; print("VB CHECK FAIL new schedule not set")
        elif e.get("unschedule"):
            if a["status"].get("publishAt") or a["status"]["privacyStatus"] != "private": ok = False; print("VB CHECK FAIL still scheduled")
        elif a["status"].get("publishAt") != v["status"].get("publishAt"): ok = False; print("VB CHECK FAIL schedule changed")
    except Exception as ex:
        ok = False; print("VB ERROR", vid, str(ex)[:400])
sys.exit(0 if ok else 1)
