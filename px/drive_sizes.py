"""Read-only size report of the Drive -> sizes.json (kept on Drive, names never printed in the public log)."""
import json, subprocess, collections
r = lambda *a: subprocess.run(['rclone', *a], capture_output=True, text=True).stdout
ab = json.loads(r('about', 'gdsafe:', '--json')); L = json.loads(r('lsjson', '-R', '--files-only', '--no-mimetype', '--fast-list', 'gdsafe:') or '[]')
T = collections.defaultdict(lambda: [0, 0, '']); ext = collections.defaultdict(lambda: collections.Counter())
for f in L:
    p = f['Path'].split('/')
    for d in range(1, min(4, len(p))): k = '/'.join(p[:d]); t = T[k]; t[0] += f['Size']; t[1] += 1; t[2] = max(t[2], f['ModTime'][:16]); ext[k][p[-1].rsplit('.', 1)[-1].lower()[:5]] += f['Size']
    if len(p) == 1: t = T['(top level files)']; t[0] += f['Size']; t[1] += 1; t[2] = max(t[2], f['ModTime'][:16])
rows = [dict(path=k, mb=round(v[0] / 1e6, 1), files=v[1], last=v[2], kinds={e: round(s / 1e6) for e, s in ext[k].most_common(4)}) for k, v in T.items() if v[0] > 3e7 or '/' not in k]
big = sorted(({'path': f['Path'], 'mb': round(f['Size'] / 1e6), 'last': f['ModTime'][:16]} for f in L), key=lambda x: -x['mb'])[:80]
json.dump(dict(about=ab, rows=sorted(rows, key=lambda x: -x['mb']), big=big), open('sizes.json', 'w'), indent=0); print({k: round(v / 1e9, 2) for k, v in ab.items() if isinstance(v, (int, float))}, len(L), 'files')
