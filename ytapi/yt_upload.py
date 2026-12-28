"""Upload + schedule one video from a job JSON:
{"file": "...mp4", "title": "...", "description": "...", "tags": [...], "publishAt": "2026-12-22T13:30:00Z",
 "thumbnail": "...png" (optional), "categoryId": "20", "madeForKids": false, "captions": "...srt" (optional)}
Usage: python yt_upload.py job.json   |   python yt_upload.py --comment VIDEO_ID "text"  (after the video is public)
Optional "video_from": "vbsafe:BUILDS/.../x.mp4" = big video on another of our Drives, fetched by the workflow to "file"; "sha256" checks it.
Since Nov 2, 2026 uploads from an unverified project are no longer locked private (YouTube revision history). privacyStatus is ALWAYS sent.
Stops if one of the last 50 uploads already has the same title, so a second start can't make a second copy."""
import json, os, sys, mimetypes, urllib.request
from yt_auth import call, token
UP = "https://www.googleapis.com/upload/youtube/v3/"
def resumable(url, meta, path):
    size = os.path.getsize(path); mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    req = urllib.request.Request(url, data=json.dumps(meta).encode() if meta else b"", method="POST", headers={
        "Authorization": "Bearer " + token(), "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": mime})
    loc = urllib.request.urlopen(req, timeout=60).headers["Location"]
    with open(path, "rb") as fh:
        req = urllib.request.Request(loc, data=fh.read(), method="PUT", headers={"Authorization": "Bearer " + token(), "Content-Type": mime})
        with urllib.request.urlopen(req, timeout=1800) as r: return json.load(r)
if sys.argv[1] == "--comment":
    r = call("https://www.googleapis.com/youtube/v3/commentThreads", {"part": "snippet"}, "POST",
             {"snippet": {"videoId": sys.argv[2], "topLevelComment": {"snippet": {"textOriginal": sys.argv[3]}}}})
    print("comment posted", r["id"], "(pin it in Studio: the API cannot pin)"); sys.exit()
job = json.load(open(sys.argv[1]))
meta = {"snippet": {"title": job["title"][:100], "description": job.get("description", "")[:5000], "tags": job.get("tags", []),
        "categoryId": job.get("categoryId", "20"), "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": job.get("madeForKids", False)}}
if job.get("publishAt"): meta["status"]["publishAt"] = job["publishAt"]
if not job.get("publishAt"): sys.exit("VB STOP: no publishAt")
if job.get("sha256"):
    import hashlib
    h = hashlib.sha256()
    with open(job["file"], "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    if h.hexdigest() != job["sha256"]: sys.exit("VB STOP: video file differs from the checked one")
D = "https://www.googleapis.com/youtube/v3/"
ch = call(D + "channels", {"part": "contentDetails", "mine": "true"})["items"][0]
if job.get("channelId") != ch["id"]: sys.exit("VB STOP: wrong channel " + ch["id"])
last = call(D + "playlistItems", {"part": "snippet", "playlistId": ch["contentDetails"]["relatedPlaylists"]["uploads"], "maxResults": 50})["items"]
if any(i["snippet"]["title"] == meta["snippet"]["title"] for i in last): sys.exit("VB STOP: a video with this title is already on the channel")
v = resumable(UP + "videos?uploadType=resumable&part=snippet,status&notifySubscribers=true", meta, job["file"])
print("VB: uploaded", v["id"], v["status"], flush=True)
json.dump({"videoId": v["id"], "status": v["status"]}, open("upload_result.json", "w"))
if job.get("thumbnail"):
    with open(job["thumbnail"], "rb") as fh:
        print("thumbnail", call(UP + f"thumbnails/set?videoId={v['id']}", method="POST", raw=fh.read(),
              headers={"Content-Type": mimetypes.guess_type(job["thumbnail"])[0] or "image/png"}).get("items", [{}])[0].get("default", {}).get("url"))
if job.get("captions"):
    print("captions", resumable(UP + "captions?uploadType=resumable&part=snippet",
          {"snippet": {"videoId": v["id"], "language": "en", "name": "English"}}, job["captions"]).get("id"))
json.dump({"videoId": v["id"], "status": v["status"]}, open("upload_result.json", "w"))
r = call(D + "videos", {"part": "status,contentDetails,processingDetails", "id": v["id"]})["items"][0]
print("VB: read back", v["id"], r["status"].get("privacyStatus"), r["status"].get("publishAt"), r["status"].get("uploadStatus"), flush=True)
