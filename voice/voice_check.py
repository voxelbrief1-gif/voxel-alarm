"""VOICE CHECK: which lines of a voice track sound least like a real person, and the likely reason. Tested Dec 24 2026 on real men vs our voices (voice_human.json).
  python voice_check.py <track.wav | folder of wavs> [--lines lines.json] [--out report.json] [--top 8] [--fast]
folder: one wav per line or several takes/reads; <name>.json with word times beside a wav is used when there. lines.json: [[start, end, "text"], ...] or [{"start","end","text"}, ...].
Without lines a long wav is cut at its pauses. real = 0-1, mark 0.40 (85% of real clips reach it, 17% of our Chatterbox/Orpheus clips).
Best use: compare takes or voices of the SAME line and keep the higher one. It does not hear acting, accent or age, and a new voice engine can fool it: a high score is no proof.
--fast = only measured pitch/pause/speed (seconds, no model). Those numbers explain a weak line; on their own they can't tell a person from a computer."""
import sys, os, json, glob, argparse, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, vc_core as C, vc_rank as R
A = argparse.ArgumentParser(); A.add_argument("track"); A.add_argument("--lines"); A.add_argument("--out", default="voice_check.json"); A.add_argument("--top", type=int, default=8); A.add_argument("--fast", action="store_true"); A.add_argument("--max", type=int, default=400)
a = A.parse_args(); X, I = {}, {}; H = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_human.json"))); MARK = H["real_mark"]
def words(j):
    q = json.load(open(j)); q = q.get("words", []) if isinstance(q, dict) else q; return [w for w in q if isinstance(w, list) and len(w) >= 3]
def add(f, n, x, L, W):
    if not L: L = [[s, e, ""] for s, e in C.chunks(x)] if len(x) > 11 * C.SR else [[0, len(x) / C.SR, ""]]
    for i, l in enumerate(L):
        s, e, t = (l["start"], l["end"], l.get("text", "")) if isinstance(l, dict) else l; k = n if len(L) == 1 else "%s#%02d" % (n, i + 1); y = x[int(s * C.SR):int(e * C.SR)]
        if len(y) > .8 * C.SR: X[k] = C.tidy(y); I[k] = {"from": n, "start": round(s, 2), "end": round(e, 2), "text": t or " ".join(str(w[0]) for w in W if s <= (w[1] + w[2]) / 2 < e)}
fs = sorted(f for f in glob.glob(a.track + "/*") if f.endswith((".wav", ".flac", ".mp3"))) if os.path.isdir(a.track) else [a.track]
for f in fs[:a.max]:
    j = f.rsplit(".", 1)[0] + ".json"; add(f, os.path.basename(f).rsplit(".", 1)[0], C.load(f), json.load(open(a.lines)) if a.lines else None, words(j) if os.path.exists(j) else [])
for k, x in X.items():
    m = C.acoustic(x); w, why = R.weak(m, H["pct"]) if "pitch_sd" in m else (0, []); I[k].update(numbers={q: (round(v, 3) if v is not None else None) for q, v in m.items()}, odd=w, why=[q[0] for q in why])
    if not a.fast: I[k]["real"] = round(C.detector(x), 2)
rank = sorted(I, key=lambda k: (I[k].get("real", 0) - .08 * min(I[k]["odd"], 3), k))
print("LINES", len(I), "" if a.fast else "| at or above mark %.2f: %.0f%% (real people 85%%) | median %.2f" % (MARK, 100 * np.mean([v["real"] >= MARK for v in I.values()]), np.median([v["real"] for v in I.values()])))
G = collections.defaultdict(list); [G[v["from"]].append(v) for v in I.values()]
if 1 < len(G) < len(I) or len(G) > 1 and len(G) < 40:
    for n in sorted(G, key=lambda n: -np.mean([v.get("real", 0) for v in G[n]])): print("FILE %-26s real %s odd %.2f lines %d" % (n, "%.2f" % np.mean([v["real"] for v in G[n]]) if not a.fast else "-", np.mean([v["odd"] for v in G[n]]), len(G[n])))
print("WEAKEST LINES")
for k in rank[:a.top]: print("  %-26s %6.1fs real %s  %s" % (k, I[k]["start"], I[k].get("real", "-"), "; ".join(I[k]["why"][:3]) or "numbers normal, the sound itself gives it away"))
json.dump({"mark": MARK, "order_weakest_first": rank, "lines": I}, open(a.out, "w"), indent=1)
