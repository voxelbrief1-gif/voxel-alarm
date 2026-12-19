# Send the day package to Kaggle (private dataset + private GPU kernel), wait, bring the results back.
# Usage: python kaggle_go.py <pkg dir> <stage> <out dir>   (needs KAGGLE_USERNAME + ~/.kaggle/access_token)
# Exit 1 = Kaggle could not do it (busy, quota, error) -> the workflow builds on the GitHub runner instead.
import os, sys, json, subprocess, shutil, time
PKG, STAGE, OUT = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3])
U = os.environ['KAGGLE_USERNAME'].strip().lower(); DS = U + '/vb-day-input'; KN = U + '/vb-day-build'
HERE = os.path.dirname(os.path.abspath(__file__))


def k(*a, check=True, quiet=False):
    r = subprocess.run(['kaggle'] + list(a), capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip()
    if not quiet: print('kaggle %s -> %s' % (a[0] + ' ' + a[1], out.splitlines()[-1][:200] if out else r.returncode), flush=True)
    if check and r.returncode: raise SystemExit('VB: Kaggle step failed (%s): %s' % (' '.join(a[:2]), out[-300:]))
    return out


# 1 dataset = the package + this code (private; versioned each run)
up = os.path.join(os.path.dirname(PKG), 'kup'); shutil.rmtree(up, ignore_errors=True); os.makedirs(up)
subprocess.run(['tar', 'cf', os.path.join(up, 'pkg.tar'), '-C', PKG, '.'], check=True)    # one tar: keeps file times + paths
subprocess.run(['tar', 'cf', os.path.join(up, 'code.tar'), '-C', HERE, '.'], check=True)
json.dump({'title': 'vb-day-input', 'id': DS, 'licenses': [{'name': 'other'}]}, open(os.path.join(up, 'dataset-metadata.json'), 'w'))
print('package %.2f GB' % (os.path.getsize(os.path.join(up, 'pkg.tar')) / 1e9), flush=True)
st = k('datasets', 'status', DS, check=False, quiet=True)
if 'ready' in st.lower() or 'pending' in st.lower():
    k('datasets', 'version', '-p', up, '-m', 'day package %s' % time.strftime('%Y-%m-%d %H:%M'), '-q')
else:
    k('datasets', 'create', '-p', up, '-q')
for i in range(90):   # the new version must be ready before the kernel starts
    st = k('datasets', 'status', DS, check=False, quiet=True)
    if 'ready' in st.lower(): break
    time.sleep(20)
else:
    raise SystemExit('VB: dataset never became ready')

# 2 kernel: unpack, run the notebook through run_day.py, results in /kaggle/working/vbout
kd = os.path.join(os.path.dirname(PKG), 'kkern'); shutil.rmtree(kd, ignore_errors=True); os.makedirs(kd)
open(os.path.join(kd, 'vb_day_build.py'), 'w').write(r'''
import os, glob, subprocess, sys
src = (glob.glob('/kaggle/input/**/pkg.tar', recursive=True) or [''])[0]
if not src: raise SystemExit('VB: package not found in /kaggle/input')
d = os.path.dirname(src); os.makedirs('/kaggle/tmp/pkg', exist_ok=True); os.makedirs('/kaggle/tmp/code', exist_ok=True)
subprocess.run(['tar', 'xf', src, '-C', '/kaggle/tmp/pkg'], check=True)
subprocess.run(['tar', 'xf', os.path.join(d, 'code.tar'), '-C', '/kaggle/tmp/code'], check=True)
subprocess.run([sys.executable, '-m', 'pip', '-q', 'install', 'imageio-ffmpeg', 'opencv-python-headless'], check=False)
env = dict(os.environ, VB_STAGE=%r, VB_MACHINE='kaggle', VB_OUTDIR='/kaggle/working/vbout')
r = subprocess.run([sys.executable, '/kaggle/tmp/code/run_day.py', '/kaggle/tmp/pkg'], env=env)
print('run_day exit', r.returncode)
''' % STAGE)
json.dump({'id': KN, 'title': 'vb-day-build', 'code_file': 'vb_day_build.py', 'language': 'python', 'kernel_type': 'script',
           'is_private': True, 'enable_gpu': True, 'enable_internet': True, 'dataset_sources': [DS],
           'competition_sources': [], 'kernel_sources': [], 'model_sources': []}, open(os.path.join(kd, 'kernel-metadata.json'), 'w'))
out = k('kernels', 'push', '-p', kd, '--accelerator', 'NvidiaTeslaT4', check=False)
if 'error' in out.lower() or 'quota' in out.lower():
    raise SystemExit('VB: Kaggle would not start the kernel: ' + out[-300:])

# 3 wait (max ~5 h), then fetch /kaggle/working
t0 = time.time(); last = ''
while time.time() - t0 < 5 * 3600:
    st = k('kernels', 'status', KN, check=False, quiet=True).splitlines()[-1] if True else ''
    if st != last: print(time.strftime('%H:%M'), st, flush=True); last = st
    if 'COMPLETE' in st.upper(): break
    if any(x in st.upper() for x in ('ERROR', 'CANCEL')): break
    time.sleep(60)
os.makedirs(OUT, exist_ok=True)
k('kernels', 'output', KN, '-p', OUT, check=False)
s = os.path.join(OUT, 'vbout', 'status.txt')
if not os.path.exists(s):
    log = sorted(f for f in os.listdir(OUT) if f.endswith('.log'))
    print('VB: Kaggle run gave no status (last state %s)' % last)
    raise SystemExit(1)
print('VB KAGGLE STATUS:', open(s).read().strip())
