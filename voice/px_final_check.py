"""Finished mixes (voice + music + effects): transcript against the script and the voice check. python px_final_check.py job.json out 0
job: {"files": {"name.mp3": "the script text"}}   files + report live in the private job folder; the log shows numbers only"""
import sys, json, os, subprocess, re, difflib
subprocess.run([sys.executable, "-m", "pip", "-q", "install", "praat-parselmouth", "librosa"]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vc_core as C, librosa
from faster_whisper import WhisperModel
J = json.load(open(sys.argv[1])); B = "gdsafe:PX_build/" + os.environ["JOB"] + "/"; W = WhisperModel("medium.en", device="cpu", compute_type="int8"); N = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("-", " ")).split(); rep = {}
for f, tx in J["files"].items():
    subprocess.run(["rclone", "copyto", B + f, f, "-q"]); ws = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in W.transcribe(librosa.load(f, sr=16000)[0], word_timestamps=True, vad_filter=False, condition_on_previous_text=False)[0] for w in s.words]
    a, b = N(tx), N(" ".join(w[0] for w in ws)); T = [t for w in ws for t in [w[1]] * len(N(w[0]))]
    d = [[" ".join(a[x:y]), " ".join(b[u:v]), T[min(u, len(T) - 1)]] for g, x, y, u, v in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if g != "equal"]
    Q = []; st = 0        # 5 to 10 s pieces, cut at sentence ends (music never goes silent)
    for i, w in enumerate(ws):
        if i == len(ws) - 1 or (w[0][-1] in '.?!' and w[2] - ws[st][1] > 5) or w[2] - ws[st][1] > 10: Q.append((max(0, ws[st][1] - .1), w[2] + .1)); st = i + 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "x.wav"]); X = C.load("x.wav"); r = [[round(s, 1), round(float(C.detector(C.tidy(X[int(s * C.SR):int(e * C.SR)]))), 2)] for s, e in Q]
    v = sorted(q[1] for q in r); rep[f] = {"diff": d, "real": r, "words": ws}; print("FILE", f, "words", len(a), "differences", len(d), "voice min/median", v[0], v[len(v) // 2], "under 0.40:", sum(q < .4 for q in v), "of", len(v), flush=True)
json.dump(rep, open("final_check.json", "w")); subprocess.run(["rclone", "copyto", "final_check.json", B + "final_check.json", "-q"]); print("DONE")
