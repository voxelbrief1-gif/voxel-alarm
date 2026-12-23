# Chatterbox (MIT) on CPU from one reference: hook + sad + 7-sentence story with an emotion map. usage: cb_cpu.py <ref.wav> <name> <outdir> [turbo]
import sys, os, time, torch, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lines import HOOK, SAD, STORY
from huggingface_hub import snapshot_download
REF, NAME, OUT = sys.argv[1], sys.argv[2], sys.argv[3]; TURBO = len(sys.argv) > 4; os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count())
if TURBO:
    from chatterbox.tts_turbo import ChatterboxTurboTTS as M; m = M.from_local(snapshot_download("ResembleAI/chatterbox-turbo", token=False), device="cpu")
else:
    from chatterbox.tts import ChatterboxTTS as M; m = M.from_local(snapshot_download("ResembleAI/chatterbox", token=False), device="cpu")
def say(text, ex, cfg, seed=11):
    torch.manual_seed(seed)
    if TURBO: return m.generate(text, audio_prompt_path=REF, norm_loudness=False, temperature=0.8).squeeze().numpy()
    return m.generate(text, audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg, temperature=0.8).squeeze().numpy()
t0 = time.time()
sf.write(f"{OUT}/{NAME}_HOOK.wav", say(("[gasp] " if TURBO else "") + HOOK, 0.8, 0.3), m.sr)
sf.write(f"{OUT}/{NAME}_SAD.wav", say(SAD.replace("gone.", "gone. [sigh]") if TURBO else SAD, 0.45, 0.5), m.sr)
parts = []
for t, ex, cfg in STORY:
    a = say(t, ex, cfg); parts += [a, np.zeros(int(m.sr * 0.18), dtype=a.dtype)]
sf.write(f"{OUT}/{NAME}_STORY.wav", np.concatenate(parts), m.sr)
print("CB", NAME, "done in %.0fs" % (time.time() - t0), flush=True)
