# VoxelBrief Dec 19: can both Kaggle T4 GPUs encode at once? (ffmpeg h264_nvenc -gpu 0 / -gpu 1, 4 jobs together)
import os, subprocess, shutil, glob, time, json, sys
W = '/kaggle/working' if os.path.exists('/kaggle/working') else '.'
R = {}
def sh(c, t=900): return subprocess.run(c, shell=isinstance(c, str), capture_output=True, text=True, timeout=t)
R['gpus'] = sh('nvidia-smi -L').stdout.strip().splitlines()
ff = None
for c in [shutil.which('ffmpeg')]:
    if c and sh([c, '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=640x360', '-t', '1', '-c:v', 'h264_nvenc', '-f', 'null', '-']).returncode == 0: ff = c
if not ff:
    sh('cd /tmp && curl -sSL -o ff.tar.xz https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-linux64-gpl.tar.xz && tar xf ff.tar.xz')
    ff = (glob.glob('/tmp/ffmpeg-master-*/bin/ffmpeg') or [None])[0]
R['ffmpeg'] = ff
def enc(g, i):
    t = time.time()
    r = sh([ff, '-y', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=1920x1080:rate=30', '-t', '20', '-vf', 'gblur=sigma=2',
            '-c:v', 'h264_nvenc', '-gpu', str(g), '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-spatial-aq', '1', '-temporal-aq', '1',
            '-profile:v', 'high', '-g', '60', '-pix_fmt', 'yuv420p', '/tmp/o%d_%d.mp4' % (g, i)])
    return dict(gpu=g, s=round(time.time() - t, 1), rc=r.returncode, err=r.stderr[-200:])
from concurrent.futures import ThreadPoolExecutor
t = time.time()
with ThreadPoolExecutor(4) as ex: R['jobs'] = list(ex.map(lambda k: enc(k % 2, k), range(4)))
R['wall_s'] = round(time.time() - t, 1)
t = time.time(); R['one_job_alone'] = enc(0, 9); 
txt = 'VB NVENC2 ' + json.dumps(R)
open(os.path.join(W, 'summary.txt'), 'w').write(txt + '\n'); print(txt)
