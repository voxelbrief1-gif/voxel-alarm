"""final_check.py VIDEO SPEC_WORKDIR OUT_PREFIX COLS_SHOTS WIDTH : 3 frames of every shot of the FINISHED file on sheets (for reading), and the sound of every name word (open phoneme model)"""
import json, os, re, subprocess as sp, sys
import cv2, numpy as np
V, W, O, PC, WD = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
T = json.load(open(W + '/out/timing.json'))['shots']; c = cv2.VideoCapture(V); fps = c.get(5); H = int(WD * c.get(4) / c.get(3)); rows = 9 if c.get(3) > c.get(4) else 3
need = {}
for i, (a, b, l) in enumerate(T):
    for j, t in enumerate((a + .07, (a + b) / 2, b - .10)): need.setdefault(int(t * fps), []).append((i, j))
G = {}; n = 0
while True:
    if not c.grab(): break
    if n in need:
        f = cv2.resize(c.retrieve()[1], (WD, H), interpolation=cv2.INTER_AREA)
        for i, j in need[n]:
            g = f.copy()
            if j == 0: m, s = divmod(T[i][0], 60); cv2.rectangle(g, (0, H - 20), (120, H), (0, 0, 0), -1); cv2.putText(g, f'{i} {int(m)}:{s:04.1f}', (3, H - 5), 0, .5, (0, 255, 255), 1)
            G[i, j] = g
    n += 1
per = PC * rows
for p in range(0, len(T), per):
    S = np.zeros((rows * H, PC * 3 * WD, 3), np.uint8)
    for k in range(p, min(p + per, len(T))):
        r, q = divmod(k - p, PC)
        for j in range(3):
            if (k, j) in G: S[r * H:(r + 1) * H, (q * 3 + j) * WD:(q * 3 + j + 1) * WD] = G[k, j]
    cv2.imwrite(f'{O}_{p // per:02d}.jpg', S, [1, 86])
print('SHEETS', O, len(T), 'shots', n, 'frames')
# names by sound
import torch, soundfile as sf
from huggingface_hub import hf_hub_download
from transformers import Wav2Vec2ForCTC
from faster_whisper import WhisperModel
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/out/vo.wav', '-ac', '1', '-ar', '16000', 'v16.wav'], check=True); y, _ = sf.read('v16.wav', dtype='float32')
P = "facebook/wav2vec2-lv-60-espeak-cv-ft"; IV = {i: k for k, i in json.load(open(hf_hub_download(P, 'vocab.json'))).items()}; pm = Wav2Vec2ForCTC.from_pretrained(P).eval(); wm = WhisperModel('small.en', device='cpu', compute_type='int8')
N = r'claude|tommy|cj|c\.?j|michael|franklin|trevor|niko|bellic|maria|vercetti|rosenberg|turtle|malibu|carl|pack|jason|luc|leonida|santos|amanda|clinton|tanisha|ron|vinewood|wade|hangar|cocaine|guru|hobo|fit'
for s in wm.transcribe(y, word_timestamps=True, language='en', initial_prompt='GTA 6. Claude, Tommy Vercetti, Ken Rosenberg, CJ, Niko Bellic, Packie, Lucia, Leonida, Tanisha.')[0]:
    for w in s.words:
        k = re.sub(r"[^a-z']", '', w.word.lower())
        if not re.match(N, k): continue
        a = max(0, int((w.start - .08) * 16000)); x = y[a:int((w.end + .08) * 16000)]
        if len(x) < 3000: continue
        x = (x - x.mean()) / (x.std() + 1e-6)
        with torch.no_grad(): ids = pm(torch.tensor(x)[None]).logits[0].argmax(-1).tolist()
        o = [IV[q] for z, q in enumerate(ids) if (z == 0 or q != ids[z - 1]) and not IV[q].startswith('<')]
        print(f'NAME {w.start:6.1f} {k:10s} {" ".join(o)}')
