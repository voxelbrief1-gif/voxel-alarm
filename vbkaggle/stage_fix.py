# Build a work folder for ONE video straight from the Drive copy (no notebook, no voice model, no clip download), then run vbfix.
# Everything comes from what the last build left on Drive: work/ (engine, day file, fonts, shots), the fixed day file in
# <out>/state, clips + scans in <out>/clips_cache, voice from <day>/voice/out/vo_colab_*.zip, music from VB_KIT/ccby,
# finished shots from <out>/state/segcache_<enc>. The new final replaces the old one in <out>/FINAL; new shots go to the cache.
# Usage: python stage_fix.py <pkg dir> <SRC day folder> <video: s1|s2|long> '<fixes json>'   (VB_OUTDIR = what goes back to Drive)
import os, sys, json, glob, shutil, subprocess, zipfile, hashlib, time
HERE = os.path.dirname(os.path.abspath(__file__))
PKG, SRC, VID, FIX = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
OUTD = os.path.abspath(os.environ.get('VB_OUTDIR', 'vbout')); D = os.path.join(PKG, 'drive')
ENC = os.environ.get('VB_ENC', 'x264'); T0 = time.time()
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def find(pat):
    h = sorted(glob.glob(os.path.join(D, pat)) + glob.glob(os.path.join(D, '*', pat)))
    return h[0] if h else None
day = find(SRC)
if not day: raise SystemExit('VBFIX STOP: %s not in the Drive copy' % SRC)
J = next((json.load(open(f, encoding='utf-8')) for f in glob.glob(day + '/voice/job_*.json')
          if json.load(open(f, encoding='utf-8')).get('video') == VID), None)
if not J: raise SystemExit('VBFIX STOP: no job file for video %s in %s/voice' % (VID, SRC))
OUT = find(J['out_folder']) or os.path.join(D, J['out_folder'])
WK = '/content/vb/%s/work' % J['day_folder']; shutil.rmtree(os.path.dirname(WK), ignore_errors=True)
shutil.copytree(day + '/work', WK)
for need in ('engine.py', J['day_file']):
    if not os.path.exists(os.path.join(WK, need)): raise SystemExit('VBFIX STOP: %s missing in %s/work' % (need, SRC))
# the day file exactly as the last build used it: original + the storyboard pins of that build
DP = os.path.join(WK, J['day_file']); fx, base = OUT + '/state/%s.day_fixed.py' % VID, OUT + '/state/%s.day_base.sha' % VID
shutil.copyfile(DP, DP + '.orig')
if os.path.exists(fx) and os.path.exists(base) and open(base).read().strip() == sha(DP):
    shutil.copyfile(fx, DP); print('VBFIX: pins + fixes of the last build restored')
else:
    print('VBFIX NOTE: no matching pinned day file in state/, using the day file as uploaded')
# clips + scans + framing
os.makedirs(WK + '/clips', exist_ok=True); n = 0
for f in glob.glob(OUT + '/clips_cache/c*.*'):
    if f.endswith(('.mp4', '.sections.json', '.clean.json', '.scan2.npy', '.size', '.frame.json')):
        d = os.path.join(WK, 'clips', os.path.basename(f))
        if not os.path.exists(d): shutil.copy2(f, d); n += f.endswith('.mp4')
print('VBFIX: %d clips from the Drive cache' % n)
# voice (+ word times) from the voice zip of this day
zs = sorted(glob.glob(day + '/voice/out/vo_colab_*.zip'), key=os.path.getmtime)
if not zs: raise SystemExit('VBFIX STOP: no voice zip in %s/voice/out' % SRC)
with zipfile.ZipFile(zs[-1]) as z:
    for m in z.namelist():
        if m.split('/')[0] in J['vodirs']: z.extract(m, WK)
miss = [od for od in J['vodirs'] if not glob.glob(WK + '/' + od + '/l*.wav')]
if miss: raise SystemExit('VBFIX STOP: voice zip has no lines for %s' % miss)
# music (same CC BY tracks the build used)
os.makedirs(WK + '/music', exist_ok=True)
for f in glob.glob(D + '/VB_KIT/ccby/*.mp3') + glob.glob(D + '/*/VB_KIT/ccby/*.mp3'):
    if not os.path.exists(WK + '/music/' + os.path.basename(f)): shutil.copy2(f, WK + '/music/')
if not glob.glob(WK + '/music/*.mp3'): print('VBFIX NOTE: no CC BY music found in VB_KIT/ccby')
# finished shots of this encoder
SC = OUT + '/state/segcache_' + ENC; os.makedirs(WK + '/tmp_build', exist_ok=True); k = 0
for f in glob.glob(SC + '/seg_*.mp4'):
    d = WK + '/tmp_build/' + os.path.basename(f)
    if not os.path.exists(d): shutil.copy2(f, d); k += 1
print('VBFIX: %d finished shots (%s) from Drive, staged in %.1f min' % (k, ENC, (time.time() - T0) / 60), flush=True)
before = set(os.listdir(WK + '/tmp_build'))
r = subprocess.run([sys.executable, os.path.join(HERE, 'vbfix.py'), WK, J['day_file'], J['kind'], FIX], env=dict(os.environ, VB_ENC=ENC))
# hand back: new final (replaces the old one), new shots, the day file with the fix block (so the next build keeps the fix)
os.makedirs(OUTD, exist_ok=True); rel = os.path.relpath(OUT, D); back = os.path.join(OUTD, 'drive', rel)
if r.returncode == 0:
    for f in glob.glob(os.path.dirname(WK) + '/FINAL/**/*.mp4', recursive=True) + glob.glob(os.path.dirname(WK) + '/FINAL/**/*.srt', recursive=True):
        rr = os.path.relpath(f, os.path.dirname(WK) + '/FINAL')
        if os.sep not in rr: continue
        d = os.path.join(back, 'FINAL', rr); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(f, d)
    for f in set(os.listdir(WK + '/tmp_build')) - before:
        if f.startswith('seg_') and f.endswith('.mp4'):
            d = os.path.join(back, 'state', 'segcache_' + ENC, f); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(WK + '/tmp_build/' + f, d)
    d = os.path.join(back, 'state', '%s.day_fixed.py' % VID); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(DP, d)
    open(os.path.join(back, 'state', '%s.day_base.sha' % VID), 'w').write(sha(DP + '.orig'))
open(os.path.join(OUTD, 'status.txt'), 'w').write(('FIXED %s in %.1f min' % (VID, (time.time() - T0) / 60)) if r.returncode == 0 else 'FIX STOP (see report)')
print(open(os.path.join(OUTD, 'status.txt')).read())
sys.exit(r.returncode)
