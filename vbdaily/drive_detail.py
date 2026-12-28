"""Read-only detail list. jobs/drive_detail.txt lines:
  all                -> every top-level folder, its subfolders (size/count/date)
  tree|<path>        -> subfolders + 40 biggest files of <path>
  probe|<path>       -> each video file in <path> (<=600 MB): duration, size, resolution, md5 of first 2 MB
Writes to stdout (goes to the Drive report, never to the Actions log)."""
import json, subprocess, os, hashlib, sys
def rc(*a):
    return subprocess.run(['rclone', *a], capture_output=True, text=True).stdout
def lsj(p, *a):
    try: return json.loads(rc('lsjson', 'gd:' + p, *a) or '[]')
    except Exception: return []
def size(p):
    try: j = json.loads(rc('size', 'gd:' + p, '--json')); return j['bytes'], j['count']
    except Exception: return -1, -1
VID = ('.mp4', '.mov', '.mkv', '.webm', '.m4v')
for line in open('jobs/drive_detail.txt'):
    line = line.strip()
    if not line or line.startswith('#'): continue
    kind, _, p = line.partition('|')
    if kind == 'about':
        for r in rc('listremotes').split():
            try:
                j = json.loads(subprocess.run(['rclone', 'about', r, '--json'], capture_output=True, text=True).stdout)
                print('=== ABOUT %s free %.2f GiB used %.2f GiB trash %.2f GiB of %.0f' % (r, j.get('free', 0) / 2**30, j.get('used', 0) / 2**30, j.get('trashed', 0) / 2**30, j.get('total', 0) / 2**30))
            except Exception as e: print('=== ABOUT %s failed' % r)
        continue
    if kind == 'ids':
        import fnmatch
        path, _, inc = p.partition('|'); inc = [x for x in inc.split(',') if x]
        fs = lsj(path, '-R', '--files-only')
        if inc: fs = [f for f in fs if any(fnmatch.fnmatch(f['Name'], pat) for pat in inc)]
        h = hashlib.sha256(','.join(sorted(f.get('ID', '') for f in fs)).encode()).hexdigest()[:16]
        print('=== IDS %s|%s  %.1f MB %d files idsha=%s newest %s' % (path, ','.join(inc), sum(f['Size'] for f in fs) / 1e6, len(fs), h, max([f['ModTime'][:16] for f in fs] or ['-'])))
        exts = {}
        for f in fs: e = os.path.splitext(f['Name'])[1].lower(); exts[e] = exts.get(e, 0) + 1
        print('    kinds: ' + ' '.join('%s:%d' % kv for kv in sorted(exts.items(), key=lambda kv: -kv[1])))
        continue
    if kind == 'all':
        print('=== ALL top-level folders with subfolders')
        tops = sorted(lsj('', '--max-depth', '1', '--dirs-only'), key=lambda d: d['Name'])
        rows = []
        for t in tops:
            b, c = size(t['Name']); rows.append((b, c, t))
        for b, c, t in sorted(rows, key=lambda r: -r[0]):
            print('%8.0f MB %5d f  %s  %s/' % (b / 1e6, c, t['ModTime'][:10], t['Name']))
            if b > 50e6:
                subs = []
                for s in lsj(t['Name'], '--max-depth', '1', '--dirs-only'):
                    sb, sc = size(t['Name'] + '/' + s['Name']); subs.append((sb, sc, s))
                for sb, sc, s in sorted(subs, key=lambda r: -r[0]):
                    if sb > 10e6: print('     %7.0f MB %5d f  %s  %s/' % (sb / 1e6, sc, s['ModTime'][:10], s['Name']))
                for f in sorted(lsj(t['Name'], '--max-depth', '1', '--files-only'), key=lambda f: -f['Size'])[:6]:
                    if f['Size'] > 10e6: print('     %7.0f MB  file  %s  %s' % (f['Size'] / 1e6, f['ModTime'][:10], f['Name']))
        for f in sorted(lsj('', '--max-depth', '1', '--files-only'), key=lambda f: -f['Size']):
            if f['Size'] > 5e6: print('%8.0f MB  top file  %s  %s' % (f['Size'] / 1e6, f['ModTime'][:10], f['Name']))
    elif kind == 'tree':
        b, c = size(p); print('=== TREE %s  %.0f MB %d files' % (p, b / 1e6, c))
        subs = []
        for s in lsj(p, '--max-depth', '1', '--dirs-only'):
            sb, sc = size(p + '/' + s['Name']); subs.append((sb, sc, s))
        for sb, sc, s in sorted(subs, key=lambda r: -r[0]):
            print('   %7.0f MB %5d f  %s  %s/' % (sb / 1e6, sc, s['ModTime'][:16], s['Name']))
        for f in sorted(lsj(p, '-R', '--files-only'), key=lambda f: -f['Size'])[:40]:
            print('   %7.1f MB  %s  %s' % (f['Size'] / 1e6, f['ModTime'][:16], f['Path']))
    elif kind == 'md5':
        print('=== MD5 %s' % p)
        for l in sorted(rc('md5sum', 'gd:' + p).splitlines(), key=lambda x: x[33:]):
            print('   ' + l)
        for f in sorted(lsj(p, '-R', '--files-only'), key=lambda f: -f['Size'])[:12]:
            print('   %7.1f MB  %s  %s' % (f['Size'] / 1e6, f['ModTime'][:16], f['Path']))
    elif kind == 'probe':
        print('=== PROBE %s' % p)
        for f in sorted(lsj(p, '-R', '--files-only'), key=lambda f: -f['Size']):
            if not f['Path'].lower().endswith(VID) or f['Size'] > 600e6: continue
            subprocess.run(['rclone', 'copyto', 'gd:%s/%s' % (p, f['Path']), '/tmp/pv', '-q'])
            o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=width,height,codec_type',
                                '-of', 'json', '/tmp/pv'], capture_output=True, text=True).stdout
            try:
                j = json.loads(o); dur = float(j['format']['duration'])
                v = [s for s in j['streams'] if s.get('codec_type') == 'video'][0]; res = '%sx%s' % (v['width'], v['height'])
            except Exception: dur, res = -1, '?'
            h = hashlib.md5(open('/tmp/pv', 'rb').read()[-2_000_000:]).hexdigest()[:10] if os.path.exists('/tmp/pv') else '-'
            print('   %7.1f MB  %6.1fs  %-9s  tail-md5 %s  %s  %s' % (f['Size'] / 1e6, dur, res, h, f['ModTime'][:16], f['Path']))
            os.remove('/tmp/pv') if os.path.exists('/tmp/pv') else None
