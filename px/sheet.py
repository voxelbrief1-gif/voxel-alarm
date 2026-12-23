# Contact sheets with timestamps. Usage: sheet.py IN_GLOB OUTDIR STEP [COLS]
import glob, os, subprocess, sys, shutil, tempfile
fs, out, step = sorted(glob.glob(sys.argv[1], recursive=True)), sys.argv[2], float(sys.argv[3]); cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
os.makedirs(out, exist_ok=True)
for f in fs:
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
    t = tempfile.mkdtemp(); n = max(1, int(d / step))
    for k in range(n):
        s = k * step + 0.05
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.2f}', '-i', f, '-frames:v', '1', '-vf',
            f"scale=320:-2,drawtext=text='{s:.1f}':x=4:y=4:fontsize=20:fontcolor=yellow:box=1:boxcolor=black", f'{t}/{k:03d}.jpg'])
    o = os.path.join(out, os.path.basename(f)[:-4] + '.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{t}/%03d.jpg', '-vf', f'tile={cols}x{(n + cols - 1) // cols}', '-frames:v', '1', '-q:v', '5', o])
    shutil.rmtree(t); print('SHEET', o, round(d, 1), 's')
