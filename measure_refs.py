"""VoxelBrief reference measure (runs on the laptop, light: 360p, analysis only, files deleted after).
Measures cut timing (PySceneDetect) + speaking pace from auto captions, then asks free Groq for tone/humor beats.
Keeps only numbers + a short tone note; no footage or script is kept.
usage:  python measure_refs.py            (uses the 7 default reference videos)
"""
import os, re, sys, json, glob, statistics, urllib.request
import yt_dlp
from scenedetect import detect, AdaptiveDetector

IDS = sys.argv[1:] or ["SBwvcc1oz_s", "ulJMXOpW8kw", "lDkXRtu0JMA",            # longs
                       "xVx-k3hXTlA", "5fALfyX7tno", "XaH-9otst6s", "uz-Iq7nCfnA"]  # Shorts
OUT = "VB_ref_measure.txt"
lines, tx = [], []

def vtt_text(path):
    out, last = [], ""
    for block in open(path, encoding="utf-8", errors="ignore").read().split("\n\n"):
        m = re.search(r"(\d+):(\d+):(\d+)\.\d+ -->", block)
        if not m: continue
        t = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3])
        txt = " ".join(l for l in block.splitlines()[1:] if "-->" not in l)
        txt = re.sub(r"<[^>]+>", "", txt).strip()
        if txt and txt != last:
            out.append(f"[{t}s] {txt}"); last = txt
    return " ".join(out)

for i, vid in enumerate(IDS, 1):
    print(f"[{i}/{len(IDS)}] {vid} ...", flush=True)
    opts = {"quiet": True, "no_warnings": True, "format": "18/worst[ext=mp4][height>=240]/worst",
            "outtmpl": f"ref_{vid}.%(ext)s", "writeautomaticsub": True, "writesubtitles": True,
            "subtitleslangs": ["en", "en-US", "en-orig"], "subtitlesformat": "vtt"}
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            info = y.extract_info(f"https://www.youtube.com/watch?v={vid}", download=True)
    except Exception as e:
        lines.append(f"{vid}: download failed: {str(e)[:120]}"); continue
    dur = float(info.get("duration") or 0)
    title = (info.get("title") or "")[:60]
    mp4 = next(iter(glob.glob(f"ref_{vid}.mp4")), None)
    shots = []
    if mp4:
        scenes = detect(mp4, AdaptiveDetector())
        starts = [s[0].get_seconds() for s in scenes] or [0.0]
        shots = [b - a for a, b in zip(starts, starts[1:] + [dur])]
        cnt = lambda t: sum(1 for s in starts if 0 < s <= t)
        part = lambda a, b: [x for x, s in zip(shots, starts) if a <= s < b]
        kind = "SHORT" if dur <= 90 else "LONG"
        lines.append(f"{kind} {vid} '{title}' {dur:.0f}s | shots {len(shots)} | avg {statistics.mean(shots):.2f}s | "
                     f"median {statistics.median(shots):.2f}s | cuts 0-3s {cnt(3)}, 0-8s {cnt(8)}, 0-15s {cnt(15)}")
        segs = [(a, b) for a, b in [(0, 15), (15, 60), (60, 180), (180, 99999)] if a < dur]
        lines.append("   avg shot by part: " + ", ".join(
            f"{a}-{min(b, int(dur))}s {statistics.mean(part(a, b)):.1f}s" for a, b in segs if part(a, b)))
    subs = glob.glob(f"ref_{vid}*.vtt")
    if subs:
        t = vtt_text(subs[0])
        words = len(re.sub(r"\[\d+s\]", "", t).split())
        lines.append(f"   speech {60 * words / max(dur, 1):.0f} words/min")
        tx.append(f"=== {vid} ({dur:.0f}s) ===\n{t[:5000]}")
    else:
        lines.append("   no captions")
    for f in glob.glob(f"ref_{vid}*"):
        try: os.remove(f)
        except OSError: pass

# tone + humor via free Groq (key read from keys.env, never printed)
key = os.environ.get("GROQ_API_KEY", "")
for p in ["keys.env", os.path.join("tools", "keys.env"), os.path.join("..", "tools", "keys.env"),
          os.path.expanduser(r"~\Downloads\voxelbrief\tools\keys.env"), os.path.expanduser(r"~\Desktop\keys.env")]:
    if not key and os.path.exists(p):
        for l in open(p, encoding="utf-8", errors="ignore"):
            if l.strip().startswith("GROQ_API_KEY="): key = l.split("=", 1)[1].strip().strip('"')
if tx and key:
    prompt = ("Analyse DELIVERY STYLE only (we will not copy any words). For each video give one line: tone (hype/calm/"
              "sarcastic/etc), number of joke or meme or laugh beats with timestamps, jokes per minute, hook pattern of the "
              "first 15 s, ending type (loop/question/CTA). Then 2 lines: common pattern of the longs, common pattern of "
              "the Shorts. Keep it under 25 lines. If unsure, say unsure.\n\n" + "\n\n".join(tx))
    body = json.dumps({"model": "llama-3.3-70b-versatile", "max_tokens": 1500, "temperature": 0.2,
                       "messages": [{"role": "user", "content": prompt[:28000]}]}).encode()
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))
        lines.append("\nTONE / HUMOR:\n" + r["choices"][0]["message"]["content"].strip())
    except Exception as e:
        lines.append(f"tone step failed: {str(e)[:100]}")
elif tx:
    lines.append("tone step skipped: no GROQ key found")
open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("\n===== COPY FROM HERE =====\n" + "\n".join(lines) + "\n===== END =====")
