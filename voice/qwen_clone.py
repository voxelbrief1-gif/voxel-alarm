"""Reads with an existing made-up voice (Qwen3-TTS Base clone of our own sample). python qwen_clone.py job.json out <shard>
job: {"ref":"refs/x.wav","ref_text":..,"parts":[[id,text],..],"reads":3,"temps":[.8,.95],"dest":"reads"}"""
import sys, json, os, re, subprocess, difflib, time, torch, numpy as np, soundfile as sf, librosa
J = json.load(open(sys.argv[1])); out = sys.argv[2]; sh = int(sys.argv[3]); os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count())
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
def push(): subprocess.run(["rclone", "copy", out, "gdsafe:PX_build/" + os.environ["JOB"] + "/" + J.get("dest", "reads"), "-q"])
def pitch(x, sr):
    y = librosa.resample(x, orig_sr=sr, target_sr=16000); f, _, _ = librosa.pyin(y, fmin=60, fmax=350, sr=16000, frame_length=1024); f = f[~np.isnan(f)]; return float(np.median(f)), float((12 * np.log2(f / np.median(f))).std())
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("ps5", "p s 5").replace("five", "5")).split()
W = WhisperModel("small.en", device="cpu", compute_type="int8"); m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32)
pr = m.create_voice_clone_prompt(ref_audio=J["ref"], ref_text=J["ref_text"])
for k in range(J.get("reads", 3)):
    for iid, text in J["parts"]:
        T = J.get("temps", [.95]); torch.manual_seed(7000 + 100 * sh + k); t = time.time(); w, sr = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=pr, temperature=T[(sh + k) % len(T)], max_new_tokens=700); x = np.asarray(w[0], "f4"); b = f"{out}/{iid}_{sh}{k}"; sf.write(b + ".wav", x, sr); q, z = pitch(x, sr)
        ws = [[a.word.strip(), a.start, a.end] for s in W.transcribe(librosa.resample(x, orig_sr=sr, target_sr=16000), word_timestamps=True, language="en")[0] for a in s.words]; mt = difflib.SequenceMatcher(None, norm(text), norm(" ".join(a[0] for a in ws))).ratio()
        json.dump({"item": iid, "match": mt, "dur": len(x) / sr, "pitch": q, "melody": z, "words": ws}, open(b + ".json", "w")); print("READ", iid, sh, k, "len %.1f match %.2f pitch %.0f melody %.1f  %.0fs" % (len(x) / sr, mt, q, z, time.time() - t), flush=True); push()
