"""Listens to every spoken line in the FINISHED mix, one by one. usage: qc_speech.py WORK video.mp4
Prints line number + match + speech/bed level only (public log). Words go to out/qc_transcript.txt (Drive)."""
import difflib, json, os, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
W, V = sys.argv[1], sys.argv[2]; S = json.load(open(f'{W}/spec.json')); T = json.load(open(f'{W}/out/timing.json'))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
NUM = {'2018': 'twenty eighteen', '2014': 'twenty fourteen', '2017': 'twenty seventeen', '2019': 'twenty nineteen', '2025': 'twenty twenty five', '2026': 'twenty twenty six', '2027': 'twenty twenty seven', '35,000': 'thirty five thousand'}
def norm(s):
    s = re.sub(r'<[a-z]+>', ' ', s)
    for a, b in NUM.items(): s = s.replace(a, b)
    return re.sub(r'[^a-z0-9 ]', '', s.lower().replace('-', ' ')).split()
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=os.cpu_count()); out = []; low = []
for i, ln in enumerate(S['lines']):
    if ln.get('silent'): continue
    q = [s for s in T['shots'] if s[2] == i]; a, b = q[0][0], q[-1][1]; y = x[int(max(0, a - .1) * 16000):int((b + .15) * 16000)]
    y = np.concatenate([np.zeros(6400, np.float32), y, np.zeros(6400, np.float32)])
    got = ' '.join(s.text.strip() for s in m.transcribe(y, vad_filter=False, condition_on_previous_text=False)[0])
    r = difflib.SequenceMatcher(None, norm(ln.get('say', ln['text'])), norm(got)).ratio(); out.append(f'{a:.1f}-{b:.1f} [{r:.2f}] {got}')
    if r < .85: low.append((i, round(a, 1), round(r, 2)))
open(f'{W}/out/qc_transcript.txt', 'w').write('\n'.join(out)); print('SPEECH lines', len(out), 'low', low or 'none')
