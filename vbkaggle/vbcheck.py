# VoxelBrief join + A/V check (Dec 19 2026). After a build: is the merge clean and is sound in sync?
#  1. every shot in tmp_build/list_<name>.txt has the SAME codec settings (codec, profile, size, pixel format, fps, time base)
#     -> a stream-copy join of mixed shots (e.g. some GPU, some CPU) is what makes a visible glitch at a joint
#  2. final video decodes from start to end with no error, frame times are evenly spaced (no gap / no doubled frame)
#  3. video length == audio length (<= 50 ms), audio starts at 0, frame count == length x fps
# Usage: python vbcheck.py <final.mp4> [tmp_build/list_<name>.txt] ; prints "VBCHECK OK ..." or "VBCHECK PROBLEM ..." lines
import sys, json, subprocess, shutil, os
FF = os.environ.get("VB_FF") or shutil.which("ffmpeg"); FP = os.environ.get("VB_FFPROBE") or shutil.which("ffprobe")

def probe(p, *a):
    r = subprocess.run([FP, "-v", "error", "-of", "json"] + list(a) + [p], capture_output=True, text=True)
    return json.loads(r.stdout or "{}")

def vinfo(p):
    s = probe(p, "-select_streams", "v:0", "-show_entries", "stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,time_base,has_b_frames")["streams"][0]
    return tuple(str(s.get(k)) for k in ("codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "time_base"))

def main(final, lst=None):
    probs, notes = [], []
    if lst and os.path.exists(lst):
        segs = [l.split("'")[1] for l in open(lst, encoding="utf8") if l.startswith("file ")]
        kinds = {}
        for s in segs: kinds.setdefault(vinfo(s), []).append(os.path.basename(s))
        if len(kinds) > 1: probs.append("shots have %d different codec settings: %s" % (len(kinds), "; ".join("%s x%d" % ("/".join(k), len(v)) for k, v in kinds.items())))
        else: notes.append("%d shots, one codec setting %s" % (len(segs), "/".join(next(iter(kinds)))))
    f = probe(final, "-show_entries", "stream=codec_type,start_time,duration,nb_frames,r_frame_rate")["streams"]
    v = next(s for s in f if s["codec_type"] == "video"); a = next((s for s in f if s["codec_type"] == "audio"), None)
    num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den
    vd = float(v["duration"]); nf = int(v.get("nb_frames") or 0)
    if a is None: probs.append("no audio track")
    else:
        ad = float(a["duration"]); ast = float(a.get("start_time") or 0)
        if abs(vd - ad) > 0.05: probs.append("video %.3f s vs audio %.3f s (%.0f ms apart)" % (vd, ad, abs(vd - ad) * 1000))
        if abs(ast) > 0.03: probs.append("audio starts at %.3f s" % ast)
        notes.append("video %.3f s, audio %.3f s" % (vd, ad))
    if nf and abs(nf - vd * fps) > 1.5: probs.append("%d frames for %.3f s at %.2f fps" % (nf, vd, fps))
    pts = subprocess.run([FP, "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", final], capture_output=True, text=True).stdout.split()
    ts = sorted(float(x) for x in pts if x and x != "N/A")
    gaps = [(ts[i], ts[i + 1] - ts[i]) for i in range(len(ts) - 1) if abs((ts[i + 1] - ts[i]) - 1 / fps) > 0.5 / fps]
    if gaps: probs.append("%d uneven frame steps, first at %.2f s (%.0f ms)" % (len(gaps), gaps[0][0], gaps[0][1] * 1000))
    r = subprocess.run([FF, "-v", "error", "-xerror", "-i", final, "-f", "null", "-"], capture_output=True, text=True)
    if r.returncode or r.stderr.strip(): probs.append("decode errors: " + r.stderr.strip()[-200:])
    for p in probs: print("VBCHECK PROBLEM", os.path.basename(final), "-", p)
    print("VBCHECK %s %s | %s" % ("OK" if not probs else "FAILED", os.path.basename(final), " | ".join(notes)))
    return not probs

if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 1)
