"""Set the cover (thumbnail) of ONE named video on our own channel, then read it back. Used by yt_api.yml mode=cover.
Usage: CHANNEL=voxelbrief|playnox python yt_cover.py VIDEO_ID cover.jpg
Refuses: a video of another channel, a token of another channel, anything but a jpg under 2 MB, a wide cover on an already
public video (its A/B/C test may be running). Changes nothing but the cover. The log is public: no titles in it."""
import os, re, sys
from yt_auth import call
API = "https://www.googleapis.com/youtube/v3/"; UP = "https://www.googleapis.com/upload/youtube/v3/"
OWN = {"voxelbrief": "UC-L887lbfM2DsW5RoH--Jew", "playnox": "UCavG0YJXc25KSWhZY2IG7vw"}

def stop(m): print("VB STOP:", m); sys.exit(1)

def jpg_size(b):
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF: return None
        m, n = b[i+1], int.from_bytes(b[i+2:i+4], "big")
        if m in (0xC0, 0xC1, 0xC2): return int.from_bytes(b[i+7:i+9], "big"), int.from_bytes(b[i+5:i+7], "big")
        i += 2 + n
    return None

def read(vid):
    it = call(API + "videos", {"part": "snippet,status", "id": vid}).get("items", [])
    return it[0] if it else None

def main(vid, path):
    want = OWN.get(os.environ.get("CHANNEL", "").strip().lower()) or stop("channel must be voxelbrief or playnox")
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", vid): stop("video id is not valid")
    b = open(path, "rb").read()
    if b[:3] != b"\xff\xd8\xff" or not jpg_size(b): stop("cover is not a jpg")
    if len(b) >= 2_000_000: stop(f"cover is {len(b)} bytes, must be under 2 MB")
    w, h = jpg_size(b)
    me = call(API + "channels", {"part": "id", "mine": "true"})["items"][0]["id"]
    if me != want: stop("the sign-in belongs to another channel")
    v = read(vid)
    if not v or v["snippet"]["channelId"] != want: stop("this video is not on that channel")
    if v["status"]["privacyStatus"] == "public" and w > h: stop("wide cover on a public video: use Studio, an A/B/C test may be running")
    r = call(UP + "thumbnails/set", {"videoId": vid}, "POST", raw=b, headers={"Content-Type": "image/jpeg"})
    if not r.get("items"): stop("YouTube sent no thumbnail back")
    a = read(vid)
    same = all(v["snippet"].get(k) == a["snippet"].get(k) for k in ("title", "description", "tags", "categoryId")) and \
        all(v["status"].get(k) == a["status"].get(k) for k in ("privacyStatus", "publishAt", "selfDeclaredMadeForKids", "containsSyntheticMedia"))
    sizes = {k: f"{t.get('width')}x{t.get('height')}" for k, t in a["snippet"]["thumbnails"].items()}
    print(f"VB: cover sent {w}x{h}, {len(b)} bytes, video {vid}, {a['status']['privacyStatus']}, publishAt {a['status'].get('publishAt')}")
    print("VB: YouTube now lists sizes", sizes)
    if not same: stop("something besides the cover differs before/after, check the video in Studio")
    print("VB: COVER OK, title, text, tags, time unchanged")

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
