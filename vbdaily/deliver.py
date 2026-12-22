#!/usr/bin/env python3
"""Daily runner, after the build: shorts_out.zip -> Drive layout (Dec 21, user: no 137 single copies).
  python deliver.py <shorts_out.zip> <summary.txt or -> <out dir>
<out dir>/drive/<out_folder>/...  FINAL videos, thumbnails/covers, .srt, upload packs, state/*.done, top reports: single files
<out dir>/drive/<out_folder>/kaggle_out_cache.zip  everything else (masks, scan files, logs) as ONE file
<out dir>/drive/VB_mask_pool.zip                   clip-check pool (all days)
<out dir>/status.txt                              one line: SET READY / PARTIAL / FAILED"""
import sys, os, zipfile, shutil, json
z, summ, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True); X = OUT + '/x'
if not os.path.exists(z):
    open(OUT + '/status.txt', 'w').write('FAILED: the build gave no output zip\n'); sys.exit(0)
with zipfile.ZipFile(z) as zf: zf.extractall(X)
of = os.environ.get('VB_OUT_FOLDER') or 'VB_daily_OUT'
D = OUT + '/drive/' + of; os.makedirs(D, exist_ok=True); rest = []; single = 0
for root, _, fs in os.walk(X + '/out'):
    for f in fs:
        rel = os.path.relpath(os.path.join(root, f), X + '/out')
        if '/FINAL/' in '/' + rel or f.endswith('.done') or (os.sep not in rel and f.endswith('.txt')):
            d = D + '/' + rel; os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(os.path.join(root, f), d); single += 1
        else: rest.append(rel)
if rest:
    with zipfile.ZipFile(D + '/kaggle_out_cache.zip', 'w', zipfile.ZIP_STORED) as zc:
        for rel in rest: zc.write(X + '/out/' + rel, rel)
import glob as _g   # Dec 22: keep the voice (26 min on CPU) so a rerun of the same day never makes it again
for vz in _g.glob(X + '/voice_out/vo_colab_*.zip'):
    os.makedirs(D + '/voice_cache', exist_ok=True); shutil.copyfile(vz, D + '/voice_cache/' + os.path.basename(vz))
if os.path.exists(X + '/VB_mask_pool.zip'): shutil.copyfile(X + '/VB_mask_pool.zip', OUT + '/drive/VB_mask_pool.zip')
txt = open(summ).read() if summ != '-' and os.path.exists(summ) else ''
ok = [l for l in txt.splitlines() if ': OK' in l]; bad = [l.strip() for l in txt.splitlines() if ('STOP' in l or 'FAIL' in l)]
n = len([l for l in txt.splitlines() if l.startswith('  ') and ':' in l and l.strip().split(':')[0] in ('s1', 's2', 'long')])
st = 'SET READY' if ok and not bad else ('PARTIAL' if ok else 'FAILED')
open(OUT + '/status.txt', 'w').write('%s: %d video(s) OK, %d single files + 1 zip to Drive%s\n' % (st, len(ok), single, (' | ' + ' | '.join(bad))[:600] if bad else ''))
print(open(OUT + '/status.txt').read().strip())
