#!/usr/bin/env python3
"""Daily Drive auto-clean (Dec 22, user: "jo nahi chahiye delete kar do, clips wapas download ho sakti hain").
Permanently deletes ONLY rebuildable build leftovers, by the date in the folder name (else folder time):
  >2 days: VB_clips_* folders; clips_cache/ state/ before_patch/ qc/ and kaggle_out_cache.zip inside VB_*_OUT;
           old-style work folders VB_<date>... without _OUT and without any FINAL inside
  >3 days: VB_daily/<date>/kit.tar* parts
  >7 days: video files (mp4/mov/mkv/zip) inside VB_*_OUT (packs, .srt, thumbnails, reports stay)
Never touches: VB_daily (except kit parts), VB_KIT, VB_analytics, VB_voice*, VB_mask_pool.zip, music, SFX, non-VB folders,
"ALL FINAL" folders, anything dated today or later. Writes what it did to stdout (goes to the private Drive report)."""
import json, re, subprocess, sys, datetime as dt
DRY = '--dry' in sys.argv
today = dt.datetime.utcnow().date()
def rc(*a, check=False):
    r = subprocess.run(['rclone', *a], capture_output=True, text=True); return r.stdout if r.returncode == 0 or not check else None
def age(name, mod):
    m = re.search(r'(20\d\d-\d\d-\d\d)', name)
    d = dt.date.fromisoformat(m.group(1)) if m else dt.date.fromisoformat(mod[:10])
    return (today - d).days
def kill(path, why, extra=()):
    print(('DRY ' if DRY else '') + 'DELETE %s  (%s)' % (path, why))
    if DRY: return
    cmd = ['rclone', 'deletefile', 'gd:' + path] if extra == 'file' else (['rclone', 'delete', 'gd:' + path, *extra] if extra else ['rclone', 'purge', 'gd:' + path])
    r = subprocess.run(cmd + ['--drive-use-trash=false', '-q'], capture_output=True, text=True)
    if r.returncode: print('  FAIL', r.stderr.strip()[-200:])
KEEP = re.compile(r'^(VB_daily|VB_KIT|VB_analytics|VB_voice.*|.*ALL FINAL.*)$', re.I)
top = json.loads(rc('lsjson', 'gd:', '--max-depth', '1', '--dirs-only') or '[]')
for d in top:
    n, a = d['Name'], age(d['Name'], d['ModTime'])
    if not n.startswith('VB_') or KEEP.match(n) or a < 1: continue
    if n.startswith('VB_clips_'):
        if a > 2: kill(n, 'clip folder, %d days' % a)
        continue
    if n.endswith('_OUT'):
        sub = json.loads(rc('lsjson', 'gd:' + n, '--max-depth', '1') or '[]')
        for s in sub:
            if a > 2 and s['IsDir'] and s['Name'] in ('clips_cache', 'state', 'before_patch', 'qc'): kill(n + '/' + s['Name'], 'build cache, %d days' % a)
            if a > 2 and not s['IsDir'] and s['Name'] == 'kaggle_out_cache.zip': kill(n + '/' + s['Name'], 'cache zip, %d days' % a, extra='file')
        if a > 7:
            print('videos >7 days in', n); kill(n, 'final video files, %d days' % a, extra=('--include', '*.{mp4,mov,mkv,zip}'))
        continue
    if re.match(r'^VB_.*20\d\d-\d\d-\d\d', n) and a > 2:
        hasfinal = any(re.search(r'(^|/)FINAL/$', l) for l in (rc('lsf', 'gd:' + n, '-R', '--dirs-only') or '').splitlines())
        if not hasfinal: kill(n, 'work folder, %d days' % a)
for d in json.loads(rc('lsjson', 'gd:VB_daily', '--max-depth', '1', '--dirs-only') or '[]'):
    if re.match(r'^20\d\d-\d\d-\d\d$', d['Name']) and age(d['Name'], d['ModTime']) > 3:
        kill('VB_daily/' + d['Name'], 'kit parts', extra=('--include', 'kit.tar*'))
