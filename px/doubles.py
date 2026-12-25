"""Doubles between a build folder and its delivery folder on vb2drive. doubles.py list | doubles.py delete NAME NAME ...
Looks only at BUILDS/PX_<job>/out and BUILDS/PX_FINAL_<date>. Deletes only named files of the build folder whose md5 AND size are the same as a file that stays in the delivery folder at that moment. Nothing else is ever touched."""
import sys, os, json, subprocess
J = os.environ['JOB']; A = f'vb2drive:BUILDS/PX_{J}/out'; B = f'vb2drive:BUILDS/PX_FINAL_{J.split("_")[0]}'
def ls(p): return [f for f in json.loads(subprocess.run(['rclone', 'lsjson', p, '-R', '--files-only', '--hash'], capture_output=True, text=True, check=True).stdout)]
def free(): return json.loads(subprocess.run(['rclone', 'about', 'vb2drive:', '--json'], capture_output=True, text=True, check=True).stdout)
mb = lambda n: f'{n / 1e6:.1f} MB'; h = lambda f: (f.get('Hashes') or {}).get('md5'); a, b = ls(A), ls(B); keep = {(h(f), f['Size']): f['Path'] for f in b if h(f)}
print('FREE before', mb(free().get('free', 0))); names = [f['Path'] for f in a]; dbl = {}
for f in sorted(a, key=lambda f: -f['Size']):
    k = keep.get((h(f), f['Size'])) if h(f) else None
    if k and names.count(f['Path']) == 1: dbl[f['Path']] = f['Size']
    print('DOUBLE' if f['Path'] in dbl else 'KEEP  ', f['Path'], mb(f['Size']), (h(f) or '')[:10], '= ' + k if k else '')
print('doubles', len(dbl), mb(sum(dbl.values())), '| build folder', mb(sum(f['Size'] for f in a)), '| delivery files', len(b))
if sys.argv[1] == 'delete':
    n = 0
    for p in sys.argv[2:]:
        if p not in dbl: print('NOT DELETED, no proven double:', p); continue
        subprocess.run(['rclone', 'deletefile', f'{A}/{p}', '--drive-use-trash=false'], check=True); n += dbl[p]; print('deleted', p, mb(dbl[p]))
    a2, b2 = {f['Path'] for f in ls(A)}, {(f['Path'], h(f)) for f in ls(B)}
    print('gone from build folder:', all(p not in a2 for p in sys.argv[2:] if p in dbl), '| delivery folder unchanged:', b2 == {(f['Path'], h(f)) for f in b}, '| freed', mb(n)); print('FREE after', mb(free().get('free', 0)))
