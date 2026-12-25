"""What is said in the job's own CC BY clips, with the time in the original video (public log: game dialogue of public videos only)."""
import sys, glob, os, re, subprocess
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8')
for f in sorted(glob.glob(sys.argv[1] + '/*.mp4')):
    b = os.path.basename(f)[:-4]; t0 = int(re.search(r'_(\d+)$', b)[1]); print('#####', b, flush=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', '16000', '/tmp/a.wav'])
    for s in m.transcribe('/tmp/a.wav', vad_filter=True, word_timestamps=True, condition_on_previous_text=False)[0]: a, z = s.words[0].start + t0, s.words[-1].end + t0; print(f'{int(a // 60)}:{a % 60:04.1f}-{int(z // 60)}:{z % 60:04.1f} {s.text.strip()}', flush=True)
