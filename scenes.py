"""On-demand reference pattern measure: cut timing (PySceneDetect), pace and tone/humor beats.
Only numbers/patterns are kept; no footage or script is stored beyond the run.
usage: python scenes.py "id1,id2,..."  -> scenes_out.md
"""
import json, os, subprocess, sys, statistics, re
ids = [x.strip() for x in sys.argv[1].split(",") if x.strip()]
out = ["# Reference pattern measure\n"]
tx_all = []
for vid in ids:
    url = f"https://www.youtube.com/watch?v={vid}"
    mp4 = f"{vid}.mp4"
    r = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "18/worst[ext=mp4]/worst", "-o", mp4, url],
                       capture_output=True, text=True, timeout=600)
    if not os.path.exists(mp4):
        out.append(f"## {vid}: download failed ({(r.stderr or r.stdout).strip().splitlines()[0][:120] if (r.stderr or r.stdout).strip() else '?'})")
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
            tr = YouTubeTranscriptApi().fetch(vid)
            text = " ".join(f"[{int(s.start)}s] {s.text}" for s in tr)
            dur = max((s.start + s.duration) for s in tr)
            out.append(f"- captions OK, words/min {60*len(re.sub(r'\\[\\d+s\\]','',text).split())/max(dur,1):.0f}")
            tx_all.append(f"=== VIDEO {vid} ({dur:.0f}s) ===\n{text[:7000]}")
        except Exception as e:
            out.append(f"- captions failed: {type(e).__name__}")
        out.append(""); continue
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout.strip() or 0)
    subprocess.run(["scenedetect", "-q", "-i", mp4, "detect-adaptive", "list-scenes", "-f", f"{vid}_scenes.csv", "-s"],
                   capture_output=True, text=True, timeout=900)
    cuts = []
    try:
        for line in open(f"{vid}_scenes.csv").read().splitlines()[1:]:
            p = line.split(",")
            if len(p) > 3 and p[0].strip().isdigit():
                cuts.append(float(p[3]))  # start seconds
    except Exception as e:
        out.append(f"## {vid}: scenedetect failed {e}\n")
    starts = sorted(cuts)
    shots = [b - a for a, b in zip(starts, starts[1:] + [dur])] if starts else []
    def cnt(t): return sum(1 for s in starts if 0 < s <= t)
    seg = lambda a, b: [x for x, s in zip(shots, starts) if a <= s < b]
    line = (f"## {vid}  dur {dur:.0f}s  shots {len(shots)}  avg {statistics.mean(shots):.2f}s  median {statistics.median(shots):.2f}s"
            if shots else f"## {vid} dur {dur:.0f}s no shots")
    out.append(line)
    if shots:
        out.append(f"- cuts in first 3s {cnt(3)}, 8s {cnt(8)}, 15s {cnt(15)}, 30s {cnt(30)}; cuts/min overall {60*len(shots)/dur:.1f}")
        for a, b in [(0, 15), (15, 60), (60, 180), (180, 99999)]:
            s = seg(a, b)
            if s: out.append(f"- shots {a}-{min(b,dur):.0f}s: n {len(s)} avg {statistics.mean(s):.2f}s")
        out.append(f"- longest shots: {sorted(shots)[-3:]}")
    # transcript: captions first, else Groq Whisper
    text = ""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        tr = YouTubeTranscriptApi().fetch(vid)
        text = " ".join(f"[{int(s.start)}s] {s.text}" for s in tr)
    except Exception as e:
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-ac", "1", "-b:a", "32k", f"{vid}.mp3"], timeout=300)
            subprocess.run([sys.executable, "vb_router.py", "transcribe", f"{vid}.mp3", f"{vid}_tx.json"], timeout=600)
            j = json.load(open(f"{vid}_tx.json"))
            segs = j.get("segments") or []
            text = " ".join(f"[{int(s.get('start',0))}s] {s.get('text','')}" for s in segs) or j.get("text", "")
        except Exception as e2:
            text = ""
            out.append(f"- transcript failed: {e} / {e2}")
    if text:
        words = len(re.sub(r"\[\d+s\]", "", text).split())
        out.append(f"- words/min {60*words/max(dur,1):.0f}")
        tx_all.append(f"=== VIDEO {vid} ({dur:.0f}s) ===\n{text[:7000]}")
    out.append("")
if tx_all:
    sys.path.insert(0, ".")
    from vb_router import ask
    prompt = ("You analyse delivery style only (we will NOT copy any words). For EACH video below give: "
              "1) tone in one line (e.g. hype, calm explainer, sarcastic), 2) number of joke/humor/meme/laugh beats and their "
              "timestamps, 3) jokes per minute, 4) how the first 15 s hooks (pattern, not words), 5) how it ends (loop/question/CTA). "
              "Then 3 lines: common pattern across longs, common pattern across Shorts. Be factual; if unsure say unsure.\n\n"
              + "\n\n".join(tx_all))
    try:
        out.append("# Tone / humor (free model)\n" + ask("draft", prompt, max_tokens=3000))
    except TypeError:
        out.append("# Tone / humor (free model)\n" + ask("draft", prompt))
    except Exception as e:
        out.append(f"tone step failed: {e}")
open("scenes_out.md", "w").write("\n".join(out))
print("\n".join(out))
