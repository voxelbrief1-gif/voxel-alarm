# Sends a folder (job.json + *.opus + moss_src.tar) to a private Kaggle GPU run and brings ears.json back. python kg_go.py IN OUT [name]
import os, sys, json, subprocess, shutil, time
I, O = map(os.path.abspath, sys.argv[1:3]); S = sys.argv[3] if len(sys.argv) > 3 else 'vb-listen'; U = os.environ['KAGGLE_USERNAME'].strip().lower(); DS, KN = U + '/' + S + '-in', U + '/' + S; H = os.path.dirname(os.path.abspath(__file__)); T0 = time.time()
def k(*a): r = subprocess.run(['kaggle', *a], capture_output=True, text=True); return (r.stdout + r.stderr).strip()
def say(*a): print('[%4d]' % (time.time() - T0), *a, flush=True)
subprocess.run(['tar', 'cf', I + '/moss_src.tar', '-C', H, 'moss_src'], check=True); json.dump({'title': S + '-in', 'id': DS, 'licenses': [{'name': 'other'}]}, open(I + '/dataset-metadata.json', 'w'))
st = k('datasets', 'status', DS).lower(); say('dataset', (k('datasets', 'version', '-p', I, '-m', time.strftime('%m-%d %H:%M'), '-q') if 'ready' in st or 'pending' in st else k('datasets', 'create', '-p', I, '-q')).replace(U, 'me')[-120:]); time.sleep(15)
for _ in range(40):
    if 'ready' in k('datasets', 'status', DS).lower(): break
    time.sleep(8)
d = '/tmp/kk'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); shutil.copy(H + '/kg_ears.py', d)
json.dump({'id': KN, 'title': S, 'code_file': 'kg_ears.py', 'language': 'python', 'kernel_type': 'script', 'is_private': True, 'enable_gpu': True, 'enable_internet': True, 'dataset_sources': [DS], 'competition_sources': [], 'kernel_sources': [], 'model_sources': []}, open(d + '/kernel-metadata.json', 'w'))
say(k('kernels', 'push', '-p', d, '--accelerator', 'NvidiaTeslaT4').replace(U, 'me')[-200:]); last = ''; time.sleep(20)
while time.time() - T0 < 100 * 60:
    st = k('kernels', 'status', KN).splitlines()[-1].replace(U, 'me')
    if st != last: say(st); last = st
    if any(x in st.upper() for x in ('COMPLETE', 'ERROR', 'CANCEL')): break
    time.sleep(20)
os.makedirs(O, exist_ok=True); k('kernels', 'output', KN, '-p', O, '-o')
if not os.path.exists(O + '/ears.json'):
    for f in os.listdir(O):
        if f.endswith('.log'): print(open(O + '/' + f).read()[-3000:].replace(U, 'me'))
    sys.exit('no ears.json')
