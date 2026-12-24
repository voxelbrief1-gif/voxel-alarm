"""Qwen3-TTS takes on CPU, same job json as takes.py (line keys: id, text, say, instr). engines: aiden | ryan | design
  python qwen_takes.py <job.json> <out> <shard> <nshards>   -> <out>/<engine>/<id>_<k>.wav + .json"""
import os, sys, re, json, time, difflib, numpy as np, torch, soundfile as sf, librosa
from huggingface_hub import model_info
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
J, OUT, A, B = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); D = json.load(open(J)); torch.set_num_threads(os.cpu_count())
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("ps five", "ps5").replace("p s five", "ps5").replace("p.s. five", "ps5")).split()
asr = WhisperModel("small.en", device="cpu", compute_type="int8"); T = [(e, l, k) for e in D["qwen"] for k in range(D.get("qn", 2)) for l in D["lines"]]; T = [t for i, t in enumerate(T) if i % B == A]; T.sort(key=lambda t: t[0] == "design"); M = {}
def model(kind):
    if kind not in M:
        M.clear(); i = "Qwen/Qwen3-TTS-12Hz-1.7B-" + kind; print(i, "licence:", (model_info(i, token=False).card_data or {}).get("license"), flush=True); M[kind] = Qwen3TTSModel.from_pretrained(i, device_map="cpu", dtype=torch.float32)
    return M[kind]
for e, l, k in T:
    t0 = time.time(); torch.manual_seed(500 + 31 * k + int(re.sub(r"\D", "", l["id"]) or 0)); say = l.get("say", l["text"])
    if e == "design": w, sr = model("VoiceDesign").generate_voice_design(text=say, language="English", instruct=D["design"] + " " + l.get("instr", ""))
    else: w, sr = model("CustomVoice").generate_custom_voice(text=say, language="English", speaker=e.capitalize(), instruct=D.get("base", "") + " " + l.get("instr", ""))
    x = np.asarray(w[0], dtype="float32"); x, _ = librosa.effects.trim(x, top_db=42); y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    ws = [w_ for g in asr.transcribe(y, language="en", word_timestamps=True)[0] for w_ in (g.words or [])]; r_ = difflib.SequenceMatcher(None, norm(l["text"]), norm(" ".join(w_.word for w_ in ws))).ratio()
    os.makedirs(f"{OUT}/{e}", exist_ok=True); p = f"{OUT}/{e}/{l['id']}_{k}"; sf.write(p + ".wav", x, sr); f0 = librosa.yin(y, fmin=70, fmax=350, sr=16000)
    json.dump({"match": r_, "dur": len(x) / sr, "pitch_sd": float(np.std(12 * np.log2(f0 / np.median(f0)))), "f0": float(np.median(f0)), "words": [[w_.word.strip(), round(w_.start, 3), round(w_.end, 3)] for w_ in ws]}, open(p + ".json", "w"))
    print(e, l["id"], k, "match %.2f dur %.2f in %.0fs f0 %.0f" % (r_, len(x) / sr, time.time() - t0, np.median(f0)), flush=True)
