bash px/vput.sh up7.txt
cd ../s; python3 - <<'P'
from faster_whisper import WhisperModel
import subprocess as sp
m = WhisperModel('small.en', device='cpu', compute_type='int8')
for a, b in ((40.5, 46), (200.5, 206), (12, 16.5), (188, 197), (364, 372)):
    sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(a), '-t', str(b - a), '-i', 'w_long_v7/out/mix.wav', '-ar', '16000', '-ac', '1', 'seg.wav'], check=True)
    print(a, b, ' '.join(s.text for s in m.transcribe('seg.wav', beam_size=5)[0]))
P
