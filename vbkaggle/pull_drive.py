# Copy what the day's notebook reads from My Drive into <pkg>/drive (same paths), plus the notebook and the Drive file times.
# Usage: python pull_drive.py <SRC day folder> <notebook name or ""> <pkg>
import os, sys, json, re, subprocess, glob
SRC, NBN, PKG = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(PKG + '/drive', exist_ok=True)
def rc(*a, out=True):
    r = subprocess.run(['rclone'] + list(a), capture_output=True, text=True)
    if r.returncode: raise SystemExit('VB STOP: rclone %s failed: %s' % (a[0], r.stderr[-300:]))
    return r.stdout
dirs = [d.rstrip('/') for d in rc('lsf', 'gd:', '--dirs-only', '--max-depth', '2').splitlines()]
def where(name):
    hit = [d for d in dirs if d == name] or [d for d in dirs if d.endswith('/' + name)]
    return hit[0] if hit else None
day = where(SRC)
if not day: raise SystemExit('VB STOP: folder %s not found in My Drive (top level or one folder down)' % SRC)
nbs = json.loads(rc('lsjson', 'gd:' + day, '--files-only', '--include', '*.ipynb'))
nbs = [n for n in nbs if not n['Name'].startswith(('OLD', 'DO_NOT'))]
if NBN: nbs = [n for n in nbs if n['Name'] == NBN]
if not nbs: raise SystemExit('VB STOP: no notebook in %s' % day)
nb = sorted(nbs, key=lambda n: n['ModTime'])[-1]['Name']
rc('copyto', 'gd:%s/%s' % (day, nb), PKG + '/nb.ipynb')
code = '\n'.join(''.join(c['source']) for c in json.load(open(PKG + '/nb.ipynb', encoding='utf-8'))['cells'] if c.get('cell_type') == 'code')
print('notebook:', nb)
want = {day}
for name in sorted(set(re.findall(r"VB_clips_[\w\-]+|VB_KIT\b|VB_voice_test_[\w\-]+", code))):
    w = where(name)
    if w: want.add(w)
    else: print('note: %s not on Drive (the notebook will say if it needs it)' % name)
# out folder (state, clip cache, earlier finals) from the day's job files
tmp = PKG + '/jobs'; rc('copy', 'gd:%s/voice' % day, tmp, '--include', 'job_*.json', '--include', 'videos.json')
outs = {json.load(open(f, encoding='utf-8')).get('out_folder') for f in glob.glob(tmp + '/job_*.json')}
for o in outs:
    if not o: continue
    w = where(o) or o
    want.add(w)
mt = {}
EXC = ['--exclude', 'FINAL/**', '--exclude', '*.part']
import calendar, time as _t
def ts(s):   # rclone time "2026-12-18T20:42:38.638000000Z" -> epoch seconds
    return calendar.timegm(_t.strptime(s[:19], '%Y-%m-%dT%H:%M:%S'))
for w in sorted(want):
    print('copy in:', w)
    subprocess.run(['rclone', 'copy', 'gd:' + w, PKG + '/drive/' + w, '--transfers', '8', '-q'] + EXC, check=False)
    for f in json.loads(rc('lsjson', '-R', '--files-only', 'gd:' + w) or '[]'):
        mt[w + '/' + f['Path']] = ts(f['ModTime'])
json.dump(mt, open(PKG + '/mtimes.json', 'w'))
print('VB: %d Drive folders, %d files' % (len(want), len(mt)))
