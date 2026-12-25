"""hear_words.py DIR 'clip@a-b,clip@a-b' : word times (original seconds) of short stretches of own clips"""
import sys, os, subprocess, soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8')
for q in sys.argv[2].split(','):
    n, r = q.split('@'); a, b = map(float, r.split('-')); f = [x for x in os.listdir(sys.argv[1]) if x.startswith(n) and int(x[:-4].rsplit('_', 1)[1]) <= a]; f = max(f, key=lambda x: int(x[:-4].rsplit('_', 1)[1])); s = int(f[:-4].rsplit('_', 1)[1])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a - s), '-t', str(b - a), '-i', sys.argv[1] + '/' + f, '-ac', '1', '-ar', '16000', 'w.wav'], check=True); x, _ = sf.read('w.wav', dtype='float32')
    print('##', q, ' '.join(f'{w.word.strip()}[{w.start + a:.2f}-{w.end + a:.2f}]' for g in m.transcribe(x, word_timestamps=True)[0] for w in g.words), flush=True)
