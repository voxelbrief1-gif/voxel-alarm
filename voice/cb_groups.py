"""VoxelBrief long voice on Chatterbox emotion model (MIT), CPU. Job json = list of {"file","mood":[..],"lines":[..]} (text stays on Drive).
Each line: mood -> exaggeration/cfg, N takes (more on hook/shock/sad/funny/first/last), best by whisper match + pace; lines of a group joined
with 0.3 s pauses -> <out>/<file>.wav (24 kHz, no loudness processing) + <file>.json word times [[word,start,end]]. Logs: ids + scores only.
  python cb_groups.py <job.json> <ref.wav> <out> <shard> <nshards>"""
import os, sys, re, json, time, difflib, numpy as np, torch, soundfile as sf, librosa
from huggingface_hub import snapshot_download
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
J, REF, OUT, A, B = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count())
G = json.load(open(J, encoding="utf-8")); G = G["groups"] if isinstance(G, dict) else G
MOOD = {"warm": (0.45, 0.5), "tense": (0.6, 0.4), "sad": (0.4, 0.55), "dark": (0.45, 0.5), "curious": (0.55, 0.45),
        "funny": (0.7, 0.35), "laugh": (0.7, 0.35), "excited": (0.85, 0.3), "shock": (0.85, 0.3), "hype": (0.8, 0.32)}
KEY = ("excited", "shock", "sad", "funny", "laugh", "dark")
def par(mood):
    m = mood.lower()
    for k, v in MOOD.items():
        if k in m: return v
    return (0.5, 0.5)
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def n2w(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + n2w(n % 100))
    if n < 10000 and n % 100 and 1100 < n < 2100: return n2w(n // 100) + " " + (n2w(n % 100) if n % 100 >= 10 else "oh " + n2w(n % 100))
    if n < 1000000: return n2w(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + n2w(n % 1000))
    return n2w(n // 1000000) + " million" + ("" if n % 1000000 == 0 else " " + n2w(n % 1000000))
def norm(s):
    s = s.lower().replace(".com", " dotcom").replace("dot com", "dotcom").replace("dot-com", "dotcom").replace("ddos", "dee doss").replace("dee-doss", "dee doss").replace("a.i.", "ai").replace("%", " percent")
    s = re.sub(r"\$(\d[\d,]*)", lambda m: m.group(1) + " dollars", s)
    s = re.sub(r"\d[\d,]*", lambda m: n2w(m.group(0).replace(",", "")), s)
    return re.sub(r"[^a-z ]", " ", s.replace("-", " ")).split()
m = ChatterboxTTS.from_local(snapshot_download("ResembleAI/chatterbox", token=False), device="cpu")
asr = WhisperModel("small.en", device="cpu", compute_type="int8")
def take(text, ex, cfg, seed):
    torch.manual_seed(seed); x = m.generate(text, audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg, temperature=0.8).squeeze().numpy()
    y = librosa.resample(x, orig_sr=m.sr, target_sr=16000); heard = " ".join(s.text for s in asr.transcribe(y, language="en")[0])
    want, got = norm(text), norm(heard); r = difflib.SequenceMatcher(None, want, got).ratio(); wps = len(want) / max(.3, len(x) / m.sr)
    return r - .15 * max(0, wps - 3.8) - .15 * max(0, 1.8 - wps), r, wps, x
ONLY = set(x for x in os.environ.get("ONLY", "").split(",") if x)   # redo list: these groups only, more takes
for gi, g in enumerate(G):
    if ONLY and g["file"] not in ONLY: continue
    if gi % B != A or (not ONLY and os.path.exists(f"{OUT}/{g['file']}.wav")): continue
    t0 = time.time(); parts = []; rs = []
    for li, (text, mood) in enumerate(zip(g["lines"], g["mood"])):
        text = text.replace("Kim Dotcom", "Kim Dot Com")   # say-as: the model reads the joined name badly
        ex, cfg = par(mood); key = any(k in mood.lower() for k in KEY) or gi in (0, len(G) - 1)
        n = (6 if ONLY else 4) if key else (4 if ONLY else 2); best = None
        for k in range(n):
            t = take(text, ex, cfg, 1234 + 97 * k + li)
            if best is None or t[0] > best[0]: best = t
            if t[1] > .96 and 2.0 < t[2] < 3.8 and k >= 1: break
        print(f"  {g['file']} line {li} match {best[1]:.2f} wps {best[2]:.1f}", flush=True); x = np.trim_zeros(best[3], "fb"); parts += [x, np.zeros(int(m.sr * 0.3), dtype=x.dtype)]; rs.append(best[1])
    a = np.concatenate(parts[:-1]); p = f"{OUT}/{g['file']}"; sf.write(p + ".wav", a, m.sr)
    ws = [w for s in asr.transcribe(p + ".wav", word_timestamps=True)[0] for w in (s.words or [])]
    json.dump([[w.word.strip(), round(w.start, 3), round(w.end, 3)] for w in ws], open(p + ".json", "w"))
    print(f"{g['file']} lines {len(rs)} match min {min(rs):.2f} avg {np.mean(rs):.2f} {len(a) / m.sr:.1f}s in {time.time() - t0:.0f}s", flush=True)
