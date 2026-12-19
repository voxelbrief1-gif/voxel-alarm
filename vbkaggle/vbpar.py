# VoxelBrief parallel render patch (Dec 19 2026).
# Rewrites a COPY of the engine so the per-segment loop of build() renders shots in parallel
# (threads; each shot is its own ffmpeg; NVENC round-robin over all GPUs), then joins them in the
# same order with the engine's own concat + audio code (one full-length audio track, muxed once).
# Every patch is an exact text match: if the engine changed and a match is missing, nothing is
# patched and the engine runs as before (one shot at a time). Usage: python vbpar.py <engine.py>
import sys, re, hashlib

MARK = "# VBPAR v1"
P = [
    ("            _t0 = time.time(); _seg = render_segment(s, mode); files.append(_seg); _dt = time.time() - _t0\n",
     "            _t0 = time.time(); _seg = _VB_SUBMIT(s, mode); files.append(_seg); _dt = time.time() - _t0\n"),
    ("            files.append(render_segment(endspec, mode))\n",
     "            files.append(_VB_SUBMIT(endspec, mode))\n"),
    ('        lst = os.path.join(TMP, "list_%s.txt" % name)\n',
     '        files = _VB_WAIT(files)\n        lst = os.path.join(TMP, "list_%s.txt" % name)\n'),
    ('    print("  %s segment %d/%d done in %.0f s%s" % (name, j + 1, len(segs), _dt,',
     '    print("  %s segment %d/%d %s in %.0f s%s" % (name, j + 1, len(segs), "queued" if _VB_N > 1 else "done", _dt,'),
]
ANCHOR = 'if __name__ == "__main__":\n'
BLOCK = r'''
# VBPAR v1: parallel shots (added at run time by vbpar.py; the engine file on Drive is unchanged)
import threading as _vbth, concurrent.futures as _vbcf
_VB_N = int(os.environ.get("VB_PAR", "1") or 1)
_VB_GPUS = int(os.environ.get("VB_GPUS", "1") or 1)
_VB_LOCK = _vbth.RLock(); _VB_TL = _vbth.local(); _VB_POOL = [None]; _VB_K = [0]
def _vb_locked(f):
    def g(*a, **k):
        with _VB_LOCK:
            return f(*a, **k)
    g.__name__ = getattr(f, "__name__", "f"); return g
for _n in ("edit_src", "vplan_for", "frame_plan", "clip_info"):   # shared caches on disk / dicts: one thread at a time
    if _n in globals(): globals()[_n] = _vb_locked(globals()[_n])
_vb_venc0 = venc
def venc(q_x264, preset, cq_nv):
    a = _vb_venc0(q_x264, preset, cq_nv)
    g = getattr(_VB_TL, "gpu", None)
    if ENC == "nvenc" and g is not None and _VB_GPUS > 1:
        a = a + ["-gpu", str(g)]
    return a
def _vb_frames(p):
    try:
        r = subprocess.run([FF, "-v", "error", "-i", p, "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        m = re.findall(r"frame=\s*(\d+)", r.stderr.decode("utf8", "ignore"))
        return int(m[-1]) if m else -1
    except Exception:
        return -1
def _vb_job(spec, mode, gpu):
    _VB_TL.gpu = gpu
    p = render_segment(spec, mode)
    want = int(spec.get("frames") or 0); got = _vb_frames(p)
    if want and got >= 0 and got != want:   # a broken / cut-short cached shot is never reused
        print("  VBPAR: shot fx %s had %d of %d frames -> made again" % (spec.get("fx"), got, want), flush=True)
        try: os.remove(p)
        except OSError: pass
        p = render_segment(spec, mode); got = _vb_frames(p)
        if got != want: raise SystemExit("VBPAR STOP: shot fx %s still %d of %d frames: %s" % (spec.get("fx"), got, want, p))
    return p
def _VB_SUBMIT(spec, mode):
    if _VB_N <= 1:
        return _vb_job(spec, mode, None)
    if _VB_POOL[0] is None:
        _VB_POOL[0] = _vbcf.ThreadPoolExecutor(_VB_N)
    g = _VB_K[0] % max(1, _VB_GPUS); _VB_K[0] += 1
    return _VB_POOL[0].submit(_vb_job, dict(spec), mode, g)
def _VB_WAIT(files):
    out = []; t = time.time()
    for f in files:
        out.append(f.result() if hasattr(f, "result") else f)
    if _VB_N > 1: print("  VBPAR: %d shots ready (%d at once, %d GPU) after %.0f s more" % (len(out), _VB_N, _VB_GPUS, time.time() - t), flush=True)
    return out
'''

def patch(text):
    if MARK in text: return text, "already patched"
    for a, b in P:
        if text.count(a) != 1: return None, "no exact match for: " + a.strip()[:70]
    if text.count(ANCHOR) != 1: return None, "no __main__ anchor"
    for a, b in P: text = text.replace(a, b)
    text = text.replace(ANCHOR, MARK + "\n" + BLOCK + "\n" + ANCHOR)
    return text, "patched"

if __name__ == "__main__":
    fn = sys.argv[1]; src = open(fn, encoding="utf-8").read(); new, msg = patch(src)
    if new is None: print("VBPAR: NOT patched (%s) -> engine runs one shot at a time" % msg); sys.exit(0)
    if new != src: open(fn, "w", encoding="utf-8").write(new)
    print("VBPAR:", msg, hashlib.sha256(new.encode()).hexdigest()[:12])
