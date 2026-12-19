# VoxelBrief clip-check gate test (Dec 19 2026): old vb_frames.bad_text (tesseract on every frame) vs fast one
# (GPU text detector first, tesseract only where text is seen). Same frames, results must match, time compared.
import os, sys, time, json, subprocess, shutil, glob, urllib.request, importlib.util
W = '/kaggle/working'; TMP = W + '/tmp'; os.makedirs(TMP, exist_ok=True); FF = shutil.which('ffmpeg') or 'ffmpeg'; R = {}
def sh(c, t=1800):
    r = subprocess.run(c, shell=isinstance(c, str), capture_output=True, text=True, timeout=t)
    if r.returncode: raise RuntimeError((r.stdout + r.stderr)[-1200:])
    return r.stdout
RAW = 'https://raw.githubusercontent.com/voxelbrief1-gif/voxel-alarm/main/kaggle_test/'
for d in ('frames_old', 'frames_fast'):
    os.makedirs(TMP + '/' + d, exist_ok=True); urllib.request.urlretrieve(RAW + d + '/vb_frames.py', TMP + '/' + d + '/vb_frames.py')
if not shutil.which('tesseract'): sh('apt-get -qq update && apt-get -qq install -y tesseract-ocr', 900)
sh([sys.executable, '-m', 'pip', '-q', 'install', 'rapidocr', 'onnxruntime', 'opencv-python-headless'])
rq = urllib.request.Request('https://store.steampowered.com/api/appdetails?appids=1623730&cc=us&l=en', headers={'User-Agent': 'Mozilla/5.0'})
mv = json.load(urllib.request.urlopen(rq, timeout=30))['1623730']['data']['movies']
u = next(x.get('hls_h264') or (x.get('mp4') or {}).get('max') for x in mv)
sh([FF, '-y', '-v', 'error', '-ss', '3', '-i', u, '-t', '150', '-map', '0:v:0', '-c', 'copy', TMP + '/clip.mp4'], 600)
sh([FF, '-y', '-v', 'error', '-i', TMP + '/clip.mp4', '-vf', "drawbox=x=0:y=0:w=iw:h=ih*0.09:color=white@0.95:t=fill:enable='between(t,30,90)',"
    "drawtext=text='PRE-ORDER NOW  ENDING 3  JASON':fontcolor=black:fontsize=h*0.05:x=w*0.05:y=h*0.02:enable='between(t,30,90)'",
    '-c:v', 'libx264', '-preset', 'ultrafast', TMP + '/clip_txt.mp4'])
t = time.time(); sh([FF, '-v', 'error', '-hwaccel', 'auto', '-i', TMP + '/clip_txt.mp4', '-vf', 'fps=1,scale=-2:720', TMP + '/f%04d.png']); R['extract_gpu_s'] = round(time.time() - t, 1)
fr = sorted(glob.glob(TMP + '/f*.png')); R['frames'] = len(fr)
from concurrent.futures import ThreadPoolExecutor
def load(d):
    s = importlib.util.spec_from_file_location('vf_' + d, TMP + '/' + d + '/vb_frames.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
res = {}
for d in ('frames_old', 'frames_fast'):
    m = load(d); t = time.time()
    with ThreadPoolExecutor(os.cpu_count() or 2) as ex: res[d] = list(ex.map(m.bad_text, fr))
    R[d] = {'s': round(time.time() - t, 1), 'per_frame_s': round((time.time() - t) / len(fr), 3), 'bad': sum(1 for x in res[d] if x),
            'bad_30_90': sum(1 for x in res[d][30:90] if x)}
diff = [i for i, (a, b) in enumerate(zip(res['frames_old'], res['frames_fast'])) if bool(a) != bool(b)]
R['diff_seconds'] = diff
lines = ['VB GATE TEST', json.dumps(R)]
open(W + '/summary.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines)); shutil.rmtree(TMP, ignore_errors=True)
