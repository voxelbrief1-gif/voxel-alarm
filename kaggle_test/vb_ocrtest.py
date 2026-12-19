# VoxelBrief OCR speed test (Dec 19 2026): the clip check's slow part is reading text on every second of every clip.
# Measures RapidOCR on CPU vs on the GPU (torch engine), on 300 frames of a public Steam trailer + a copy with a
# burned-in text strip, and checks both find the same text seconds. Output: /kaggle/working/ocr_results.json + summary.txt
import os, sys, time, json, subprocess, shutil, glob, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
W = '/kaggle/working' if os.path.exists('/kaggle/working') else os.path.abspath('ocr_out'); TMP = os.path.join(W, 'tmp'); os.makedirs(TMP, exist_ok=True)
FF = shutil.which('ffmpeg') or 'ffmpeg'; R = {'times': {}, 'errors': []}


def sh(cmd, timeout=1800):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=timeout)
    if r.returncode: raise RuntimeError((r.stdout + r.stderr)[-1500:])
    return r.stdout


def timed(name, fn):
    t = time.time()
    try:
        v = fn(); R['times'][name] = round(time.time() - t, 1); print(name, R['times'][name], 's', flush=True); return v
    except Exception as e:
        R['errors'].append('%s: %s' % (name, str(e)[:400])); print('FAILED', name, e, flush=True); return None


def get_clip():
    rq = urllib.request.Request('https://store.steampowered.com/api/appdetails?appids=1623730&cc=us&l=en', headers={'User-Agent': 'Mozilla/5.0'})
    d = json.load(urllib.request.urlopen(rq, timeout=30))['1623730']['data']
    for mv in d.get('movies') or []:
        for u in (mv.get('hls_h264'), (mv.get('mp4') or {}).get('max')):
            if not u: continue
            try:
                sh([FF, '-y', '-v', 'error', '-ss', '3', '-i', u, '-t', '150', '-map', '0:v:0', '-c', 'copy', TMP + '/clip.mp4'], 600); return True
            except Exception:
                pass
    raise RuntimeError('no trailer')


timed('download clip', get_clip)
timed('make text copy', lambda: sh([FF, '-y', '-v', 'error', '-i', TMP + '/clip.mp4', '-vf',
      "drawbox=x=0:y=0:w=iw:h=ih*0.09:color=white@0.95:t=fill:enable='between(t,30,90)',"
      "drawtext=text='PRE-ORDER NOW  ENDING 3  JASON':fontcolor=black:fontsize=h*0.05:x=w*0.05:y=h*0.02:enable='between(t,30,90)'",
      '-c:v', 'libx264', '-preset', 'ultrafast', TMP + '/clip_txt.mp4']))
src = TMP + '/clip_txt.mp4' if os.path.exists(TMP + '/clip_txt.mp4') else TMP + '/clip.mp4'
timed('extract 150 frames x2 (1 per s, 720p)', lambda: [sh([FF, '-v', 'error', '-i', f, '-vf', 'fps=1,scale=-2:720', TMP + '/%s_%%04d.jpg' % k])
                                                          for k, f in (('a', TMP + '/clip.mp4'), ('b', src))])
frames = sorted(glob.glob(TMP + '/a_*.jpg')) + sorted(glob.glob(TMP + '/b_*.jpg'))
R['frames'] = len(frames)
timed('install rapidocr', lambda: sh([sys.executable, '-m', 'pip', '-q', 'install', 'rapidocr', 'onnxruntime']))


def make(kind):
    from rapidocr import RapidOCR
    if kind == 'gpu':
        from rapidocr import EngineType
        return RapidOCR(params={'Det.engine_type': EngineType.TORCH, 'Cls.engine_type': EngineType.TORCH, 'Rec.engine_type': EngineType.TORCH,
                                'EngineConfig.torch.use_cuda': True})
    return RapidOCR()


def has_text(o, fp):
    r = o(fp); t = getattr(r, 'txts', None) or (); s = getattr(r, 'scores', None) or ()
    return any(len(x) >= 4 and y >= 0.85 for x, y in zip(t, s))


def run(kind, workers):
    if kind == 'gpu':
        o = make('gpu'); has_text(o, frames[0]); t = time.time(); res = [has_text(o, f) for f in frames]
    else:
        import threading
        loc = threading.local()
        def one(f):
            if not hasattr(loc, 'o'): loc.o = make('cpu')
            return has_text(loc.o, f)
        t = time.time()
        with ThreadPoolExecutor(workers) as ex: res = list(ex.map(one, frames))
    return {'s': round(time.time() - t, 1), 'per_frame_s': round((time.time() - t) / len(frames), 3), 'text_frames': int(sum(res)),
            'text_in_b_30_90': int(sum(res[len(frames) // 2 + 30: len(frames) // 2 + 90])), 'text_in_a': int(sum(res[:len(frames) // 2]))}


R['cpu_4threads'] = timed('OCR CPU 4 threads', lambda: run('cpu', 4))
R['gpu_torch'] = timed('OCR GPU (torch)', lambda: run('gpu', 1))
json.dump(R, open(W + '/ocr_results.json', 'w'), indent=1)
lines = ['VB OCR TEST', 'frames %s' % R.get('frames'), 'CPU: %s' % json.dumps(R.get('cpu_4threads')), 'GPU: %s' % json.dumps(R.get('gpu_torch')),
         'times: %s' % json.dumps(R['times']), 'errors: %s' % (R['errors'] or 'none')]
open(W + '/summary.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
shutil.rmtree(TMP, ignore_errors=True)
