"""VOICE CHECK: which lines of a voice track sound least like a real person, and why. Yardstick = real American men (voice/voice_human.json, made by vc_calib.py).
  python voice_check.py <track.wav|folder of line wavs> [--lines lines.json] [--out report.json] [--top 8] [--fast]
lines.json: [[start, end, "text"], ...] or [{"start":..,"end":..,"text":..}, ...]; without it a long track is cut at its pauses. --fast = only the measured numbers (no model download, seconds).
A score is not a human ear: it finds lines to redo, it never proves that a voice sounds real."""
import sys, os, json, glob, argparse, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, vc_core as C
A = argparse.ArgumentParser(); A.add_argument("track"); A.add_argument("--lines"); A.add_argument("--out", default="voice_check.json"); A.add_argument("--top", type=int, default=8); A.add_argument("--fast", action="store_true"); A.add_argument("--utmos", action="store_true"); A.add_argument("--rows", action="store_true")
a = A.parse_args(); X, T = {}, {}
if os.path.isdir(a.track):
    for f in sorted(glob.glob(a.track + "/*")):
        if f.endswith((".wav", ".flac", ".mp3")):
            n = os.path.basename(f).rsplit(".", 1)[0]; X[n] = C.load(f); j = f.rsplit(".", 1)[0] + ".json"
            if os.path.exists(j):
                q = json.load(open(j)); q = q.get("words", []) if isinstance(q, dict) else q; T[n] = " ".join(str(w[0]) for w in q if isinstance(w, list)).strip()
else:
    x = C.load(a.track); L = json.load(open(a.lines)) if a.lines else [[s, e, ""] for s, e in C.chunks(x)]
    for i, l in enumerate(L):
        s, e, t = (l["start"], l["end"], l.get("text", "")) if isinstance(l, dict) else l; n = "%02d@%.1fs" % (i + 1, s); X[n] = x[int(s * C.SR):int(e * C.SR)]; T[n] = t
X = {k: C.tidy(v) for k, v in X.items() if len(v) > .7 * C.SR}; S = {k: C.acoustic(v) for k, v in X.items()}
if not a.fast:
    for k, v in X.items(): S[k]["det"] = C.detector(v)
if a.utmos:
    import soundfile as sf
    d = tempfile.mkdtemp()
    for k, v in X.items(): sf.write(f"{d}/{k}.wav", v, C.SR)
    for k, v in C.utmos(d).items(): S[k]["utmos"] = v
if a.rows:
    for k in S: print("ROW", k, json.dumps({q: (round(w, 3) if isinstance(w, float) else w) for q, w in S[k].items()}))
json.dump({"lines": S, "text": T}, open(a.out, "w"))
