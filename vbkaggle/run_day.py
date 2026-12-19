# VoxelBrief day build WITHOUT the user (Dec 19 2026): runs the day's Colab notebook unchanged on Kaggle (2 x T4) or on a
# GitHub runner (CPU), with a local copy of the needed My Drive folders standing in for Google Drive.
#   VB_STAGE=A   checks only (voice, clips, precheck, storyboard + its own fixes) for EVERY video, no render, nothing marked done
#   VB_STAGE=B   normal one run (checks again, then render)          VB_STAGE=AB (default) = A for all videos, then B only if A is clean
# Speed: engine copy gets vbpar.py (shots rendered in parallel, NVENC over all GPUs); clip scans, framing and finished shots are
# kept in the out folder's state/ on Drive, so the next run (or a one-shot fix) reuses them.
# Usage: python run_day.py <pkg dir>     pkg = drive/ (My Drive subset), nb.ipynb, mtimes.json (optional)
# Writes $VB_OUTDIR (default ./vbout): drive/<changed or new files, same paths>, report.txt, status.txt
import os, sys, json, time, shutil, glob, subprocess, hashlib, re, traceback, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(sys.argv[1]); OUTD = os.path.abspath(os.environ.get('VB_OUTDIR', 'vbout'))
STAGE = os.environ.get('VB_STAGE', 'AB').upper(); MACHINE = os.environ.get('VB_MACHINE', 'kaggle')
MY = '/content/drive/MyDrive'; T0 = time.time(); LOG = []
os.makedirs(OUTD, exist_ok=True)


def say(*a):
    s = ' '.join(str(x) for x in a); print(s, flush=True); LOG.append(s)


# ------------------------------------------------------------------ 1 Drive stand-in: copy the package, give files their Drive times back
def snap(root):
    out = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f); st = os.stat(p); out[os.path.relpath(p, root)] = (st.st_size, int(st.st_mtime))
    return out


t = time.time()
if os.path.islink(MY) or os.path.exists(MY): shutil.rmtree(MY, ignore_errors=True)
os.makedirs(os.path.dirname(MY), exist_ok=True)
subprocess.run(['cp', '-a', os.path.join(PKG, 'drive'), MY], check=True)
mt = os.path.join(PKG, 'mtimes.json')
if os.path.exists(mt):   # rclone lsjson times: same times on every machine -> same engine cache keys everywhere
    n = 0
    for rel, ts in json.load(open(mt)).items():
        p = os.path.join(MY, rel)
        if os.path.exists(p): os.utime(p, (ts, ts)); n += 1
    say('drive times restored: %d files' % n)
BEFORE = snap(MY)
say('drive copy ready: %d files, %.1f GB in %.0f s' % (len(BEFORE), sum(v[0] for v in BEFORE.values()) / 1e9, time.time() - t))

# ------------------------------------------------------------------ 2 Colab stand-ins
sys.path.insert(0, os.path.join(HERE, 'shim'))
_cf0 = shutil.copyfile
def _copyfile(src, dst, *a, **k):   # keep the file time on every copy (engine cache keys use size + time)
    r = _cf0(src, dst, *a, **k)
    try:
        st = os.stat(src); os.utime(dst, (st.st_atime, st.st_mtime))
    except OSError:
        pass
    return r
shutil.copyfile = _copyfile

# ------------------------------------------------------------------ 3 notebook cells + patches
nb = json.load(open(os.path.join(PKG, 'nb.ipynb'), encoding='utf-8'))
cells = [''.join(c['source']) for c in nb['cells'] if c.get('cell_type') == 'code']
say('notebook: %d code cells' % len(cells))
i6 = next(i for i, c in enumerate(cells) if '# 6. ONE RUN' in c)
i5 = next(i for i, c in enumerate(cells) if 'RENDER SETUP OK' in c)
OR_PATCH = [
    # scans, framing and clips go to the Drive cache together and come back together
    ("('.mp4', '.sections.json', '.clean.json')", "('.mp4', '.sections.json', '.clean.json', '.scan2.npy', '.scan2.npy.size', '.frame.json')", None),
    ("def sync(tag):\n    k = 0\n",
     "def sync(tag):\n    k = 0\n    for _c in sorted(os.path.basename(f)[:-4] for f in glob.glob(WK + '/clips/c*.mp4')): cache_put(_c)   # VB: scans + framing to Drive too\n", 1),
    # stage A: every check, no render, nothing marked done
    ("        for st in J['steps']:\n            if st['args'][0] in ('precheck', 'storyboard'): continue\n",
     "        for st in J['steps']:\n            if st['args'][0] in ('precheck', 'storyboard'): continue\n            if os.environ.get('VB_STAGE') == 'A': continue\n", 1),
    ("        open(STATE + '/%s.done' % tag, 'w').write(done_key(J))\n        RESULT[tag] = 'OK in %.0f min' % mins(tv)\n",
     "        if os.environ.get('VB_STAGE') == 'A':\n            RESULT[tag] = 'OK checks in %.0f min' % mins(tv)\n        else:\n"
     "            open(STATE + '/%s.done' % tag, 'w').write(done_key(J))\n            RESULT[tag] = 'OK in %.0f min' % mins(tv)\n", 1),
]
c6 = cells[i6]
for a, b, n in OR_PATCH:
    k = c6.count(a)
    if k == 0 or (n is not None and k != n):
        say('PATCH MISSING in onerun (%dx): %s' % (k, a.strip()[:80])); raise SystemExit('VBRUN STOP: onerun changed, patch list needs an update')
    c6 = c6.replace(a, b)
cells[i6] = c6

PAR = r'''
# VB (Claude's runner): parallel shots + restore finished shots of this encoder
import subprocess as _sp, os as _os, glob as _gl, shutil as _sh, sys as _sys
r = _sp.run([_sys.executable, %r, WK + '/engine.py'], capture_output=True, text=True); print(r.stdout.strip() or r.stderr[-400:])
_g = len([l for l in _sp.run(['nvidia-smi', '-L'], capture_output=True, text=True).stdout.splitlines() if l.strip()]) if _sh.which('nvidia-smi') else 0
_os.environ['VB_GPUS'] = str(max(1, _g)); _os.environ['VB_PAR'] = str(max(2, min(6, (_os.cpu_count() or 2))))
_sc = MY + '/' + JOBS[0]['out_folder'] + '/state/segcache_' + ENC; _os.makedirs(WK + '/tmp_build', exist_ok=True); _n = 0
for _f in _gl.glob(_sc + '/seg_*.mp4'):
    _d = WK + '/tmp_build/' + _os.path.basename(_f)
    if not _os.path.exists(_d): _sh.copyfile(_f, _d); _n += 1
print('VB: %%s GPU(s), %%s shots at once, encoder %%s, %%d finished shots back from Drive' %% (_os.environ['VB_GPUS'], _os.environ['VB_PAR'], ENC, _n))
''' % os.path.join(HERE, 'vbpar.py')

# ------------------------------------------------------------------ 4 run cells in one IPython shell (same as Colab)
from IPython.core.interactiveshell import InteractiveShell
SH = InteractiveShell.instance(colors='nocolor')


class Tee(io.TextIOBase):
    def __init__(self, f): self.f = f; self.buf = ''
    def write(self, s):
        self.f.write(s); self.f.flush(); self.buf += s
        while '\n' in self.buf:
            ln, self.buf = self.buf.split('\n', 1); LOG.append(ln)
        return len(s)


def run_cell(code, label):
    say('\n>>> ' + label); t = time.time()
    with contextlib.redirect_stdout(Tee(sys.__stdout__)):
        r = SH.run_cell(code, store_history=False)
    ok = r.success
    if not ok:
        e = r.error_in_exec or r.error_before_exec; say('!!! %s FAILED: %s' % (label, str(e)[:500]))
    say('<<< %s %s in %.1f min' % (label, 'OK' if ok else 'FAILED', (time.time() - t) / 60))
    return ok


STATUS = 'STOP'
ok = True
# early check (seconds): which real file every local clip uses, two clips on the same footage = stop now, not 20 min in
_wk = sorted(os.path.dirname(p) for p in glob.glob(MY + '/**/work/engine.py', recursive=True))
_cd = sorted(d for d in glob.glob(MY + '/**/VB_clips_*', recursive=True) if os.path.isdir(d))
if _wk and _cd and STAGE != 'B':
    r = subprocess.run([sys.executable, os.path.join(HERE, 'vbstage_a.py'), _wk[-1]] + _cd, capture_output=True, text=True)
    for l in (r.stdout + r.stderr).strip().splitlines(): say(l)
    if r.returncode: ok = False; STATUS = 'STOP at early check (local clips)'
for i in (range(i6) if ok else []):
    if not run_cell(cells[i], 'cell %d' % (i + 1)): ok = False; break
    if i == i5 and not run_cell(PAR, 'VB parallel setup'): ok = False; break


def result():
    R = SH.user_ns.get('RESULT') or {}; J = SH.user_ns.get('JOBS') or []
    return {j['video']: R.get(j['video'], 'not run') for j in J}


if ok:
    stages = ['A', 'B'] if STAGE == 'AB' else [STAGE]
    for st in stages:
        os.environ['VB_STAGE'] = st
        run_cell(cells[i6], 'cell 6 one run, stage %s' % st)
        R = result(); say('STAGE %s RESULT: %s' % (st, json.dumps(R)))
        if any(not v.startswith('OK') for v in R.values()):
            STATUS = 'STOP at stage %s' % st; break
        STATUS = 'CHECKS OK' if st == 'A' else 'ALL BUILT'
elif STATUS == 'STOP':
    STATUS = 'STOP before the one run'

# ------------------------------------------------------------------ 5 join + A/V check of every finished video, keep finished shots
ns = SH.user_ns; WK = ns.get('WK'); OUT = ns.get('OUT'); ENC = ns.get('ENC', 'x264')
checks = []
if OUT and os.path.isdir(OUT + '/FINAL'):
    lists = sorted(glob.glob(WK + '/tmp_build/list_*.txt')) if WK else []
    for v in sorted(glob.glob(OUT + '/FINAL/**/*.mp4', recursive=True)):
        if os.path.getmtime(v) < T0: continue   # only videos made in this run
        prev = [l for l in lists if os.path.getmtime(l) <= os.path.getmtime(v) + 1]   # the join list written just before this video
        lst = max(prev, key=os.path.getmtime) if prev else None
        r = subprocess.run([sys.executable, os.path.join(HERE, 'vbcheck.py'), v] + ([lst] if lst else []), capture_output=True, text=True)
        checks += [l for l in r.stdout.splitlines() if l.startswith('VBCHECK')]
    for l in checks: say(l)
    if any('PROBLEM' in l for l in checks) and STATUS == 'ALL BUILT': STATUS = 'BUILT BUT JOIN/SOUND CHECK FAILED'
if WK and OUT:
    sc = OUT + '/state/segcache_' + ENC; os.makedirs(sc, exist_ok=True); k = 0
    used = set()
    for l in glob.glob(WK + '/tmp_build/list_*.txt'):
        used |= {x.split("'")[1] for x in open(l, encoding='utf8') if x.startswith('file ')}
    for f in used:
        d = os.path.join(sc, os.path.basename(f))
        if os.path.exists(f) and not os.path.exists(d): shutil.copyfile(f, d); k += 1
    say('finished shots kept for next time: %d new' % k)

# ------------------------------------------------------------------ 6 hand back: changed/new Drive files + report
AFTER = snap(MY); ch = [r for r, v in AFTER.items() if BEFORE.get(r) != v]
GB = sum(AFTER[r][0] for r in ch) / 1e9
for r in ch:
    d = os.path.join(OUTD, 'drive', r); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(os.path.join(MY, r), d)
rep = ['VB AUTO BUILD %s UTC | machine %s | stage %s | %.0f min' % (time.strftime('%Y-%m-%d %H:%M', time.gmtime()), MACHINE, STAGE, (time.time() - T0) / 60),
       'STATUS: ' + STATUS, 'RESULT: ' + json.dumps(result()), 'changed Drive files: %d (%.2f GB)' % (len(ch), GB)] + checks + \
      ['', '---- last 400 log lines ----'] + LOG[-400:]
open(os.path.join(OUTD, 'report.txt'), 'w').write('\n'.join(rep) + '\n')
if OUT:
    d = os.path.join(OUTD, 'drive', os.path.relpath(OUT, MY), 'AUTO_BUILD_REPORT.txt'); os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(os.path.join(OUTD, 'report.txt'), d)
open(os.path.join(OUTD, 'status.txt'), 'w').write(STATUS + '\n')
print('VBRUN STATUS: %s | %d changed files (%.2f GB) | %.0f min' % (STATUS, len(ch), GB, (time.time() - T0) / 60), flush=True)
