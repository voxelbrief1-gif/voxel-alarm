# VoxelBrief early check (Dec 19 2026), runs in seconds BEFORE any clip is cut: which real file will every local clip use?
# The Dec 19 stop ("clips c40 and c71 are the same video") came 20+ min into the run: c71's own file was dropped by the
# local gate (vertical / under 720p / under 3 s / missing) and its LOCAL_FALLBACK was a whole file c40 already uses.
# Here every day file of the set is read, every local file is measured, and two clips that would end up on the same
# footage (same file, overlapping seconds) are reported with the reason.  Usage: python vbstage_a.py <work dir> <clips dir>...
import os, sys, re, json, glob, subprocess, shutil
FP = shutil.which('ffprobe') or 'ffprobe'


def info(p):
    r = subprocess.run([FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation:format=duration',
                        '-of', 'json', p], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout); s = j['streams'][0]; w, h = int(s['width']), int(s['height'])
        rot = next((abs(int(float(d.get('rotation', 0)))) for d in s.get('side_data_list', []) if 'rotation' in d), 0)
        if rot % 180 == 90: w, h = h, w
        return w, h, float(j['format']['duration'])
    except Exception:
        return 0, 0, 0.0


def secs(spec, dur):
    out = []
    for s in spec or []:
        m = re.match(r'\*?(\d+):(\d+)-(\d+):(\d+)', s)
        if m: out.append((int(m.group(1)) * 60 + int(m.group(2)), int(m.group(3)) * 60 + int(m.group(4))))
    return out or [(0.0, dur)]


def gate(w, h, d):
    if not w: return 'missing or unreadable'
    if h > w: return 'vertical %dx%d' % (w, h)
    if h < 720: return 'low resolution %dx%d' % (w, h)
    if d < 3: return 'under 3 s'
    return ''


def main(work, clipdirs):
    probs, notes, use, VID = [], [], {}, {}
    files = {}
    for d in clipdirs:
        for f in glob.glob(os.path.join(d, '*.mp4')): files.setdefault(os.path.basename(f), f)
    INF = {}
    def meas(fn):
        if fn not in INF: INF[fn] = info(files[fn]) if fn in files else (0, 0, 0.0)
        return INF[fn]
    for day in sorted(glob.glob(os.path.join(work, 'day_*.py'))):
        ns = {'os': os, 'W': work}
        try:
            exec(compile(open(day, encoding='utf-8').read(), day, 'exec'), ns)
        except Exception as e:
            probs.append('%s does not load: %s' % (os.path.basename(day), str(e)[:150])); continue
        SEC = ns.get('CLIP_SECTIONS', {}); FB = ns.get('LOCAL_FALLBACK', {})
        L = ns.get('LONG') or ns.get('SHORT') or []; used = set()   # clips THIS video shows (a repeat only matters inside one video)
        for ln in L:
            for v in ln[2]:
                if v[0] in ('clip', 'split'): used |= {x for x in v[1:3] if isinstance(x, str) and re.match(r'c\d+$', x)}
            used |= set(((ln[4] if len(ln) > 4 else {}).get('bgs') or {}).values())
        for v in (ns.get('STORY_CLIP') or {}).values(): used |= set(v)
        if ns.get('PREROLL'): used.add(ns['PREROLL'][0])
        VID[os.path.basename(day)] = used
        for cid, q, *_ in ns.get('NEW_CLIPS', []):
            if not str(q).startswith('local:') or cid in use: continue
            fn = q[6:]; w, h, d = meas(fn); why = gate(w, h, d)
            if not why:
                use[cid] = (fn, secs(SEC.get(cid), d), 'own file'); continue
            fb = (FB.get(cid) or ())
            ok = next((f for f in fb if not gate(*meas(f))), None)
            if ok:
                use[cid] = (ok, [(0.0, meas(ok)[2])], 'FALLBACK (own file %s: %s)' % (fn, why))
                notes.append('%s: own file %s dropped (%s) -> fallback %s, whole file' % (cid, fn, why, ok))
            else:
                probs.append('%s: own file %s dropped (%s) and no usable fallback %s' % (cid, fn, why, list(fb)))
    seen = set()
    for day, used in VID.items():
      ids = sorted((c for c in use if c in used), key=lambda c: int(c[1:]))
      for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if (a, b) in seen: continue
            seen.add((a, b))
            fa, ra, wa = use[a]; fb_, rb, wb = use[b]
            if fa != fb_: continue
            ov = max((min(x1, y1) - max(x0, y0)) for x0, x1 in ra for y0, y1 in rb)
            if ov > 1.0:
                probs.append('%s: %s and %s would show the same footage: both use %s (%.0f s overlap) | %s: %s | %s: %s'
                             % (day, a, b, fa, ov, a, wa, b, wb))
    for n in notes: print('VBSTAGEA NOTE', n)
    for p in probs: print('VBSTAGEA PROBLEM', p)
    print('VBSTAGEA %s: %d local clips checked, %d problems' % ('OK' if not probs else 'STOP', len(use), len(probs)))
    return probs


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1], sys.argv[2:]) else 0)
