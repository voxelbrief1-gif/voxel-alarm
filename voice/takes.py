"""Many takes per line for one Short on the Chatterbox emotion model (MIT), CPU. Text comes from a private Drive json:
{"lines":[{"id":"l1","text":"..","set":[[exag,cfg,temp],..],"n":3}], "refs":["host","zac"]}  -> <out>/<ref>/<id>_<k>.wav + .json (words, match, wps)
  python takes.py <job.json> <refdir> <out> <shard> <nshards>"""
import os, sys, re, json, difflib, numpy as np, torch, soundfile as sf, librosa
from huggingface_hub import snapshot_download
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
J, RD, OUT, A, B = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
torch.set_num_threads(os.cpu_count()); D = json.load(open(J)); norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("ps five", "ps5").replace("p.s. five", "ps5")).split()
m = ChatterboxTTS.from_local(snapshot_download("ResembleAI/chatterbox", token=False), device="cpu")
asr = WhisperModel("small.en", device="cpu", compute_type="int8")
T = [(r, l, k, s) for r in D["refs"] for l in D["lines"] for k, s in enumerate(l["set"] * l.get("n", 2))]
for i, (r, l, k, s) in enumerate(T):
    if i % B != A: continue
    os.makedirs(f"{OUT}/{r}", exist_ok=True); torch.manual_seed(1000 + 37 * k + i)
    x = m.generate(l.get("say", l["text"]), audio_prompt_path=f"{RD}/{r}.wav", exaggeration=s[0], cfg_weight=s[1], temperature=s[2]).squeeze().numpy()
    x, _ = librosa.effects.trim(x, top_db=42); y = librosa.resample(x, orig_sr=m.sr, target_sr=16000)
    ws = [w for g in asr.transcribe(y, language="en", word_timestamps=True)[0] for w in (g.words or [])]
    r_ = difflib.SequenceMatcher(None, norm(l["text"]), norm(" ".join(w.word for w in ws))).ratio(); p = f"{OUT}/{r}/{l['id']}_{k}"
    sf.write(p + ".wav", x, m.sr); f0 = librosa.yin(y, fmin=70, fmax=350, sr=16000); st = float(np.std(12 * np.log2(f0 / np.median(f0))))
    json.dump({"set": s, "match": r_, "dur": len(x) / m.sr, "pitch_sd": st, "words": [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for w in ws]}, open(p + ".json", "w"))
    print(r, l["id"], k, s, "match %.2f dur %.2f pitch %.1f" % (r_, len(x) / m.sr, st), flush=True)
