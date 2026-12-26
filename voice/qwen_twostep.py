"""Own narrator in two steps, Qwen3-TTS (Apache-2.0): 1) design short voices from words, keep the ones with a grown man's pitch, 2) that made-up voice reads the script.
python qwen_twostep.py job.json out <shard>   job: {"text","ref_text","designs":[..],"lo":95,"hi":150,"seeds":4,"keep":2,"reads":3,"parts":[["a","text"],..] optional}"""
import sys, json, os, time, re, subprocess, difflib, torch, numpy as np, soundfile as sf, librosa
J = json.load(open(sys.argv[1])); out = sys.argv[2]; sh = int(sys.argv[3]); os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); from qwen_tts import Qwen3TTSModel
def push(): subprocess.run(["rclone", "copy", out, os.environ.get("OUTROOT", "gdsafe:PX_build/") + os.environ["JOB"] + "/" + J.get("dest", "reads2") + "_%d" % sh, "-q"])
def pitch(x, sr):
    y = librosa.resample(x, orig_sr=sr, target_sr=16000); f, _, _ = librosa.pyin(y, fmin=60, fmax=350, sr=16000, frame_length=1024); f = f[~np.isnan(f)]; return float(np.median(f)), float((12 * np.log2(f / np.median(f))).std())
load = lambda n: Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-" + n, device_map="cpu", dtype=torch.float32)
m = load("VoiceDesign"); D = J["designs"][sh % len(J["designs"])]; C = []
for s in range(J.get("seeds", 4)):
    torch.manual_seed(100 * sh + s); t = time.time(); w, sr = m.generate_voice_design(text=J["ref_text"], language="English", instruct=D["instruct"], temperature=.9, max_new_tokens=260); x = np.asarray(w[0], "f4"); p, v = pitch(x, sr); f = f"{out}/ref_{D['id']}{sh}{s}.wav"; sf.write(f, x, sr); C.append((p, v, f, len(x) / sr)); print("REF", D["id"], sh, s, "pitch %.0f Hz melody %.1f len %.1f  %.0fs" % (p, v, len(x) / sr, time.time() - t), flush=True)
push(); ok = [c for c in C if J["lo"] <= c[0] <= J["hi"]] or [min(C, key=lambda c: abs(c[0] - 120))]; ok = sorted(ok, key=lambda c: -c[1])[:J.get("keep", 2)]; del m
from faster_whisper import WhisperModel
W = WhisperModel("small.en", device="cpu", compute_type="int8"); m = load("Base"); norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("ps5", "p s 5").replace("five", "5")).split()
for p, v, f, _ in ok:
    pr = m.create_voice_clone_prompt(ref_audio=f, ref_text=J["ref_text"]); rid = os.path.basename(f)[4:-4]
    for k in range(J.get("reads", 3)):
        for iid, text in J.get("parts") or [["full", J["text"]]]:
            torch.manual_seed(1000 + 10 * sh + k); t = time.time(); w, sr = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=pr, temperature=J.get("temp", .95), max_new_tokens=700); x = np.asarray(w[0], "f4"); b = f"{out}/{rid}__{iid}_{k}"; sf.write(b + ".wav", x, sr); q, z = pitch(x, sr)
            ws = [[a.word.strip(), a.start, a.end] for s in W.transcribe(librosa.resample(x, orig_sr=sr, target_sr=16000), word_timestamps=True, language="en")[0] for a in s.words]; mt = difflib.SequenceMatcher(None, norm(text), norm(" ".join(a[0] for a in ws))).ratio()
            json.dump({"id": rid, "item": iid, "match": mt, "dur": len(x) / sr, "pitch": q, "melody": z, "words": ws}, open(b + ".json", "w")); print("READ", rid, iid, k, "len %.1f match %.2f pitch %.0f melody %.1f  %.0fs" % (len(x) / sr, mt, q, z, time.time() - t), flush=True); push()
