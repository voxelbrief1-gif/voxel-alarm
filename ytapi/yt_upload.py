"""Upload + schedule one video from a job JSON:
{"file": "...mp4", "title": "...", "description": "...", "tags": [...], "publishAt": "2026-12-22T13:30:00Z",
 "thumbnail": "...png" (optional), "categoryId": "20", "madeForKids": false, "captions": "...srt" (optional)}
Usage: python yt_upload.py job.json   |   python yt_upload.py --comment VIDEO_ID "text"  (after the video is public)
NOTE: until the API project passes Google's audit, uploads from it stay locked PRIVATE (publishAt has no effect)."""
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
v = resumable(UP + "videos?uploadType=resumable&part=snippet,status&notifySubscribers=true", meta, job["file"])
print("uploaded", v["id"], v["status"])
if job.get("thumbnail"):
    with open(job["thumbnail"], "rb") as fh:
        print("thumbnail", call(UP + f"thumbnails/set?videoId={v['id']}", method="POST", raw=fh.read(),
              headers={"Content-Type": mimetypes.guess_type(job["thumbnail"])[0] or "image/png"}).get("items", [{}])[0].get("default", {}).get("url"))
if job.get("captions"):
    print("captions", resumable(UP + "captions?uploadType=resumable&part=snippet",
          {"snippet": {"videoId": v["id"], "language": "en", "name": "English"}}, job["captions"]).get("id"))
json.dump({"videoId": v["id"], "status": v["status"]}, open("upload_result.json", "w"))
