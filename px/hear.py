"""What is said in the job's own CC BY clips, with the time in the original video (public log: game dialogue of public videos only)."""
import sys, glob, os, re, subprocess, soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8')
def hear(p, **k):
    try: return [list(m.transcribe(p, **k)[0])]
    except Exception as e: print('no speech', type(e).__name__); return [[]]
for f in sorted(glob.glob(sys.argv[1] + '/*.mp4')):
    b = os.path.basename(f)[:-4]; t0 = int(re.search(r'_(\d+)$', b)[1]); print('#####', b, flush=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '16000', '/tmp/a.wav'])
    for s in hear(sf.read('/tmp/a.wav', dtype='float32')[0], vad_filter=True, condition_on_previous_text=False)[0]: a, z = s.start + t0, s.end + t0; print(f'{int(a // 60)}:{a % 60:04.1f}-{int(z // 60)}:{z % 60:04.1f} {s.text.strip()}', flush=True)
