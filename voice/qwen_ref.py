"""Reads a script line by line with one of our own made-up voices (Qwen3-TTS Base, Apache-2.0). Lines are shared out between the shards.
python qwen_ref.py job.json out <shard>   job: {"n":shards,"dest":"reads_full","sets":[{"id","ref","ref_text","takes":3,"parts":[[id,text],..]}]}"""
import sys, json, os, time, re, subprocess, difflib, torch, numpy as np, soundfile as sf, librosa
J = json.load(open(sys.argv[1])); out = sys.argv[2]; sh = int(sys.argv[3]); os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
W = WhisperModel("small.en", device="cpu", compute_type="int8"); m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32); norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower()).split()
push = lambda: subprocess.run(["rclone", "copy", out, os.environ.get("OUTROOT", "vbpool:BUILDS/VB_build/") + os.environ["JOB"] + "/" + J["dest"], "-q"])
A = [(S, i, t) for S in J["sets"] for i, t in S["parts"]]; A = sorted(A, key=lambda a: -len(a[2]))[sh::J["n"]]; P = {}
for k in range(max(S["takes"] for S in J["sets"])):
    for S, i, text in A:
        if k >= S["takes"]: continue
        if S["id"] not in P: P[S["id"]] = m.create_voice_clone_prompt(ref_audio=S["ref"], ref_text=S["ref_text"])
        torch.manual_seed(J.get("seed", 500) + 37 * k + sum(map(ord, i))); t = time.time(); w, sr = m.generate_voice_clone(text=text, language="English", voice_clone_prompt=P[S["id"]], temperature=S.get("temp", .92), max_new_tokens=min(700, 60 + 9 * len(text.split()))); x = np.asarray(w[0], "f4"); b = f"{out}/{i}_{k}"
        ws = [[a.word.strip(), round(a.start, 3), round(a.end, 3)] for s in W.transcribe(librosa.resample(x, orig_sr=sr, target_sr=16000), word_timestamps=True, language="en")[0] for a in s.words]; mt = difflib.SequenceMatcher(None, norm(text), norm(" ".join(a[0] for a in ws))).ratio()
        sf.write(b + ".flac", x, sr, subtype="PCM_16"); json.dump({"id": S["id"], "item": i, "match": mt, "dur": len(x) / sr, "words": ws}, open(b + ".json", "w")); print("READ", S["id"], i, k, "len %.1f match %.2f %.0fs" % (len(x) / sr, mt, time.time() - t), flush=True)
    push()
