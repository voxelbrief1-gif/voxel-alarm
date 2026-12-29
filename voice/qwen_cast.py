"""A cast reads a play, Qwen3-TTS (Apache-2.0). Made-up voices only (each reference was designed from words, no real person).
python qwen_cast.py job.json out <shard>
job: {"dest","fetch":[[drive path, file]],"cast":{who:{"ref","ref_text","desc"}},"moods":{who:{mood:{"feel","text"}}},"items":[{"id","who","mood","text"}],"shards":[{"who","mood"}|{"items":[ids]}],"takes":3,"base_takes":2,"seeds":6}
A mood = the same designed man in another temper: several designs, the one nearest to his own voice print is used as style, his voice print stays."""
import sys, json, os, time, re, subprocess, difflib, gc, torch, numpy as np, soundfile as sf, librosa
J = json.load(open(sys.argv[1])); out = sys.argv[2]; SH = J["shards"][int(sys.argv[3])]; os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); from qwen_tts import Qwen3TTSModel
def push(): subprocess.run(["rclone", "copy", out, "gd:PX_build/" + os.environ["JOB"] + "/" + J["dest"], "-q"])
for a, b in J.get("fetch", []): subprocess.run(["rclone", "copyto", "gd:" + a, b, "-q"], check=True)
def pitch(x, sr):
    y = librosa.resample(x, orig_sr=sr, target_sr=16000); f, _, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000, frame_length=1024); f = f[~np.isnan(f)]
    return (float(np.median(f)), float((12 * np.log2(f / np.median(f))).std())) if len(f) > 5 else (0., 0.)
load = lambda n: Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-" + n, device_map="cpu", dtype=torch.float32)
who, mood = SH["who"], SH.get("mood"); C = J["cast"][who]; ID = os.environ.get("SHARD", sys.argv[3]); S = int(sys.argv[3]); des = []
if mood:
    M = J["moods"][who][mood]; m = load("VoiceDesign")
    for s in range(J.get("seeds", 6)):
        torch.manual_seed(7000 + 100 * S + s); t = time.time(); w, sr = m.generate_voice_design(text=M["text"], language="English", instruct=C["desc"] + " " + M["feel"], temperature=.9, max_new_tokens=200); x = np.asarray(w[0], "f4"); f = f"{out}/mood_{who}_{mood}_{s}.wav"; sf.write(f, x, sr); des.append(f); print("MOOD", who, mood, s, "len %.1f  %.0fs" % (len(x) / sr, time.time() - t), flush=True)
    del m; gc.collect()
from faster_whisper import WhisperModel
W = WhisperModel("small.en", device="cpu", compute_type="int8"); m = load("Base"); norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("ps5", "p s 5").replace("-", " ")).split()
emb = lambda f: m.create_voice_clone_prompt(ref_audio=f, x_vector_only_mode=True)[0].ref_spk_embedding; cos = lambda a, b: float(torch.nn.functional.cosine_similarity(a.flatten().float(), b.flatten().float(), 0))
E0 = emb(C["ref"]); base = m.create_voice_clone_prompt(ref_audio=C["ref"], ref_text=C["ref_text"]); P = [("base", base, J.get("base_takes", 2) if mood else J.get("takes", 3))]
if des:
    r = sorted(((cos(E0, emb(f)), f) for f in des), reverse=True); print("NEAR", ["%.3f %s" % (a, f[-5]) for a, f in r], flush=True)
    q = m.create_voice_clone_prompt(ref_audio=r[0][1], ref_text=M["text"]); q[0].ref_spk_embedding = E0; P.insert(0, (mood, q, J.get("takes", 3)))
push()
for it in J["items"]:
    if it["who"] != who or it.get("mood") != mood or (SH.get("items") and it["id"] not in SH["items"]): continue
    for nm, pr, n in P:
        for k in range(n):
            torch.manual_seed(1000 + 10 * S + k + J.get("seed", 0)); t = time.time(); w, sr = m.generate_voice_clone(text=it["text"], language="English", voice_clone_prompt=pr, temperature=J.get("temp", .95), max_new_tokens=500); x = np.asarray(w[0], "f4"); b = f"{out}/{it['id']}__{nm}_{k + J.get('k0', 0)}"; sf.write(b + ".wav", x, sr); q, z = pitch(x, sr)
            ws = [[a.word.strip(), a.start, a.end] for s in W.transcribe(librosa.resample(x, orig_sr=sr, target_sr=16000), word_timestamps=True, language="en")[0] for a in s.words]; mt = difflib.SequenceMatcher(None, norm(it["text"]), norm(" ".join(a[0] for a in ws))).ratio(); near = cos(E0, emb(b + ".wav"))
            json.dump({"id": it["id"], "ref": nm, "k": k, "match": mt, "near": near, "dur": len(x) / sr, "pitch": q, "melody": z, "words": ws}, open(b + ".json", "w")); print("READ", it["id"], nm, k, "len %.1f match %.2f near %.2f pitch %.0f melody %.1f  %.0fs" % (len(x) / sr, mt, near, q, z, time.time() - t), flush=True)
    push()
