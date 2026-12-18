"""VoxelBrief reference measure (runs on the laptop, light: <=480p, analysis only, files deleted after).
Measures cut timing (PySceneDetect) + speaking pace, then asks free Groq for tone/humor beats.
Keeps only numbers + a short tone note; no footage or script is kept.
Gentle on YouTube: one video at a time, 20 s pause between videos, and it STOPS at the first
"429 Too Many Requests" on a video download (never retries into a rate limit).
usage:  python measure_refs.py            (uses the 7 default reference videos)
"""
import os, re, sys, json, glob, time, uuid, statistics, urllib.request
import yt_dlp
from scenedetect import detect, AdaptiveDetector

IDS = sys.argv[1:] or ["SBwvcc1oz_s", "ulJMXOpW8kw", "lDkXRtu0JMA",            # longs
                       "xVx-k3hXTlA", "5fALfyX7tno", "XaH-9otst6s", "uz-Iq7nCfnA"]  # Shorts
OUT = "VB_ref_measure.txt"
lines, tx = [], []

# Groq key (read from keys.env, never printed)
key = os.environ.get("GROQ_API_KEY", "")
for p in ["keys.env", os.path.join("tools", "keys.env"), os.path.join("..", "tools", "keys.env"),
          os.path.expanduser(r"~\Downloads\voxelbrief\tools\keys.env"), os.path.expanduser(r"~\Desktop\keys.env")]:
    if not key and os.path.exists(p):
        for l in open(p, encoding="utf-8", errors="ignore"):
            if l.strip().startswith("GROQ_API_KEY="): key = l.split("=", 1)[1].strip().strip('"')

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

def whisper(path):
    """Groq whisper on a small audio file -> '[12s] text ...' (used only when captions can't be fetched)."""
    bnd = uuid.uuid4().hex
    data = open(path, "rb").read()
    body = b"".join([
        f"--{bnd}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper-large-v3-turbo\r\n".encode(),
        f"--{bnd}\r\nContent-Disposition: form-data; name=\"response_format\"\r\n\r\nverbose_json\r\n".encode(),
        f"--{bnd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a{os.path.splitext(path)[1]}\"\r\n"
        f"Content-Type: application/octet-stream\r\n\r\n".encode(), data, f"\r\n--{bnd}--\r\n".encode()])
    req = urllib.request.Request("https://api.groq.com/openai/v1/audio/transcriptions", data=body,
                                 headers={"Authorization": "Bearer " + key, "User-Agent": "vb-measure/1.0",
                                          "Content-Type": f"multipart/form-data; boundary={bnd}"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    return " ".join(f"[{int(s['start'])}s] {s['text'].strip()}" for s in r.get("segments", []))

print("yt-dlp", yt_dlp.version.__version__, flush=True)
subs_ok = True          # after one 429 on captions, stop asking YouTube for captions (use whisper instead)
for i, vid in enumerate(IDS, 1):
    if i > 1: time.sleep(20)
    print(f"[{i}/{len(IDS)}] {vid} ...", flush=True)
    warns = []
    class Log:
        def debug(self, m): pass
        def info(self, m): pass
        def warning(self, m): warns.append(str(m))
        def error(self, m): warns.append(str(m))
    base = {"quiet": True, "logger": Log(), "outtmpl": f"ref_{vid}.%(ext)s", "sleep_interval_requests": 1}
    url = f"https://www.youtube.com/watch?v={vid}"
    try:
        with yt_dlp.YoutubeDL({**base, "skip_download": True, "ignore_no_formats_error": True}) as y:
            info = y.extract_info(url, download=False)
    except Exception as e:
        lines.append(f"{vid}: info failed: {str(e)[:150]} | {' / '.join(warns)[:200]}")
        if "429" in str(e): lines.append("STOPPED: YouTube rate limit (429). Try again another day."); break
        continue
    dur = float(info.get("duration") or 0)
    title = (info.get("title") or "")[:60]
    fl = info.get("formats") or []
    vids = [f for f in fl if f.get("vcodec") not in (None, "none") and f.get("url")]
    good = sorted([f for f in vids if 240 <= (f.get("height") or 0) <= 480],
                  key=lambda f: ((f.get("height") or 0), 0 if f.get("ext") == "mp4" else 1, f.get("tbr") or 9999))
    pick = (good or sorted(vids, key=lambda f: (f.get("height") or 9999)))[:1]
    stop = False
    if pick:
        try:
            with yt_dlp.YoutubeDL({**base, "format": pick[0]["format_id"]}) as y:
                y.download([url])
        except Exception as e:
            lines.append(f"{vid}: video failed ({pick[0].get('format_id')}): {str(e)[:120]}")
            stop = "429" in str(e)
    else:
        lines.append(f"{vid}: no video formats listed ({len(fl)} total) | {' / '.join(warns)[:250]}")
    mp4 = next(iter([f for f in glob.glob(f"ref_{vid}.*") if not f.endswith((".vtt", ".part", ".ytdl"))]), None)
    kind = "SHORT" if dur <= 90 else "LONG"
    if mp4:
        scenes = detect(mp4, AdaptiveDetector())
        starts = [s[0].get_seconds() for s in scenes] or [0.0]
        shots = [b - a for a, b in zip(starts, starts[1:] + [dur])]
        cnt = lambda t: sum(1 for s in starts if 0 < s <= t)
        part = lambda a, b: [x for x, s in zip(shots, starts) if a <= s < b]
        lines.append(f"{kind} {vid} '{title}' {dur:.0f}s | shots {len(shots)} | avg {statistics.mean(shots):.2f}s | "
                     f"median {statistics.median(shots):.2f}s | cuts 0-3s {cnt(3)}, 0-8s {cnt(8)}, 0-15s {cnt(15)}")
        segs = [(a, b) for a, b in [(0, 15), (15, 60), (60, 180), (180, 99999)] if a < dur]
        lines.append("   avg shot by part: " + ", ".join(
            f"{a}-{min(b, int(dur))}s {statistics.mean(part(a, b)):.1f}s" for a, b in segs if part(a, b)))
        try: os.remove(mp4)
        except OSError: pass
    else:
        lines.append(f"{kind} {vid} '{title}' {dur:.0f}s | no video for cut timing")
    # transcript: YouTube captions first, else Groq whisper on the smallest audio track
    t, src = "", ""
    if subs_ok and not stop:
        try:
            with yt_dlp.YoutubeDL({**base, "skip_download": True, "ignore_no_formats_error": True,
                                   "writeautomaticsub": True, "writesubtitles": True,
                                   "subtitleslangs": ["en", "en-orig"], "subtitlesformat": "vtt"}) as y:
                y.extract_info(url, download=True)
            subs = glob.glob(f"ref_{vid}*.vtt")
            if subs: t, src = vtt_text(subs[0]), "captions"
        except Exception as e:
            if "429" in str(e): subs_ok = False
    if not t and key and not stop:
        auds = sorted([f for f in fl if f.get("acodec") not in (None, "none") and f.get("vcodec") in (None, "none")
                       and f.get("url")], key=lambda f: f.get("abr") or f.get("tbr") or 9999)
        if auds:
            try:
                with yt_dlp.YoutubeDL({**base, "format": auds[0]["format_id"]}) as y:
                    y.download([url])
                a = next(iter([f for f in glob.glob(f"ref_{vid}.*") if not f.endswith((".vtt", ".part", ".ytdl"))]), None)
                if a and os.path.getsize(a) < 24_000_000: t, src = whisper(a), "whisper"
            except Exception as e:
                lines.append(f"   transcript failed: {str(e)[:100]}")
                stop = stop or "429" in str(e)
    if t:
        words = len(re.sub(r"\[\d+s\]", "", t).split())
        lines.append(f"   speech {60 * words / max(dur, 1):.0f} words/min ({src})")
        tx.append(f"=== {kind} {vid} ({dur:.0f}s) ===\n{t[:5000]}")
    else:
        lines.append("   no transcript")
    for f in glob.glob(f"ref_{vid}*"):
        try: os.remove(f)
        except OSError: pass
    if stop:
        lines.append("STOPPED: YouTube rate limit (429). Try again another day."); break

if tx and key:
    prompt = ("Analyse DELIVERY STYLE only (we will not copy any words). For each video give one line: tone (hype/calm/"
              "sarcastic/etc), number of joke or meme or laugh beats with timestamps, jokes per minute, hook pattern of the "
              "first 15 s, ending type (loop/question/CTA). Then 2 lines: common pattern of the longs, common pattern of "
              "the Shorts. Keep it under 25 lines. If unsure, say unsure.\n\n" + "\n\n".join(tx))
    body = json.dumps({"model": "llama-3.3-70b-versatile", "max_tokens": 1500, "temperature": 0.2,
                       "messages": [{"role": "user", "content": prompt[:28000]}]}).encode()
    req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + key, "User-Agent": "vb-measure/1.0", "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=120))
        lines.append("\nTONE / HUMOR:\n" + r["choices"][0]["message"]["content"].strip())
    except Exception as e:
        lines.append(f"tone step failed: {str(e)[:100]}")
elif tx:
    lines.append("tone step skipped: no GROQ key found")
open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("\n===== COPY FROM HERE =====\n" + "\n".join(lines) + "\n===== END =====")
