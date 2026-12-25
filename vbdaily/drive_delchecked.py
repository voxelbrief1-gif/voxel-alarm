#!/usr/bin/env python3
"""Checked permanent delete (Dec 25). jobs/drive_delete.txt lines: path|expected_MB|expected_files|final_path
Deletes a path only if: size within 5% (or 3 MB) of expected, same file count, no file changed today (UTC),
and final_path holds an .mp4 over 5 MB. Otherwise SKIP with the reason."""
import json, subprocess, datetime as dt
today = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')
def rc(*a):
    r = subprocess.run(['rclone', *a], capture_output=True, text=True); return r.returncode, r.stdout, r.stderr
for line in open('jobs/drive_delete.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    p, mb, n, fin = [x.strip() for x in line.split('|')]
    if '..' in p or p.startswith('/') or not p: print('SKIP bad path', p); continue
    c, out, err = rc('lsjson', 'gd:' + p, '-R', '--files-only')
    if c: print('SKIP %s: not found (%s)' % (p, err.strip()[-120:])); continue
    fs = json.loads(out or '[]'); size = sum(f['Size'] for f in fs) / 1e6; newest = max([f['ModTime'][:10] for f in fs] or ['-'])
    if abs(size - float(mb)) > max(3, 0.05 * float(mb)) or len(fs) != int(n):
        print('SKIP %s: now %.0f MB %d files, reported %s MB %s files' % (p, size, len(fs), mb, n)); continue
    if newest >= today: print('SKIP %s: a file changed today (%s), may be in use' % (p, newest)); continue
    c, out, err = rc('lsjson', 'gd:' + fin, '-R', '--files-only')
    vids = [f for f in json.loads(out or '[]') if f['Name'].lower().endswith('.mp4') and f['Size'] > 5e6] if not c else []
    if not vids: print('SKIP %s: final not found at %s' % (p, fin)); continue
    c, out, err = rc('purge', 'gd:' + p, '--drive-use-trash=false', '-q')
    print(('DELETED %s (%.0f MB, %d files); final kept: %s/%s %.0f MB' % (p, size, len(fs), fin, vids[0]['Path'], vids[0]['Size']/1e6)) if not c else ('FAIL %s: %s' % (p, err.strip()[-150:])))
