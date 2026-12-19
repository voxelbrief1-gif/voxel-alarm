# VoxelBrief speed test (Dec 19 2026): measures, on a Kaggle GPU machine, every slow step of the daily build
# the OLD way (Colab oneflow) vs the NEW way, on a public Steam trailer (test video only, nothing from the real build).
#   1 machine: GPUs, CPU cores, RAM
#   2 setup:   voice model install (Chatterbox, same pins as the Colab notebook) + OCR install, and how fast a packed env restores
#   3 voice:   3 lines
#   4 clips:   OLD = every second of the whole clip OCR'd;  NEW = only the seconds a cut can use, + static-banner check
#   5 render:  a 35 s Short + 60 s long slice: libx264 one by one (old) vs NVENC in parallel on all GPUs (new)
#   6 fix:     change one shot -> only that shot renders again (per-shot cache)
# Output: /kaggle/working/results.json, summary.txt (+ 2 small preview jpgs). No keys, no private files.
import os, sys, time, json, subprocess, shutil, glob, hashlib, re, urllib.request, tarfile, resource, random
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

KAGGLE = os.path.exists('/kaggle/working')
W = '/kaggle/working' if KAGGLE else os.path.abspath(os.environ.get('VB_OUT', 'speedtest_out'))
TMP = '/kaggle/tmp_vb' if KAGGLE else os.path.join(W, 'tmp')
os.makedirs(W, exist_ok=True); os.makedirs(TMP, exist_ok=True)
R = {'times': {}, 'notes': [], 'errors': []}
T00 = time.time()


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def save():
    R['total_min'] = round((time.time() - T00) / 60, 2)
    json.dump(R, open(os.path.join(W, 'results.json'), 'w'), indent=1)


class step:
    def __init__(self, name): self.n = name
    def __enter__(self): self.t = time.time(); log('>>', self.n); return self
    def __exit__(self, et, ev, tb):
        R['times'][self.n] = round(time.time() - self.t, 1)
        if et:
            R['errors'].append('%s: %s' % (self.n, str(ev)[:300])); log('!! FAILED', self.n, ev)
        log('<< %s %.1fs' % (self.n, time.time() - self.t)); save()
        return True   # one failed step never stops the others


def sh(cmd, timeout=3600, **kw):
    r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, timeout=timeout, **kw)
    if r.returncode:
        raise RuntimeError('cmd failed: %s\n%s' % (str(cmd)[:200], (r.stdout + r.stderr)[-1500:]))
    return r.stdout + r.stderr


def peak_ram_gb():
    a = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss + resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return round(a / 1024 / 1024, 2)


# ------------------------------------------------------------------ 1 machine
with step('1 machine'):
    gpus = []
    if shutil.which('nvidia-smi'):
        gpus = [l for l in sh('nvidia-smi -L').splitlines() if l.strip()]
    mem = int(re.search(r'MemTotal:\s+(\d+)', open('/proc/meminfo').read()).group(1)) / 1024 / 1024
    R['machine'] = {'gpus': gpus, 'cpus': os.cpu_count(), 'ram_gb': round(mem, 1),
                    'disk_free_gb': round(shutil.disk_usage(W).free / 1e9, 1)}
    log(R['machine'])
NG = max(1, len(R.get('machine', {}).get('gpus', [])))

# ------------------------------------------------------------------ ffmpeg with NVENC
FF = shutil.which('ffmpeg') or 'ffmpeg'; FFN = None


def nvenc_ok(ff):
    try:
        sh([ff, '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=1280x720:rate=30', '-t', '1', '-c:v', 'h264_nvenc', '-f', 'null', '-'], timeout=60)
        return True
    except Exception:
        return False


with step('1b ffmpeg + nvenc'):
    cands = [FF]
    try:
        sh([sys.executable, '-m', 'pip', '-q', 'install', 'imageio-ffmpeg'])
        import imageio_ffmpeg; cands.append(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception as e:
        R['notes'].append('imageio-ffmpeg: %s' % str(e)[:100])
    if NG and R['machine']['gpus']:
        for c in cands:
            if nvenc_ok(c): FFN = c; break
        if not FFN:   # static GPL build (BtbN, GitHub releases) has NVENC built in
            u = 'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz'
            sh('cd %s && curl -sSL -o ff.tar.xz %s && tar xf ff.tar.xz' % (TMP, u), timeout=600)
            c = glob.glob(TMP + '/ffmpeg-master-*/bin/ffmpeg')
            if c and nvenc_ok(c[0]): FFN = c[0]
    R['ffmpeg'] = {'cpu': FF, 'nvenc': FFN}
    log('NVENC ffmpeg:', FFN)

# ------------------------------------------------------------------ test clip: a public Steam trailer (cut at the source)
CLIP = os.path.join(TMP, 'clip.mp4'); CLIPBAR = os.path.join(TMP, 'clip_bar.mp4'); CLIP_S = 150


def steam_urls(app):
    rq = urllib.request.Request('https://store.steampowered.com/api/appdetails?appids=%d&cc=us&l=en' % app, headers={'User-Agent': 'Mozilla/5.0'})
    d = json.load(urllib.request.urlopen(rq, timeout=30))[str(app)]['data']
    out = []
    for mv in d.get('movies') or []:
        for u in (mv.get('hls_h264'), mv.get('dash_h264'), (mv.get('mp4') or {}).get('max')):
            if u: out.append(u)
    return d.get('name'), out


with step('4a download test trailer (150 s, cut at source)'):
    got = False
    for app in (1623730, 1245620, 2358720, 1086940):   # Palworld, Elden Ring, Black Myth: Wukong, Baldur's Gate 3
        try:
            name, urls = steam_urls(app)
            for u in urls[:3]:
                try:
                    sh([FF, '-y', '-v', 'error', '-ss', '3', '-i', u, '-t', str(CLIP_S), '-map', '0:v:0', '-map', '0:a:0?', '-c', 'copy', CLIP], timeout=600)
                    if os.path.getsize(CLIP) > 2e6: got = True; R['clip'] = {'game': name, 'app': app}; break
                except Exception as e:
                    R['notes'].append('trailer url failed: %s' % str(e)[:120])
            if got: break
        except Exception as e:
            R['notes'].append('steam app %d: %s' % (app, str(e)[:120]))
    if not got:   # no internet: synthetic stand-in so the timing steps still run
        sh([FF, '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=1920x1080:rate=30', '-f', 'lavfi', '-i', 'sine=f=220:r=48000',
            '-t', str(CLIP_S), '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', CLIP])
        R['clip'] = {'game': 'SYNTHETIC (no trailer reachable)'}
    log('clip:', R.get('clip'))

with step('4b make banner copy (white bar 30-90 s, like the Dec 18 clips)'):
    # tonight's fault: a white strip with text burned into the footage; here a white bar with dark blocks inside, top 9 %
    vf = ("drawbox=x=0:y=0:w=iw:h=ih*0.09:color=white@0.95:t=fill:enable='between(t,30,90)',"
          "drawbox=x=iw*0.05:y=ih*0.025:w=iw*0.22:h=ih*0.04:color=black:t=fill:enable='between(t,30,90)',"
          "drawbox=x=iw*0.35:y=ih*0.025:w=iw*0.3:h=ih*0.04:color=black:t=fill:enable='between(t,30,90)'")
    sh([FF, '-y', '-v', 'error', '-i', CLIP, '-vf', vf, '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '20', '-an', CLIPBAR])

# ------------------------------------------------------------------ 2 setup
CBENV = '/kaggle/tmp_cbenv' if KAGGLE else os.path.join(TMP, 'cbenv'); PY = CBENV + '/bin/python'
ENV = {k: v for k, v in os.environ.items() if k not in ('PYTHONPATH', 'PYTHONHOME', 'MPLBACKEND')}
SKIP_VOICE = os.environ.get('VB_SKIP_VOICE') == '1'
with step('2a install voice model (same pins as Colab, fresh)'):
    if SKIP_VOICE: raise RuntimeError('skipped (VB_SKIP_VOICE=1)')
    sh([sys.executable, '-m', 'pip', '-q', 'install', 'uv'])
    UV = [sys.executable, '-m', 'uv']
    sh(UV + ['venv', CBENV, '--python', '3.11', '-q'], timeout=900)
    sh(UV + ['pip', 'install', '-q', '--python', PY, 'chatterbox-tts==0.1.7', 'torch==2.6.0', 'torchaudio==2.6.0', 'transformers==5.2.0',
             'numpy<2', 'setuptools<81', 'librosa'], timeout=1800)
    for f in glob.glob(CBENV + '/lib/python3*/site-packages/chatterbox/*.py'):
        t = open(f).read(); t2 = re.sub(r'token=os\.getenv\("HF_TOKEN"\) or True', 'token=os.getenv("HF_TOKEN") or None', t)
        if t2 != t: open(f, 'w').write(t2)

with step('2b install OCR (tesseract + RapidOCR)'):
    if not shutil.which('tesseract'):
        sh('apt-get -qq update && apt-get -qq install -y tesseract-ocr', timeout=900)
    sh([sys.executable, '-m', 'pip', '-q', 'install', 'rapidocr', 'onnxruntime', 'opencv-python-headless'], timeout=900)

with step('2c pack + restore voice env (what a saved Kaggle dataset would cost)'):
    if not os.path.exists(PY): raise RuntimeError('no env to pack')
    tp = os.path.join(TMP, 'cbenv.tar')
    t = time.time(); sh(['tar', 'cf', tp, '-C', os.path.dirname(CBENV), os.path.basename(CBENV)], timeout=1800); R['env_pack_s'] = round(time.time() - t, 1)
    R['env_size_gb'] = round(os.path.getsize(tp) / 1e9, 2)
    rd = os.path.join(TMP, 'restore'); os.makedirs(rd, exist_ok=True)
    t = time.time(); sh(['tar', 'xf', tp, '-C', rd], timeout=1800); R['env_restore_s'] = round(time.time() - t, 1)
    shutil.rmtree(rd, ignore_errors=True); os.remove(tp)

# ------------------------------------------------------------------ 3 voice (3 lines)
VO = r'''
import sys, time, torch, torchaudio, warnings; warnings.filterwarnings('ignore')
dev = 'cuda' if torch.cuda.is_available() else 'cpu'; t0 = time.time(); kind = 'turbo'
try:
    from chatterbox.tts_turbo import ChatterboxTurboTTS as M
    m = M.from_pretrained(device=dev); g = lambda s: m.generate(s, norm_loudness=False, temperature=0.8)
    g('Quick test.')
except Exception as e:
    kind = 'emotion (turbo failed: %s)' % str(e)[:80]
    from chatterbox.tts import ChatterboxTTS as M
    m = M.from_pretrained(device=dev); g = lambda s: m.generate(s, exaggeration=0.5, cfg_weight=0.5)
print('LOAD %.1f' % (time.time() - t0)); t1 = time.time(); secs = 0.0
L = ["GTA 6 just did something nobody expected.", "And the reason why might change how you play the ending forever.",
     "Here is what Rockstar is not telling you, and why it matters right now."]
for i, s in enumerate(L):
    w = g(s); torchaudio.save(sys.argv[1] + '/l%02d.wav' % i, w.cpu(), m.sr); secs += w.shape[-1] / m.sr
print('GEN %.1f AUDIO %.1f KIND %s DEV %s' % (time.time() - t1, secs, kind, dev))
'''
with step('3 voice: load model + 3 lines'):
    if not os.path.exists(PY): raise RuntimeError('voice env missing')
    vd = os.path.join(W, 'voice_test'); os.makedirs(vd, exist_ok=True)
    out = sh([PY, '-W', 'ignore', '-c', VO, vd], env=ENV, timeout=1800)
    m = re.search(r'LOAD ([\d.]+)', out); g = re.search(r'GEN ([\d.]+) AUDIO ([\d.]+) KIND (.+) DEV (\S+)', out)
    R['voice'] = {'load_s': float(m.group(1)) if m else None, 'gen_s': float(g.group(1)) if g else None,
                  'audio_s': float(g.group(2)) if g else None, 'model': g.group(3) if g else out[-300:], 'device': g.group(4) if g else None}
    if g: R['voice']['realtime_x'] = round(float(g.group(2)) / max(0.1, float(g.group(1))), 2)

# ------------------------------------------------------------------ 4 clip checks
_OCR = None


def ocr_frame(fp):
    """same idea as vb_frames.bad_text: tesseract words + RapidOCR big text -> True = text on screen"""
    global _OCR
    found = False
    if shutil.which('tesseract'):
        r = subprocess.run(['tesseract', fp, '-', '--psm', '11', 'tsv'], capture_output=True, text=True, timeout=120,
                           env=dict(os.environ, OMP_THREAD_LIMIT='1'))
        for ln in r.stdout.splitlines()[1:]:
            c = ln.split('\t')
            if len(c) >= 12 and len(re.sub(r'[^A-Za-z0-9]', '', c[11])) >= 3:
                try:
                    if float(c[10]) >= 70: found = True; break
                except ValueError:
                    pass
    try:
        if _OCR is None:
            from rapidocr import RapidOCR
            _OCR = RapidOCR()
        res = _OCR(fp)
        txts = getattr(res, 'txts', None) or ()
        scores = getattr(res, 'scores', None) or ()
        if any(len(t) >= 4 and s >= 0.85 for t, s in zip(txts, scores)): found = True
    except Exception:
        pass
    return found


def grab(args):
    src, t, fp = args
    subprocess.run([FF, '-v', 'error', '-y', '-ss', '%.2f' % t, '-i', src, '-frames:v', '1', '-vf', 'scale=-2:720', fp], timeout=120)
    return fp


with step('4c OLD clip check: every second of the whole clip'):
    td = os.path.join(TMP, 'old'); os.makedirs(td, exist_ok=True)
    sh([FF, '-v', 'error', '-i', CLIP, '-vf', 'fps=1,scale=-2:720', os.path.join(td, 'f%05d.png')])
    fr = sorted(glob.glob(td + '/f*.png'))
    t = time.time()
    with ThreadPoolExecutor(os.cpu_count() or 2) as ex: hits = list(ex.map(ocr_frame, fr))
    R['old_check'] = {'seconds': len(fr), 'ocr_s': round(time.time() - t, 1), 'text_s': int(sum(hits))}
    shutil.rmtree(td, ignore_errors=True)

random.seed(7)
CUTS = sorted(random.uniform(5, CLIP_S - 8) for _ in range(14))           # a Short's 14 planned cuts
POOL = sorted(random.uniform(5, CLIP_S - 8) for _ in range(20))           # swap candidates (same clip)


def ocr_proc(fp):
    return ocr_frame(fp)


with step('4d NEW clip check: only cut seconds + swap pool, 4 processes'):
    td = os.path.join(TMP, 'new'); os.makedirs(td, exist_ok=True)
    jobs = [(CLIP, c + o, os.path.join(td, 'c%02d_%d.png' % (i, k))) for i, c in enumerate(CUTS) for k, o in enumerate((0.2, 1.0, 1.8))]
    jobs += [(CLIP, p + 1.0, os.path.join(td, 'p%02d.png' % i)) for i, p in enumerate(POOL)]
    with ThreadPoolExecutor(8) as ex: fr = list(ex.map(grab, jobs))
    fr = [f for f in fr if os.path.exists(f)]
    with ProcessPoolExecutor(max(2, os.cpu_count() or 2)) as ex: hits = list(ex.map(ocr_proc, fr))
    R['new_check'] = {'frames': len(fr), 'text_frames': int(sum(hits))}
    shutil.rmtree(td, ignore_errors=True)


def banner_windows(src, dur, win=10.0, every=2.0):
    """static-banner check: a band at the top or bottom that stays the SAME (bright or high-contrast) while the footage moves.
    Streams 320x180 gray frames (tiny RAM). Returns the 10 s windows where a banner covers >= 2.5 % of the height."""
    import numpy as np
    w_, h_ = 320, 180
    p = subprocess.Popen([FF, '-v', 'error', '-i', src, '-vf', 'fps=%g,scale=%d:%d,format=gray' % (1 / every, w_, h_), '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE)
    frames = []
    while True:
        b = p.stdout.read(w_ * h_)
        if len(b) < w_ * h_: break
        frames.append(np.frombuffer(b, np.uint8).reshape(h_, w_).astype(np.float32))
    p.wait()
    n = int(win / every); out = []
    for i in range(0, max(0, len(frames) - n + 1), n):
        st = np.stack(frames[i:i + n]); sd = st.std(0); mn = st.mean(0)
        moving = float((sd[int(h_ * .3):int(h_ * .7)] > 8).mean())       # footage in the middle must be moving
        if moving < 0.15: continue                                         # still shot / title card: the other checks handle it
        static_bright = (sd < 4) & (mn > 170)
        rows = static_bright.mean(1) > 0.55                                # >55 % of a row is a still, bright strip
        band = np.concatenate([rows[:int(h_ * .25)], rows[int(h_ * .75):]])
        if band.sum() >= max(3, int(h_ * 0.025)):
            out.append((round(i * every, 1), round((i + n) * every, 1)))
    return out


with step('4e static-banner check (clean clip + banner copy)'):
    a = banner_windows(CLIP, CLIP_S); b = banner_windows(CLIPBAR, CLIP_S)
    R['banner'] = {'clean_clip_flags': a, 'banner_clip_flags': b,
                   'caught': bool(b) and all(30 - 10 <= s and e <= 90 + 10 for s, e in b) and not a}
    sh([FF, '-y', '-v', 'error', '-ss', '50', '-i', CLIPBAR, '-frames:v', '1', '-vf', 'scale=640:-2', os.path.join(W, 'preview_banner_clip.jpg')])

# ------------------------------------------------------------------ 5 render
SH_W, SH_H = 1080, 1920
CAP = "drawbox=x=iw*0.08:y=ih*0.40:w=iw*0.84:h=ih*0.07:color=black@0.55:t=fill,drawbox=x=iw*0.08:y=ih*0.40:w=8:h=ih*0.07:color=0x00E5FF:t=fill"


def seg_specs(kind, n, dur, shift=0.0):
    sp = []
    for i in range(n):
        t = 5 + ((i * 9.7 + shift) % (CLIP_S - 15))
        if kind == 'short':
            vf = 'scale=-2:%d:flags=lanczos,crop=%d:%d,eq=contrast=1.04:saturation=1.08,%s,fps=30' % (SH_H, SH_W, SH_H, CAP)
        else:
            vf = "scale=1920:1080:flags=lanczos,zoompan=z='min(zoom+0.0006,1.06)':d=1:s=1920x1080:fps=30,eq=contrast=1.03,%s" % CAP
        sp.append({'kind': kind, 'i': i, 't': round(t, 2), 'd': dur, 'vf': vf})
    return sp


def render_seg(args):
    sp, enc, gpu, cache = args
    key = hashlib.sha1(json.dumps([sp, enc], sort_keys=True).encode()).hexdigest()[:16]
    out = os.path.join(cache, '%s_%02d_%s.mp4' % (sp['kind'], sp['i'], key))
    if os.path.exists(out): return out, 0.0
    t = time.time()
    if enc == 'x264':
        cmd = [FF, '-y', '-v', 'error', '-ss', str(sp['t']), '-i', CLIP, '-t', str(sp['d']), '-vf', sp['vf'], '-an',
               '-c:v', 'libx264', '-preset', 'faster', '-crf', '16', '-pix_fmt', 'yuv420p', '-g', '60', out + '.part.mp4']
    else:
        cmd = [FFN, '-y', '-v', 'error', '-ss', str(sp['t']), '-i', CLIP, '-t', str(sp['d']), '-vf', sp['vf'], '-an',
               '-c:v', 'h264_nvenc', '-gpu', str(gpu), '-preset', 'p5', '-tune', 'hq', '-rc', 'vbr', '-cq', '18', '-b:v', '0',
               '-pix_fmt', 'yuv420p', '-g', '60', out + '.part.mp4']
    sh(cmd, timeout=900); os.replace(out + '.part.mp4', out)
    return out, time.time() - t


def concat(files, out):
    lst = out + '.txt'; open(lst, 'w').write(''.join("file '%s'\n" % f for f in files))
    sh([FF, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out])


SHORT = seg_specs('short', 14, 2.5); LONG = seg_specs('long', 15, 4.0, shift=3.3)
R['render'] = {'short_s': 35, 'long_slice_s': 60}

with step('5a OLD render: libx264, one shot after another (Short 35 s + long 60 s)'):
    c = os.path.join(TMP, 'cache_x264'); os.makedirs(c, exist_ok=True)
    fs = [render_seg((s, 'x264', 0, c))[0] for s in SHORT + LONG]
    concat(fs[:14], os.path.join(TMP, 'short_x264.mp4'))

if FFN:
    with step('5b NEW render: NVENC, Short + long together, all GPUs'):
        c = os.path.join(TMP, 'cache_nv'); os.makedirs(c, exist_ok=True)
        jobs = [(s, 'nv', k % NG, c) for k, s in enumerate(SHORT + LONG)]
        with ThreadPoolExecutor(max(4, 3 * NG)) as ex: res = list(ex.map(render_seg, jobs))
        concat([r[0] for r in res[:14]], os.path.join(W, 'short_nvenc_test.mp4'))
        concat([r[0] for r in res[14:]], os.path.join(TMP, 'long_nvenc_test.mp4'))
    with step('5c quality: NVENC vs libx264 (SSIM, 1 = same)'):
        o = sh([FF, '-v', 'info', '-i', os.path.join(W, 'short_nvenc_test.mp4'), '-i', os.path.join(TMP, 'short_x264.mp4'),
                '-lavfi', 'ssim', '-f', 'null', '-'])
        m = re.search(r'All:([\d.]+)', o); R['render']['ssim_nvenc_vs_x264'] = float(m.group(1)) if m else None
        sh([FF, '-y', '-v', 'error', '-ss', '10', '-i', os.path.join(W, 'short_nvenc_test.mp4'), '-frames:v', '1', '-vf', 'scale=360:-2',
            os.path.join(W, 'preview_short_frame.jpg')])
    with step('6 fix one shot: only that shot renders again'):
        c = os.path.join(TMP, 'cache_nv'); sp = [dict(s) for s in SHORT]
        sp[6]['t'] = round(sp[6]['t'] + 7.0, 2)                            # QC moved shot 7 to another moment
        res = [render_seg((s, 'nv', k % NG, c)) for k, s in enumerate(sp)]
        concat([r[0] for r in res], os.path.join(TMP, 'short_fixed.mp4'))
        R['fix'] = {'shots_rendered_again': sum(1 for r in res if r[1] > 0)}
else:
    R['notes'].append('no NVENC ffmpeg found: GPU render steps skipped')


# ------------------------------------------------------------------ 5d engine-style Short shot: 6 caption pop-ups (like 1-word captions)
#   OLD = every pop-up is a full 1440x2560 PNG read again every frame (-loop 1), shots one after another, libx264
#   NEW = pop-ups cropped to their own size and decoded once (loop filter), 4 shots at once, NVENC when there
def make_pngs():
    from PIL import Image, ImageDraw
    d0 = os.path.join(TMP, 'pngs'); os.makedirs(d0, exist_ok=True); bbs = []
    for i in range(6):
        im = Image.new('RGBA', (1440, 2560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([200, 300 + i * 300, 1240, 450 + i * 300], radius=20, fill=(10, 10, 20, 210))
        d.rectangle([200, 300 + i * 300, 212, 450 + i * 300], fill=(0, 229, 255, 255)); d.text((260, 340 + i * 300), 'WORD %d' % i, fill=(255, 255, 255, 255))
        im.save(os.path.join(d0, 'full%d.png' % i)); bb = im.getbbox(); im.crop(bb).save(os.path.join(d0, 'small%d.png' % i)); bbs.append(bb[:2])
    return d0, bbs


def eng_shot(args):
    style, enc, k, gpu, thr = args
    d0, bbs = PNGS; ins = ['-ss', str(5 + k * 3), '-t', '2.5', '-i', CLIP]; fc = ['[0:v]scale=-2:2560:flags=lanczos,crop=1440:2560[b0]']
    for i in range(6):
        en = "enable='between(t,%.1f,%.1f)'" % (i * 0.4, i * 0.4 + 0.4)
        if style == 'old':
            ins += ['-loop', '1', '-t', '2.7', '-i', os.path.join(d0, 'full%d.png' % i)]
            fc.append('[b%d][%d:v]overlay=0:0:%s[b%d]' % (i, i + 1, en, i + 1))
        else:
            ins += ['-i', os.path.join(d0, 'small%d.png' % i)]
            fc.append('[%d:v]loop=loop=-1:size=1,format=rgba[o%d];[b%d][o%d]overlay=%d:%d:%s[b%d]' % (i + 1, i, i, i, bbs[i][0], bbs[i][1], en, i + 1))
    ve = (['-c:v', 'h264_nvenc', '-gpu', str(gpu), '-preset', 'p5', '-rc', 'vbr', '-cq', '18', '-b:v', '0'] if enc == 'nv'
          else ['-c:v', 'libx264', '-preset', 'faster', '-crf', '16', '-threads', str(thr)])
    ff = FFN if enc == 'nv' else FF
    sh([ff, '-y', '-v', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[b6]', '-frames:v', '75', '-pix_fmt', 'yuv420p'] + ve
       + [os.path.join(TMP, 'eng_%s_%s_%d.mp4' % (style, enc, k))])


with step('5d engine-style shots: prep'):
    PNGS = make_pngs()
R['engine_style'] = {}
for name, style, enc, par in (('old x264 one by one', 'old', 'x264', 1), ('new x264 4 at once', 'new', 'x264', 4), ('new nvenc 4 at once', 'new', 'nv', 4)):
    if enc == 'nv' and not FFN: continue
    with step('5d ' + name + ' (8 shots = 20 s of Short)'):
        t = time.time()
        with ThreadPoolExecutor(par) as ex: list(ex.map(eng_shot, [(style, enc, k, k % NG, 4 if par == 1 else 1) for k in range(8)]))
        R['engine_style'][name] = {'s': round(time.time() - t, 1), 's_per_output_s': round((time.time() - t) / 20.0, 2)}

# ------------------------------------------------------------------ summary
T = R['times']; R['peak_ram_gb'] = peak_ram_gb()
oc = R.get('old_check', {}); nc = R.get('new_check', {})
lines = ['VB SPEEDTEST %s' % time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()),
         'machine: %s' % json.dumps(R.get('machine')), 'clip: %s' % json.dumps(R.get('clip')),
         'setup voice install: %s s | OCR install: %s s | env pack %s s, restore %s s, size %s GB' % (
             T.get('2a install voice model (same pins as Colab, fresh)'), T.get('2b install OCR (tesseract + RapidOCR)'),
             R.get('env_pack_s'), R.get('env_restore_s'), R.get('env_size_gb')),
         'voice: %s' % json.dumps(R.get('voice')),
         'clip check OLD: %s s for %s clip seconds (%.2f s per clip second) | NEW: %s s for %s frames' % (
             T.get('4c OLD clip check: every second of the whole clip'), oc.get('seconds'),
             (T.get('4c OLD clip check: every second of the whole clip') or 0) / max(1, oc.get('seconds') or 1),
             T.get('4d NEW clip check: only cut seconds + swap pool, 4 processes'), nc.get('frames')),
         'banner check: %s' % json.dumps(R.get('banner')),
         'render OLD x264 one by one: %s s | NEW nvenc parallel: %s s | ssim %s | fix 1 shot: %s s (%s shots again)' % (
             T.get('5a OLD render: libx264, one shot after another (Short 35 s + long 60 s)'),
             T.get('5b NEW render: NVENC, Short + long together, all GPUs'), R.get('render', {}).get('ssim_nvenc_vs_x264'),
             T.get('6 fix one shot: only that shot renders again'), R.get('fix', {}).get('shots_rendered_again')),
         'engine-style Short shots (s per output second): %s' % json.dumps(R.get('engine_style')),
         'peak RAM %s GB | errors: %s' % (R['peak_ram_gb'], R['errors'] or 'none'), 'notes: %s' % (R['notes'] or 'none'),
         'TOTAL %.1f min' % ((time.time() - T00) / 60)]
save(); open(os.path.join(W, 'summary.txt'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
shutil.rmtree(TMP, ignore_errors=True)
