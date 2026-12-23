# UTMOS naturalness + whisper word match + pitch movement (semitones std; flat/robotic ~<2) for every wav in a folder
import sys, os, re, json, torch, librosa, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lines import HOOK, SAD, REFTXT, STORY
from faster_whisper import WhisperModel
D = sys.argv[1]; mos = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True)
wm = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()
TX = {"HOOK": HOOK, "SAD": SAD, "STORY": " ".join(s[0] for s in STORY)}
res = {}
for f in sorted(os.listdir(D)):
    if not f.endswith(".wav"): continue
    k = f[:-4]; y, _ = librosa.load(os.path.join(D, f), sr=16000)
    s = float(np.mean([mos(torch.tensor(y[i:i + 16000 * 8]).unsqueeze(0), 16000).item() for i in range(0, max(1, len(y) - 16000), 16000 * 8)]))
    heard = " ".join(x.text for x in wm.transcribe(y, language="en")[0]).strip()
    want = norm(REFTXT if k.startswith("ref_") else next((v for kk, v in TX.items() if k.endswith(kk)), "")); got = set(norm(heard))
    f0, _, _ = librosa.pyin(y[: 16000 * 20], fmin=60, fmax=300, sr=16000, frame_length=1024); f0 = f0[~np.isnan(f0)]
    st = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 10 else 0.0
    res[k] = {"mos": round(s, 2), "words": round(sum(w in got for w in want) / max(1, len(want)), 2), "pitch_st": round(st, 1), "sec": round(len(y) / 16000, 1), "heard": heard}
    print("SCORE %.2f words %.2f pitch %.1f %5.1fs %s" % (res[k]["mos"], res[k]["words"], st, len(y) / 16000, k), flush=True)
json.dump(res, open(os.path.join(D, "scores.json"), "w"), indent=1)
