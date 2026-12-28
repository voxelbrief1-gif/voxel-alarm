# Read-only count / watch of clip pieces (<name>_<id>_NNN.mp4) in one Drive folder; "sheets" also makes one contact sheet per clip.
import os, re, subprocess, time, collections, json, glob
E = os.environ; FOLDER = E['FOLDER']; MODE = E['MODE']; WANT = int(E.get('WANT') or 0)
NAMES = [n for n in E.get('NAMES', '').replace(',', ' ').split() if n]; UNTIL = E.get('UNTIL') or ''
def ls():
    g = collections.defaultdict(list)
    for fo in FOLDER.replace(',', ' ').split():   # several folders are counted together; clip names only (public log)
        r = subprocess.run(['rclone', 'lsf', 'gd:', '--drive-root-folder-id', fo, '--files-only', '--include', '*_[0-9][0-9][0-9].mp4', '--format', 'ps', '--separator', '|'], capture_output=True, text=True)
        if r.returncode: print('LIST ERROR', r.stderr[-200:]); continue
        for l in r.stdout.splitlines():
            q, z = l.rsplit('|', 1); m = re.match(r'(.+)_(\d{3})\.mp4$', q)
            if m and (not NAMES or m[1] in NAMES): g[m[1]].append((int(m[2]), int(z), q))
        if NAMES: print(f"  in folder {fo[:6]}..: {sum(1 for l in r.stdout.splitlines() if any(l.startswith(x) for x in NAMES))}") if MODE != 'watch' else None
    return g
def pick(g): return {k: v for k, v in g.items() if not NAMES or k in NAMES}
def show(g):
    n = b = 0
    for k in sorted(g):
        ix = [i for i, _, _ in g[k]]; miss = sorted(set(range(max(ix) + 1)) - set(ix)); dup = [i for i, c in collections.Counter(ix).items() if c > 1]
        sz = sum(s for _, s, _ in g[k]); n += len(ix); b += sz
        print(f"  {k}: {len(ix)} files, last {max(ix):03d}, {sz/1048576:.1f} MB, biggest {max(s for _, s, _ in g[k])/1048576:.1f}, missing {miss or '-'}, double {sorted(dup) or '-'}, empty {sum(s == 0 for _, s, _ in g[k])}")
    for x in NAMES:
        if x not in g: print('  ' + x + ': NOT THERE')
    print(f"TOTAL {n} files, {b/1048576:.1f} MB, want {WANT or '-'}", flush=True); return n
if MODE == 'count': show(pick(ls() or {}))
if MODE == 'watch':
    last = -1; since = time.time()
    while True:
        g = pick(ls() or {}); n = sum(len({i for i, _, _ in v}) for v in g.values()); now = time.strftime('%H:%M:%S', time.gmtime())
        if n != last: print(now, n, 'files', flush=True); last = n; since = time.time()
        why = 'COMPLETE' if n >= WANT else 'DEADLINE' if UNTIL and now >= UNTIL else 'STALLED 5 min' if n and time.time() - since > 300 else ''
        if why: print(now, why); show(g); break
        time.sleep(15)
if MODE == 'sheets':
    os.makedirs('look', exist_ok=True)
    for k, v in sorted(pick(ls() or {}).items()):
        d = 'c/' + k; os.makedirs(d, exist_ok=True)
        [subprocess.run(['rclone', 'copy', 'gd:', d, '--drive-root-folder-id', fo, '--max-depth', '1', '--include', k + '_*.mp4', '--transfers', '8', '-q']) for fo in FOLDER.replace(',', ' ').split()]
        fr = f'{d}/fr'; os.makedirs(fr); rows = []; bad = []; t = 0; step = float(E.get('STEP') or 5); nxt = 0
        for f in sorted(glob.glob(d + '/*.mp4')):
            p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,width,height,avg_frame_rate:format=duration', '-of', 'json', f], capture_output=True, text=True)
            try: j = json.loads(p.stdout); s = j['streams'][0]; du = float(j['format']['duration'])
            except Exception: bad.append(f[-7:-4]); continue
            a, b = map(int, s['avg_frame_rate'].split('/')); rows.append((s['codec_name'], s['width'], s['height'], round(a / b) if b else 0)); no = f[-7:-4]
            while nxt < t + du:
                o = f'{fr}/{int(nxt*10):06d}.jpg'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, nxt - t):.2f}', '-i', f, '-frames:v', '1', '-vf', f"scale={E.get('WIDTH') or 400}:-2,drawtext=text='{no}':x=6:y=6:fontsize=26:fontcolor=yellow:box=1:boxcolor=black", '-q:v', '3', o]); nxt += step
            t += du
        print(k, f'{t:.0f} s', collections.Counter(rows).most_common(3), 'unreadable', bad or '-', flush=True)
        subprocess.run(f"ffmpeg -v error -y -pattern_type glob -i '{fr}/*.jpg' -vf tile={E.get('GRID') or '6x7'} -q:v 4 look/{k}_%d.jpg", shell=True)
    subprocess.run(['ls', '-la', 'look']); subprocess.run(['rclone', 'copy', 'look', 'gdsafe:PX_clips/' + E['DEST'], '-q']); print('sheets uploaded')
