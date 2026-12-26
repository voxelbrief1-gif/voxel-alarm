"""Whole-script reads with Qwen3-TTS (Apache-2.0 weights): preset speakers with an acting note, or a voice designed from words (no real person's recording).
python qwen_reads.py job.json out <shard>   job: {"text":..,"reads":[{"id":..,"kind":"design|custom|clone","speaker":..,"instruct":..,"n":3,"lines":false}]}"""
import sys, json, os, time, torch, soundfile as sf, numpy as np, re
J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); R = J["reads"][int(sys.argv[3])]; torch.set_num_threads(os.cpu_count())
from qwen_tts import Qwen3TTSModel
name = {"design": "VoiceDesign", "custom": "CustomVoice", "clone": "Base"}[R["kind"]]
m = Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{name}", device_map="cpu", dtype=torch.float32)
from faster_whisper import WhisperModel
W = WhisperModel("small.en", device="cpu", compute_type="int8"); norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("ps5", "p s 5").replace("five", "5")).split()
import difflib, librosa, subprocess
print('models ready', flush=True)
items = [("full", R.get("text") or J["text"], R["instruct"])] if not R.get("lines") else [(l["id"], l["text"], R["instruct"] + " " + l.get("feel", "")) for l in J["lines"] if not R.get("only") or l["id"] in R["only"]]
for k in range(R.get("n", 3)):
    for iid, text, ins in items:
        torch.manual_seed(1000 * int(sys.argv[3]) + k + R.get("seed", 0)); t = time.time(); kw = dict(temperature=R.get("temp", .9), top_p=R.get("top_p", 1.0), max_new_tokens=700)
        if R["kind"] == "design": w, sr = m.generate_voice_design(text=text, language="English", instruct=ins, **kw)
        elif R["kind"] == "custom": w, sr = m.generate_custom_voice(text=text, language="English", speaker=R["speaker"], instruct=ins, **kw)
        else: w, sr = m.generate_voice_clone(text=text, language="English", ref_audio=R["ref"], ref_text=R["ref_text"], **kw)
        x = np.asarray(w[0], "f4"); p = f"{out}/{R['id']}__{iid}_{k + R.get('k0', 0)}"; sf.write(p + ".wav", x, sr)
        ws = [[a.word.strip(), a.start, a.end] for s in W.transcribe(librosa.resample(x, orig_sr=sr, target_sr=16000), word_timestamps=True, language="en")[0] for a in s.words]; mt = difflib.SequenceMatcher(None, norm(text), norm(" ".join(a[0] for a in ws))).ratio()
        json.dump({"id": R["id"], "item": iid, "match": mt, "dur": len(x) / sr, "words": ws}, open(p + ".json", "w")); print(R["id"], iid, k, "%.1fs audio" % (len(x) / sr), "match %.2f" % mt, "%.0fs" % (time.time() - t), flush=True); subprocess.run(["rclone", "copy", out, "gdsafe:PX_build/" + os.environ["JOB"] + "/reads", "-q"])
