# VoxelBrief day build on Kaggle, v2 (Dec 20 2026 speed plan). Started by the Colab notebook (cell 5b); works from the private
# dataset bundle and zips everything for cell 7. v2 = KAGGLE FIRST: voice for all videos on Kaggle's GPU when Colab has no GPU
# (no more 1-2 min per line on Colab CPU), then the same onerun as Colab for every video in split.json.
#   v1 fixes kept: datasets mounted deeper (/kaggle/input/datasets/<owner>/<slug>/), tar already unpacked by Kaggle,
#   clip masks/scan files come back (the next run skips the ~19 min clip checks).
#   v2 adds: preflight report first (missing / vertical / duplicate clips, same picture twice, fonts, hashes);
#            voice stage (split.json "voice": true) = the notebook's own voice cells 2-4 (work/voice_cells.py) run here with
#            /content paths moved under /kaggle/working/content; voice zip comes back in the output (voice_out/) for Drive.
# Old v1: v1_backup/kaggle_shorts_runner_v1.py
import os, sys, glob, json, tarfile, subprocess, shutil, time, zipfile
T0 = time.time(); R = os.environ.get('VB_KG_ROOT', '/kaggle/working'); KI = os.environ.get('VB_KG_INPUT', '/kaggle/input')
B = sorted(glob.glob(KI + '/**/bundle.tar', recursive=True)); S = sorted(glob.glob(KI + '/**/split.json', recursive=True))
X = [os.path.dirname(os.path.dirname(p)) for p in glob.glob(KI + '/**/work/engine.py', recursive=True)]
if not S or not (B or X):
    print('INPUT TREE:', [os.path.relpath(os.path.join(r, f), KI) for r, _, fs in os.walk(KI) for f in fs][:60], flush=True)
    sys.exit('STOP: bundle not found in ' + KI)
SP = json.load(open(S[0])); MY = R + '/drive'; os.makedirs(MY, exist_ok=True)
RUN_ID = ''   # cell 5b writes this run's id here; a dataset from another run = STOP at once (Dec 20: stale version served old files)
print('RUN', RUN_ID or '-', '| dataset run', SP.get('run_id', '-'), '| videos', ', '.join(J['video'] for J in SP['jobs']), flush=True)
if RUN_ID and SP.get('run_id') != RUN_ID:
    open(R + '/kaggle_summary.txt', 'w').write('Kaggle build FAILED in 0.0 min\n  STALE DATASET: got run %s, expected %s\n' % (SP.get('run_id'), RUN_ID))
    sys.exit('STOP: stale dataset (run %s, expected %s)' % (SP.get('run_id'), RUN_ID))
DAYD = R + '/vb/' + SP['day_folder']; os.makedirs(DAYD, exist_ok=True)
shutil.rmtree(R + '/unp', ignore_errors=True)   # Dec 21: leftovers from an earlier try on a kept disk
if B and os.path.isfile(B[0]):
    with tarfile.open(B[0]) as tf: tf.extractall(R + '/unp')
else:   # already unpacked by Kaggle (read-only): copy it
    shutil.copytree(X[0], R + '/unp', dirs_exist_ok=True)
print('bundle from', B[0] if B else X[0], flush=True)
shutil.rmtree(DAYD + '/work', ignore_errors=True)   # Dec 21: a resume on the same disk (Lightning) gets the fresh kit, never a nested copy
shutil.move(R + '/unp/work', DAYD + '/work'); WK = DAYD + '/work'
OUTD = MY + '/' + SP['out_folder']; os.makedirs(OUTD, exist_ok=True)
def _merge(src, dst):   # keep what this disk already has (newer state from an earlier try), add only missing files
    for root_, _, fs_ in os.walk(src):
        for f_ in fs_:
            q_ = os.path.join(dst, os.path.relpath(os.path.join(root_, f_), src))
            if not os.path.exists(q_): os.makedirs(os.path.dirname(q_), exist_ok=True); shutil.move(os.path.join(root_, f_), q_)
for sub in ('clips_cache', 'state'):
    if os.path.isdir(R + '/unp/out/' + sub): _merge(R + '/unp/out/' + sub, OUTD + '/' + sub)
for d in glob.glob(R + '/unp/drive/*'):
    if os.path.isfile(d):   # single files, e.g. VB_mask_pool.zip (Dec 21)
        if not os.path.exists(MY + '/' + os.path.basename(d)): shutil.copyfile(d, MY + '/' + os.path.basename(d))
    else: _merge(d, MY + '/' + os.path.basename(d))
if os.path.exists(R + '/unp/out/kaggle_out_cache.zip'):   # Dec 21: masks/scan files of earlier runs come as ONE zip
    with zipfile.ZipFile(R + '/unp/out/kaggle_out_cache.zip') as _zc:
        for _n in _zc.namelist():
            if not os.path.exists(OUTD + '/' + _n): _zc.extract(_n, OUTD)
JOBS = SP['jobs']; NOTES = []
# ---- 0. clips the laptop uploaded as private datasets (vb-clips-<date>, folder.txt = Drive folder name) -> MY/<folder>
for _ft in glob.glob(KI + '/**/folder.txt', recursive=True):
    _nm = open(_ft).read().strip(); _dst = MY + '/' + _nm; os.makedirs(_dst, exist_ok=True); _n = 0
    for _p in glob.glob(os.path.dirname(_ft) + '/*.mp4'):
        _q = _dst + '/' + os.path.basename(_p)
        if not os.path.exists(_q): os.symlink(_p, _q); _n += 1
    NOTES.append('clips from the laptop upload: %s (%d files)' % (_nm, _n)); print(NOTES[-1], flush=True)
# ---- 1. preflight (report only here: cell 5b already stops the day on Colab before upload if it fails)
if os.path.exists(WK + '/preflight.py'):
    _jf = [WK + '/job_%s.json' % J['video'] for J in JOBS if os.path.exists(WK + '/job_%s.json' % J['video'])]
    r = subprocess.run([sys.executable, WK + '/preflight.py', WK, MY] + _jf, capture_output=True, text=True)
    NOTES += [l for l in r.stdout.splitlines() if l.startswith('PREFLIGHT')]
    print(r.stdout[-3000:], flush=True)
# ---- 2. voice on this machine's GPUs (only when Colab did not make it). Dec 20 round 2: Kaggle runs ONE GPU job at a time
#      (a 2nd push got 409), but that job has 2 T4s -> the voice folders are split over both GPUs (2 processes, same code).
VOICE_OK = True
def _vsrc(vc):   # Dec 20 night fix: EVERY /content/ path (also inside shell strings like 'rm -rf /content/cbenv') -> vc; no google.colab on Kaggle
    import re as _re
    _t = open(WK + '/voice_cells.py', encoding='utf-8').read().replace('from google.colab import drive', 'pass  # no google.colab on Kaggle')
    return _re.sub(r'(?<![\w/.])/content/', lambda m: vc + '/', _t)
def _vroot(vc, vd):
    os.makedirs(vc + '/drive', exist_ok=True)
    if not os.path.exists(vc + '/drive/MyDrive'): os.symlink(MY, vc + '/drive/MyDrive')
    if os.path.islink(vc + '/vbvoice'): os.remove(vc + '/vbvoice')
    os.symlink(vd, vc + '/vbvoice')
if SP.get('voice') and os.environ.get('VB_NO_CPU_VOICE') and not shutil.which('nvidia-smi'):
    open(R + '/kaggle_summary.txt', 'w').write('Backup build FAILED in 0.0 min\n  VOICE NOT READY: this kit still has to make the voice, and voice is never made on CPU\n'); sys.exit('STOP: voice not made yet (needs a GPU)')
if SP.get('voice'):
    tv = time.time()
    try:
        VC = R + '/content'; VD = MY + '/' + SP['src_folder'] + '/voice'
        if os.path.isdir(R + '/unp/voice'):
            os.makedirs(os.path.dirname(VD), exist_ok=True); shutil.rmtree(VD, ignore_errors=True); shutil.move(R + '/unp/voice', VD)
        VJ = JOBS[0]['vo_jobs']; jl = json.load(open(VD + '/' + VJ, encoding='utf-8'))
        ods = sorted(set(o for J in JOBS for o in J['vodirs']))
        try: NG = int(os.environ.get('VB_KG_NGPU') or len(subprocess.run(['nvidia-smi', '-L'], capture_output=True, text=True).stdout.strip().splitlines()))
        except Exception: NG = 0
        W = {od: sum(len(j['text'].split()) for j in jl['lines'] if j['od'] == od) for od in ods}
        GR = [[], []]
        for od in sorted(ods, key=lambda o: -W[o]): min(GR, key=lambda g: sum(W[o] for o in g)).append(od)   # balance by words
        SRCVC = {}
        if NG >= 2 and all(GR):
            procs = []
            for g, grp in enumerate(GR):
                vdg = R + '/voice_g%d' % g; shutil.rmtree(vdg, ignore_errors=True)
                shutil.copytree(VD, vdg, ignore=shutil.ignore_patterns('*.ipynb'))
                jg = dict(jl); jg['lines'] = [j for j in jl['lines'] if j['od'] in grp]
                json.dump(jg, open(vdg + '/' + VJ, 'w', encoding='utf-8'), ensure_ascii=False)
                vcg = R + '/content_g%d' % g; _vroot(vcg, vdg)
                open(R + '/voice_g%d.py' % g, 'w', encoding='utf-8').write('WK = %r\nMY = %r\n' % (WK, vcg + '/drive/MyDrive') + _vsrc(vcg))
                procs.append((g, grp, vcg, vdg, time.time(), subprocess.Popen([sys.executable, R + '/voice_g%d.py' % g],
                              env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(g)), stdout=open(R + '/voice_g%d.log' % g, 'w'), stderr=subprocess.STDOUT)))
            tg = []
            for g, grp, vcg, vdg, t0g, pr in procs:
                rc = pr.wait(); tg.append('GPU%d %s %.1f min' % (g, '+'.join(grp), (time.time() - t0g) / 60))
                print(open(R + '/voice_g%d.log' % g, errors='replace').read()[-1500:], flush=True)
                if rc: raise RuntimeError('voice on GPU%d failed (exit %d), see voice_g%d.log' % (g, rc, g))
                for od in grp: SRCVC[od] = vcg
            os.makedirs(VD + '/out', exist_ok=True)   # one voice zip for Drive, like Colab makes
            zs = sorted(glob.glob(R + '/voice_g*/out/vo_colab_*.zip'), key=os.path.getmtime)
            if zs:
                zp = VD + '/out/' + os.path.basename(zs[-1]); have = set()
                with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as zo:
                    for zf_ in zs:
                        with zipfile.ZipFile(zf_) as zi:
                            for n_ in zi.namelist():
                                if n_.split('/')[0] in sum(GR, []) and n_ not in have: zo.writestr(n_, zi.read(n_)); have.add(n_)
            VMODE = 'GPU x2 (%s)' % ', '.join(tg)
        else:
            _vroot(VC, VD)
            exec(compile(_vsrc(VC), 'voice_cells.py', 'exec'), {'__name__': '__voice__', 'WK': WK, 'MY': VC + '/drive/MyDrive'})
            SRCVC = {od: VC for od in ods}; VMODE = 'one GPU' if NG else 'CPU'
        nv = 0
        for od in ods:
            vs = SRCVC[od] + '/vo_out/' + od
            need = {str(j['k']): j['text'] for j in jl['lines'] if j['od'] == od}
            tx = json.load(open(vs + '/texts.json', encoding='utf-8')) if os.path.exists(vs + '/texts.json') else {}
            if tx != need or len(glob.glob(vs + '/l[0-9][0-9].wav')) != len(need): raise RuntimeError('voice not complete for ' + od)
            shutil.rmtree(WK + '/' + od, ignore_errors=True); shutil.copytree(vs, WK + '/' + od); nv += len(need)
        NOTES.append('VOICE on Kaggle %s: %d lines in %.1f min' % (VMODE, nv, (time.time() - tv) / 60))
        TIMES0 = [('voice ' + VMODE.split(' (')[0], (time.time() - tv) / 60)]
    except Exception as e:
        VOICE_OK = False; NOTES.append('VOICE FAILED on Kaggle: %s' % str(e)[:300])
    print(NOTES[-1], flush=True)
# ---- 2b. music (Dec 22): the CC BY Kevin MacLeod tracks (incompetech.com) are fetched HERE when the kit has none. Before, only
#      Colab's cell 5 fetched them, so a Modal/Kaggle/CPU run had no music or only the unverified fallback tracks.
def _music():
    import urllib.request, urllib.parse
    md = WK + '/music'; os.makedirs(md, exist_ok=True)
    have = glob.glob(md + '/kml_*.mp3')
    if have: return 'music: kit has %d CC BY tracks' % len(have)
    CC = [('kml_darkest_child.mp3', 'Darkest Child'), ('kml_cipher.mp3', 'Cipher'), ('kml_investigations.mp3', 'Investigations'),
          ('kml_sneaky_snitch.mp3', 'Sneaky Snitch'), ('kml_hitman.mp3', 'Hitman'), ('kml_volatile_reaction.mp3', 'Volatile Reaction'),
          ('kml_heartbreaking.mp3', 'Heartbreaking'), ('kml_lightless_dawn.mp3', 'Lightless Dawn')]
    got = 0
    for fn, t in CC:
        for _try in range(2):
            try:
                data = urllib.request.urlopen(urllib.request.Request('https://incompetech.com/music/royalty-free/mp3-royaltyfree/' + urllib.parse.quote(t) + '.mp3',
                                              headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
                if len(data) > 500000: open(md + '/' + fn, 'wb').write(data); got += 1; break
            except Exception:
                time.sleep(3)
    if not got:
        for f in glob.glob(WK + '/music_fallback/*.mp3'): shutil.copyfile(f, md + '/' + os.path.basename(f))
        return 'WARNING MUSIC LICENCE UNVERIFIED: no CC BY track could be fetched, fallback tracks used'
    return 'music CC BY (Kevin MacLeod, incompetech.com): %d/%d tracks' % (got, len(CC))
try:
    NOTES.append(_music())
except Exception as _e:
    NOTES.append('music step error: %s' % str(_e)[:120])
print(NOTES[-1], flush=True)
# ---- 3. build (same onerun as Colab)
done_ok = VOICE_OK; RESULT = {}
if VOICE_OK and not os.environ.get('VB_KG_NOBUILD'):
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg', 'opencv-python-headless', 'faster-whisper', 'rapidocr', 'onnxruntime'], check=False)
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe(); tp = R + '/nvtest.mp4'
    t = subprocess.run([FF, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=size=1920x1080:rate=30', '-t', '2', '-c:v', 'h264_nvenc', '-pix_fmt', 'yuv420p', tp], capture_output=True)
    ENC = 'nvenc' if (t.returncode == 0 and os.path.exists(tp) and os.path.getsize(tp) > 1000) else 'x264'
    os.environ.update(VB_ROOT=R, VB_PAR=os.environ.get('VB_PAR', '4'), VB_FAST='1', VB_ONLY=os.environ.get('VB_KG_ONLY', ''))   # Dec 21: backup lanes (GitHub, Lightning) build only the failed videos
    print('KAGGLE BUILD: %s | encoder %s | setup %.1f min' % (', '.join(J['video'] for J in JOBS), ENC, (time.time() - T0) / 60), flush=True)
    try:
        exec(compile(open(WK + '/onerun_split.py', encoding='utf-8').read(), 'onerun_split.py', 'exec'))
    except SystemExit:
        pass
    except Exception as e:
        done_ok = False; print('STOP SUMMARY: Kaggle build failed: %s' % str(e)[:400], flush=True)
# ---- 4. output for cell 7
with zipfile.ZipFile(R + '/shorts_out.zip', 'w', zipfile.ZIP_STORED) as z:
    for root, _, fs in os.walk(OUTD):
        for f in fs:
            if '/clips_cache' in root and f.endswith(('.mp4', '.part')): continue   # masks/scan files come back (next run skips the checks)
            p = os.path.join(root, f); z.write(p, 'out/' + os.path.relpath(p, OUTD))
    if SP.get('voice'):
        for p in glob.glob(MY + '/' + SP['src_folder'] + '/voice/out/vo_colab_*.zip'): z.write(p, 'voice_out/' + os.path.basename(p))
    if os.path.exists(WK + '/preflight.txt'): z.write(WK + '/preflight.txt', 'out/preflight.txt')
    if os.path.exists(MY + '/VB_mask_pool.zip'): z.write(MY + '/VB_mask_pool.zip', 'VB_mask_pool.zip')   # Dec 21: pool back to Drive as one file
_res = globals().get('RESULT') or {}
open(R + '/kaggle_summary.txt', 'w').write('Kaggle build %s in %.1f min\n' % ('ran' if done_ok else 'FAILED', (time.time() - T0) / 60)
    + ''.join('  %s\n' % n for n in NOTES)
    + ''.join('  TIME | %s | %.1f min\n' % (str(a_)[:60], b_) for a_, b_ in (globals().get('TIMES0', []) + (globals().get('TIMES') or [])))   # speed log (tools/build_times.py)
    + ''.join('  %s: %s\n' % (J['video'], str(_res.get(J['video'], 'not run' if VOICE_OK else 'not run (no voice)'))[:300]) for J in JOBS))
print(open(R + '/kaggle_summary.txt').read(), flush=True)
if not os.environ.get('VB_KG_KEEP'):
    for d in (R + '/unp', R + '/vb', MY, R + '/content'): shutil.rmtree(d, ignore_errors=True)
