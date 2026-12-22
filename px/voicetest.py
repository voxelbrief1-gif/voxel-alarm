# Chatterbox voice test: same line in several voices, UTMOS naturalness score each. Writes mp3s to OUT.
import os, sys, time, glob, subprocess, warnings; warnings.filterwarnings('ignore')
import torch, torchaudio
from huggingface_hub import snapshot_download
OUT = sys.argv[1]; REFS = sys.argv[2]
LINE = os.environ['LINE']
from chatterbox.tts_turbo import ChatterboxTurboTTS
from chatterbox.tts import ChatterboxTTS


def load(kind):
    cls, repo = (ChatterboxTurboTTS, 'ResembleAI/chatterbox-turbo') if kind == 'turbo' else (ChatterboxTTS, 'ResembleAI/chatterbox')
    d = snapshot_download(repo, token=False)   # public model, anonymous download
    return cls.from_local(d, device='cpu')


jobs = [('A_voxelbrief_host_turbo', 'turbo', f'{REFS}/voxelbrief_host_ref.wav')]
for r in sorted(glob.glob(f'{REFS}/ref_am_*.wav')):
    jobs.append(('turbo_' + os.path.basename(r)[4:-4], 'turbo', r))
jobs.append(('chatterbox_default_expressive', 'orig', None))
mos = torch.hub.load('tarepan/SpeechMOS:v1.2.0', 'utmos22_strong', trust_repo=True)
models, res = {}, []
for name, kind, ref in jobs:
    if kind not in models:
        models[kind] = load(kind)
    m = models[kind]; t0 = time.time(); torch.manual_seed(1234)
    if kind == 'turbo':
        w = m.generate(LINE, audio_prompt_path=ref, norm_loudness=False, temperature=0.8)
    else:
        clean = LINE.replace('[chuckle] ', '').replace('[laugh] ', '').replace('[sigh] ', '')
        w = m.generate(clean, exaggeration=0.7, cfg_weight=0.35, temperature=0.8)
    wav = f'{OUT}/{name}.wav'; torchaudio.save(wav, w.cpu(), m.sr)
    w16 = torchaudio.functional.resample(w.cpu(), m.sr, 16000)
    score = float(mos(w16, 16000).item())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af', 'loudnorm=I=-16', '-b:a', '128k', f'{OUT}/{name}.mp3'], check=True)
    os.remove(wav)
    res.append((score, name))
    print(f'VOICE {name}: MOS {score:.2f} | {w.shape[-1]/m.sr:.1f}s audio in {time.time()-t0:.0f}s', flush=True)
for s, n in sorted(res, reverse=True):
    print(f'RANK {s:.2f} {n}')
