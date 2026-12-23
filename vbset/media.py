# VoxelBrief media helper (runs on a GitHub runner). Reads a small JSON job from the private Drive, writes files back there.
# media.py sheet  WORK  : contact sheets (one tile every STEP s, time stamped) of every video in WORK/in
# media.py cut    WORK  : job.json {"cuts":[{"src","ss","dur","name","h"?}]} -> H.264 pieces without audio
# media.py fetch  WORK  : job.json {"files":[{"name","url"}]} -> downloads public-domain / CC files by direct link, plus sheets
# media.py commons WORK : QUERIES env (one per ';') -> Wikimedia Commons API search: file name, licence, author, size, direct link (log)
import json, os, re, subprocess, sys, glob, urllib.request
MODE, W = sys.argv[1], os.path.abspath(sys.argv[2]); IN, OUT = f'{W}/in', f'{W}/out'
os.makedirs(IN, exist_ok=True); os.makedirs(OUT, exist_ok=True)
J = json.load(open(f'{W}/job.json')) if os.path.exists(f'{W}/job.json') else {}
UA = {'User-Agent': 'voxel-alarm-media-fetch/1.0 (python urllib)'}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def sh(*a): return subprocess.run(list(a), capture_output=True, text=True)
def probe(p):
    r = sh('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,width,height,avg_frame_rate:format=duration', '-of', 'json', p)
    d = json.loads(r.stdout or '{}'); s = (d.get('streams') or [{}])[0]
    return s.get('codec_name'), s.get('width'), s.get('height'), s.get('avg_frame_rate'), float(d.get('format', {}).get('duration', 0) or 0)

def sheet(p, step, cols=6, tw=426):
    n = os.path.splitext(os.path.basename(p))[0]; c, w, h, fr, d = probe(p)
    print(n, c, w, h, fr, round(d, 1), flush=True)
    per = cols * 6 * step; k = 0
    while k * per < max(d, 0.1):
        vf = (f"fps=1/{step},scale={tw}:-2,drawtext=fontfile={FONT}:text='{n[:14]} %{{pts\\:hms\\:{k*per}}}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.7,"
              f"tile={cols}x6:padding=3")
        r = sh('ffmpeg', '-v', 'error', '-y', '-ss', str(k * per), '-t', str(per), '-i', p, '-vf', vf, '-frames:v', '1', '-q:v', '5', f'{OUT}/sheet_{n}_{k}.jpg')
        if r.returncode: print(r.stderr[-300:])
        k += 1

def get(url, dst):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(dst, 'wb') as f:
        while (b := r.read(1 << 20)): f.write(b)

if MODE == 'sheet':
    for p in sorted(glob.glob(f'{IN}/*.mp4') + glob.glob(f'{IN}/*.webm') + glob.glob(f'{IN}/*.mkv')): sheet(p, float(J.get('step', 2)))
elif MODE == 'cut':
    for c in J['cuts']:
        src = next(iter(glob.glob(f"{IN}/{glob.escape(c['src'])}*")), None)
        if not src: print('MISSING', c['src']); continue
        vf = ['-vf', f"scale=-2:{c['h']}"] if c.get('h') else []
        r = sh('ffmpeg', '-v', 'error', '-y', '-ss', str(c['ss']), '-i', src, '-t', str(c['dur']), '-an', *vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', str(c.get('crf', 17)),
               '-maxrate', '20M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', f"{OUT}/{c['name']}.mp4")
        print(c['name'], r.returncode, os.path.getsize(f"{OUT}/{c['name']}.mp4") if r.returncode == 0 else r.stderr[-300:], flush=True)
elif MODE == 'fetch':
    for f in J['files']:
        dst = f"{OUT}/{f['name']}"
        try:
            get(f['url'], dst); print('OK', f['name'], os.path.getsize(dst), flush=True)
            if dst.endswith('.mp4'): sheet(dst, float(J.get('step', 2)))
        except Exception as e: print('FAIL', f['name'], repr(e)[:200], flush=True)
elif MODE == 'commons':
    import urllib.parse, html
    for q in [x.strip() for x in os.environ.get('QUERIES', '').split(';') if x.strip()]:
        p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6, 'gsrsearch': q, 'gsrlimit': 8, 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata'}
        d = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p), headers=UA), timeout=60))
        print('==', q)
        for g in sorted((d.get('query') or {}).get('pages', {}).values(), key=lambda g: g.get('index', 0)):
            i = g['imageinfo'][0]; m = i.get('extmetadata', {}); t = lambda k: html.unescape(re.sub('<[^>]+>', '', m.get(k, {}).get('value', '')))[:60].strip()
            print(f"  {g['title'][5:]} | {t('LicenseShortName')} | {t('Artist')} | {i['width']}x{i['height']} | {i['url']}", flush=True)
