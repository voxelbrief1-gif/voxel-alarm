"""name_takes.py job.json out SHARD : re-says a few lines in the same cloned voice with the name spelled in several ways; shard = part + parts*way-half. Names are checked later by name_check.py. Nothing of the script is printed."""
import sys, json, os, time, subprocess, torch, numpy as np, soundfile as sf
J = json.load(open(sys.argv[1])); out = sys.argv[2]; sh = int(sys.argv[3]); os.makedirs(out, exist_ok=True); torch.set_num_threads(os.cpu_count()); np_ = len(J['parts']); pid, text = J['parts'][sh % np_]; ways = J['ways'][(sh // np_)::2]
from qwen_tts import Qwen3TTSModel
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.float32); pr = m.create_voice_clone_prompt(ref_audio=J["ref"], ref_text=J["ref_text"])
for k in range(J['n']):
    for w in ways:
        wi = J['ways'].index(w); torch.manual_seed(700 + 10 * k + wi); t = time.time(); x, sr = m.generate_voice_clone(text=text.replace('Lucia', w), language="English", voice_clone_prompt=pr, temperature=J['temp'], max_new_tokens=500); x = np.asarray(x[0], 'f4'); sf.write(f'{out}/{pid}_w{wi}_{k}.wav', x, sr); print(pid, wi, k, '%.1fs' % (len(x) / sr), '%.0fs' % (time.time() - t), flush=True)
        subprocess.run(['rclone', 'copy', out, f"vb2drive:BUILDS/PX_{os.environ['JOB']}/reads_lu", '-q'])
