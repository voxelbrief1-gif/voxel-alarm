# VoxelBrief one-shot fix (Dec 19 2026): change only the shots that are wrong, re-render only those, rebuild the final file.
#   Every other shot comes from the shot cache (tmp_build/seg_<key>.mp4, kept on Drive in <out>/state/segcache_<enc>/), so a fix
#   costs the changed shots + the join + the sound mix (+ the long's ident/preroll pass), not a whole build.
#   Captions, pops and headlines of a shot are drawn inside that shot, so they come back in the same style by themselves.
# Usage: python vbfix.py <work dir> <day file> <short|long> '<fixes json>'
#   fixes: {"<line>,<shot>": ["c12", 31.5], ...}   line = 0-based line of the day file, shot = 0-based visual inside that line
#          (same numbering as the storyboard sheet: L03 = line 2). A start of null = let the engine pick a clean moment.
# Prints VBFIX lines: what changed, how many shots were made again, the join/sound check, the minutes.
import os, sys, json, time, glob, re, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
WK, DAY, KIND, FIX = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
T0 = time.time(); DP = os.path.join(WK, DAY); LV = 'SHORT' if KIND == 'short' else 'LONG'
MARK = '# ---- VBFIX (shot fixes, newest wins; written by vbfix.py)'
src = open(DP, encoding='utf-8').read()
if MARK in src: src = src[:src.index(MARK)].rstrip('\n') + '\n'
full = open(DP, encoding='utf-8').read()
old = json.loads(re.search(r'^_VBFIX_ALL = (.*)$', full, re.M).group(1)) if '_VBFIX_ALL = ' in full else None
if old is None:
    # first fix on this video: pin EVERY footage moment the engine picks now, so moving one shot cannot shift the others
    PLAN = r'''
import os, sys, json, importlib.util
W = os.getcwd(); KIND = sys.argv[1]
sp_ = importlib.util.spec_from_file_location("engine", os.path.join(W, "engine.py")); E = importlib.util.module_from_spec(sp_)
sys.modules["engine"] = E; sp_.loader.exec_module(E)
LN, VODIR, MODE = (E.SHORT, E.SHORT_VODIR, "v") if KIND == "short" else (E.LONG, "vo_long", "h")
segs = E.plan(LN, VODIR, MODE)[0]; LS = list(E.LINE_START); out = {}; cnt = {}
for s in segs:
    li = max([q for q, t in enumerate(LS) if t <= s["t_global"] + 1e-6] or [0]); k = cnt.get(li, 0); cnt[li] = k + 1
    v = s["vis"]
    if v[0] == "clip" and k < len(LN[li][2]) and LN[li][2][k][0] == "clip" and not s.get("loop") and s.get("start") is not None:
        out["%d,%d" % (li, k)] = [v[1], float(s["start"])]
print("PINJSON " + json.dumps(out))
'''
    open(os.path.join(WK, 'vb_pin.py'), 'w').write(PLAN)
    rp = subprocess.run([sys.executable, 'vb_pin.py', KIND], cwd=WK, env=dict(os.environ, VB_DAY=DP), capture_output=True, text=True)
    m = [l for l in rp.stdout.splitlines() if l.startswith('PINJSON ')]
    if rp.returncode or not m: print(rp.stdout[-800:] + rp.stderr[-800:]); print('VBFIX STOP: could not read the current shot plan'); sys.exit(1)
    old = json.loads(m[-1][8:]); print('VBFIX: %d footage moments pinned as they are now' % len(old), flush=True)
old.update(FIX)
blk = [MARK, '_VBFIX_ALL = %s' % json.dumps(old, sort_keys=True),
       'for _key, (_cid, _st) in _VBFIX_ALL.items():',
       '    _li, _k = map(int, _key.split(",")); _v = %s[_li][2][_k]' % LV,
       '    if _v[0] in ("clip", "split"):',
       '        %s[_li][2][_k] = ("clip", _cid, None if _st is None else float(_st)) + tuple(_v[3:])' % LV]
open(DP, 'w', encoding='utf-8').write(src + '\n'.join(blk) + '\n')
print('VBFIX %s: %s' % (KIND, ', '.join('line %s shot %s -> %s @ %s' % (k.split(',')[0], k.split(',')[1], v[0], v[1]) for k, v in FIX.items())), flush=True)

# quick look at every NEW moment before rendering: not dark, not blurry (same limits as the storyboard: mean < 22, blur > 6.8)
FF = shutil.which('ffmpeg') or 'ffmpeg'; bad = []
for k, (cid, st) in FIX.items():
    if st is None: continue
    clip = os.path.join(WK, 'clips', cid + '.mp4')
    if not os.path.exists(clip): bad.append('%s: clip %s not here' % (k, cid)); continue
    r = subprocess.run([FF, '-v', 'info', '-ss', '%.2f' % (float(st) + 0.3), '-i', clip, '-t', '1.5', '-vf',
                        'fps=2,scale=640:-2,signalstats,blurdetect,metadata=print', '-f', 'null', '-'], capture_output=True, text=True)
    y = [float(x) for x in re.findall(r'lavfi\.signalstats\.YAVG=([\d.]+)', r.stderr)]
    b = [float(x) for x in re.findall(r'lavfi\.blur=([\d.]+)', r.stderr)]
    if y and sum(y) / len(y) < 22: bad.append('%s: %s @ %s is DARK (%.0f)' % (k, cid, st, sum(y) / len(y)))
    if b and sorted(b)[len(b) // 2] > 6.8: bad.append('%s: %s @ %s is BLURRY (%.1f)' % (k, cid, st, sorted(b)[len(b) // 2]))
for x in bad: print('VBFIX PROBLEM', x)
if bad: print('VBFIX STOP: new moment(s) fail the look check, nothing rendered'); sys.exit(1)

before = set(glob.glob(os.path.join(WK, 'tmp_build', 'seg_*.mp4')))
if '# VBPAR v1' not in open(os.path.join(WK, 'engine.py'), encoding='utf-8').read():
    subprocess.run([sys.executable, os.path.join(HERE, 'vbpar.py'), os.path.join(WK, 'engine.py')], check=True)
env = dict(os.environ, VB_DAY=DP, VB_SKIP_STORYBOARD='1', VB_PAR=os.environ.get('VB_PAR', str(max(2, min(6, os.cpu_count() or 2)))),
           PYTHONUNBUFFERED='1')
t = time.time()
r = subprocess.run([sys.executable, 'engine.py', KIND], cwd=WK, env=env, capture_output=True, text=True)
out = r.stdout + r.stderr
if r.returncode or 'DONE ' not in out:
    print(out[-2500:]); print('VBFIX STOP: engine failed (code %d)' % r.returncode); sys.exit(1)
new = set(glob.glob(os.path.join(WK, 'tmp_build', 'seg_*.mp4'))) - before
fin = re.findall(r'DONE \S+ -> (.+?\.mp4) \(', out)
print('VBFIX render: %d shot(s) made again, the rest from the cache, %.1f min' % (len(new), (time.time() - t) / 60), flush=True)
lists = sorted(glob.glob(os.path.join(WK, 'tmp_build', 'list_*.txt')), key=os.path.getmtime)
ok = True
for f in fin:
    c = subprocess.run([sys.executable, os.path.join(HERE, 'vbcheck.py'), f] + ([lists[-1]] if lists else []), capture_output=True, text=True)
    print(c.stdout.strip()); ok = ok and c.returncode == 0
print('VBFIX %s: %s in %.1f min' % ('DONE' if ok else 'CHECK FAILED', ', '.join(os.path.basename(f) for f in fin), (time.time() - T0) / 60))
sys.exit(0 if ok else 1)
