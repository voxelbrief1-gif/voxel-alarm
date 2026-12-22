#!/usr/bin/env python3
"""Daily runner, 2nd GPU lane: ONE Kaggle job (2x T4) when Modal is not set up or failed (Dec 21). No re-push loop.
  python kg_lane.py <kit dir> <day> <clip datasets comma> <only> <out dir>
Needs KAGGLE_USERNAME + KAGGLE_API_TOKEN in the environment. Writes <out>/shorts_out.zip + kaggle_summary.txt."""
import sys, os, json, re, time, subprocess, tarfile, shutil
KIT, DAY, CLIPS, ONLY, OUT = sys.argv[1:6]
U = os.environ['KAGGLE_USERNAME']; os.makedirs(OUT, exist_ok=True)
def kg(*a, check=True):
    r = subprocess.run(['kaggle'] + list(a), capture_output=True, text=True)
    if check and r.returncode: raise SystemExit('KAGGLE STOP: %s: %s' % (a[0:2], (r.stdout + r.stderr)[-300:]))
    return r.stdout
slug = '%s/vb-daily-%s' % (U, re.sub(r'[^a-z0-9-]', '-', DAY))
st0 = kg('kernels', 'status', slug, check=False).upper()
JOIN = 'RUNNING' in st0 or 'QUEUED' in st0          # a rerun joins the job still running, never pushes a second one
if JOIN:
    print('Kaggle job already running, waiting for it:', slug, flush=True)
else:
    run = time.strftime('%m%d-%H%M%S'); ds = ('vb-daily-%s-%s' % (DAY, run)).lower()[:50]
    B = '/tmp/kg_ds'; shutil.rmtree(B, ignore_errors=True); os.makedirs(B)
    with tarfile.open(B + '/bundle.tar', 'w') as tf:
        for n in os.listdir(KIT):
            if n != 'split.json': tf.add(os.path.join(KIT, n), arcname=n)
    shutil.copyfile(KIT + '/split.json', B + '/split.json')
    json.dump({'title': ds, 'id': '%s/%s' % (U, ds), 'licenses': [{'name': 'other'}], 'isPrivate': True}, open(B + '/dataset-metadata.json', 'w'))
    kg('datasets', 'create', '-p', B, '-q', '-r', 'skip'); print('kit dataset', ds, flush=True)
    for _ in range(30):                                   # wait until the new dataset is ready (Kaggle processes it)
        if 'ready' in kg('datasets', 'status', '%s/%s' % (U, ds), check=False).lower(): break
        time.sleep(20)
    K = '/tmp/kg_kernel'; shutil.rmtree(K, ignore_errors=True); os.makedirs(K)
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kaggle_shorts_runner.py')).read()
    if ONLY: src = "import os; os.environ['VB_KG_ONLY'] = %r\n" % ONLY + src
    open(K + '/run.py', 'w').write(src)
    json.dump({'id': slug, 'title': slug.split('/')[1], 'code_file': 'run.py', 'language': 'python', 'kernel_type': 'script',
               'is_private': True, 'enable_gpu': True, 'enable_internet': True,
               'dataset_sources': ['%s/%s' % (U, ds)] + [c.strip() for c in CLIPS.split(',') if c.strip()]}, open(K + '/kernel-metadata.json', 'w'))
    kg('kernels', 'push', '-p', K); print('ONE Kaggle job pushed:', slug, flush=True)
t0 = time.time(); st = ''
while time.time() - t0 < int(os.environ.get('VB_KG_WAIT_MIN', '290')) * 60:                    # one job, status read once a minute, never pushed again
    st = kg('kernels', 'status', slug, check=False).strip()
    if any(k in st.upper() for k in ('COMPLETE', 'ERROR', 'CANCEL')): break
    if 'QUEUED' in st.upper() and time.time() - t0 > int(os.environ.get('VB_KG_QUEUE_MIN', '25')) * 60:
        print('Kaggle never gave a GPU (still QUEUED), moving on to the CPU lane', flush=True); break   # Dec 22: sat QUEUED 170 min
    time.sleep(60)
kg('kernels', 'output', slug, '-p', OUT, check=False)
print('Kaggle job ended: %s (%.0f min)' % (st.split()[-1] if st else '?', (time.time() - t0) / 60))
