"""Contact sheets of the job's own clips: gb_sheets.py SRC_DIR OUT_DIR STEP [name filter]. Every cell carries the time in the ORIGINAL video (start second is in the file name)."""
import sys, glob, os, subprocess, re
S, O, ST = sys.argv[1], sys.argv[2], float(sys.argv[3]); F = sys.argv[4] if len(sys.argv) > 4 else ''; os.makedirs(O, exist_ok=True)
def one(f):
    b = os.path.basename(f)[:-4]; t0 = int(re.search(r'_(\d+)$', b)[1]); q = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate:format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()
    print(b, q, round(os.path.getsize(f) / 1e6, 1), 'MB', flush=True)
    dt = f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='%{{eif\\:trunc((t+{t0})/60)\\:d}}\\:%{{eif\\:mod(trunc(t+{t0})\\,60)\\:d\\:2}}':x=8:y=8:fontsize=30:fontcolor=yellow:box=1:boxcolor=black@.7"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-an', '-vf', f'fps=1/{ST},scale=400:224:force_original_aspect_ratio=decrease,pad=400:224:(ow-iw)/2:(oh-ih)/2,{dt},tile=6x7', '-fps_mode', 'passthrough', '-q:v', '6', f'{O}/{b}_%d.jpg'])
from concurrent.futures import ThreadPoolExecutor
fs = [f for f in sorted(glob.glob(S + '/*.mp4')) if F in f]; list(ThreadPoolExecutor(4).map(one, fs)); print(len(fs), 'clips', len(os.listdir(O)), 'sheets')
