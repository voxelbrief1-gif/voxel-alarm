#!/usr/bin/env python3
"""Checked permanent delete. jobs/drive_delete.txt lines: path|expected_MB|expected_files|final_path[|include1,include2]
expected_MB: number (must be within 5% or 3 MB) or <N (must be below N MB). expected_files: number or * (any).
final_path: folder that must hold an .mp4 over 5 MB (the kept final), or - when the item has no video final.
optional 7th field: ids=a,b (matched files must have exactly these ids) ; idsha=<16 hex> (sha256 of the sorted ids must match) ; dirsha=<16 hex> (same, over the whole folder before includes) ; copy=remote:path (every file must exist there with same size). optional 6th field today_ok: files made today are expected (user named them). include list: delete only files matching these patterns (folder stays), size check counts only them.
Always: no matching file changed today (UTC). Otherwise SKIP with the reason."""
import json, subprocess, datetime as dt, fnmatch
today = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')
def rc(*a):
    r = subprocess.run(['rclone', *a], capture_output=True, text=True); return r.returncode, r.stdout, r.stderr
for line in open('jobs/drive_delete.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    parts = [x.strip() for x in line.split('|')]
    p, mb, n, fin = parts[:4]; inc = [x for x in (parts[4].split(',') if len(parts) > 4 else []) if x]; today_ok = len(parts) > 5 and parts[5] == 'today_ok'
    extra = dict(kv.split('=', 1) for kv in parts[6].split(';') if '=' in kv) if len(parts) > 6 else {}
    if '..' in p or p.startswith('/') or not p or p.count('/') < 0: print('SKIP bad path', p); continue
    c, out, err = rc('lsjson', 'gd:' + p, '-R', '--files-only')
    if c: print('SKIP %s: not found (%s)' % (p, err.strip()[-120:])); continue
    fs = json.loads(out or '[]')
    if 'dirsha' in extra:
        import hashlib
        if hashlib.sha256(','.join(sorted(f.get('ID', '') for f in fs)).encode()).hexdigest()[:16] != extra['dirsha']:
            print('SKIP %s: folder ids differ from the ones checked' % p); continue
    if inc: fs = [f for f in fs if any(fnmatch.fnmatch(f['Name'], pat) for pat in inc)]
    size = sum(f['Size'] for f in fs) / 1e6; newest = max([f['ModTime'][:10] for f in fs] or ['-'])
    if not fs: print('SKIP %s: nothing matches' % p); continue
    ok_size = (size < float(mb[1:])) if mb.startswith('<') else abs(size - float(mb)) <= max(3, 0.05 * float(mb))
    ok_n = n == '*' or len(fs) == int(n)
    if not (ok_size and ok_n):
        print('SKIP %s: now %.0f MB %d files, reported %s MB %s files' % (p, size, len(fs), mb, n)); continue
    if newest >= today and not today_ok: print('SKIP %s: a file changed today (%s), may be in use' % (p, newest)); continue
    if 'ids' in extra and set(f.get('ID', '') for f in fs) != set(extra['ids'].split(',')):
        print('SKIP %s: file ids differ from the ones named' % p); continue
    if 'idsha' in extra:
        import hashlib
        if hashlib.sha256(','.join(sorted(f.get('ID', '') for f in fs)).encode()).hexdigest()[:16] != extra['idsha']:
            print('SKIP %s: file ids differ from the ones checked' % p); continue
    if 'copy' in extra:
        c, out, err = rc('lsjson', extra['copy'], '-R', '--files-only')
        cm = {f['Path']: f['Size'] for f in json.loads(out or '[]')} if not c else {}
        miss = [f['Path'] for f in fs if cm.get(f['Path']) != f['Size']]
        if c or miss: print('SKIP %s: copy check failed (%s missing or different of %d)' % (p, 'all' if c else len(miss), len(fs))); continue
        print('   copy OK: %d files, same names and sizes, in %s' % (len(fs), extra['copy'].split(':')[0]))
    for f in fs: print('   will delete: %s %.1f MB' % (f['Path'], f['Size'] / 1e6))
    kept = 'no video final needed'
    if fin != '-':
        if fin == p or fin.startswith(p + '/'): print('SKIP %s: final is inside it' % p); continue
        c, out, err = rc('lsjson', 'gd:' + fin, '-R', '--files-only')
        vids = [f for f in json.loads(out or '[]') if f['Name'].lower().endswith('.mp4') and f['Size'] > 5e6] if not c else []
        vids = [v for v in vids if '.tmp/' not in v['Path']]
        if not vids: print('SKIP %s: final not found at %s' % (p, fin)); continue
        v = max(vids, key=lambda v: v['Size']); kept = 'final kept: %s/%s %.0f MB' % (fin, v['Path'], v['Size'] / 1e6)
    if inc:
        args = ['delete', 'gd:' + p, '--drive-use-trash=false', '-q']
        for pat in inc: args += ['--include', pat]
        c, out, err = rc(*args)
    else:
        c, out, err = rc('purge', 'gd:' + p, '--drive-use-trash=false', '-q')
    print(('DELETED %s (%.0f MB, %d files); %s' % (p, size, len(fs), kept)) if not c else ('FAIL %s: %s' % (p, err.strip()[-150:])))
