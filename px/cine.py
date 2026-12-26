#!/usr/bin/env python3
"""Playnox breakdown engine (CPU): per-line voice, per-shot camera, freeze + ring + tag overlays, SFX, ducked music.
usage: cine.py voice|board|render WORK      WORK has spec.json, src/ (clips, images), ref.wav, music.mp3 (optional)
No script text is printed (public repo log). Lines without a wav get a timing placeholder, so the storyboard works before the voice.
shot: {src, ss, w|dur, cam:[cx0,cy0,z0,cx1,cy1,z1] (0..1 focus, zoom vs cover), freeze, speed, dark, ov:[...], sfx}
      {split:[shotA, shotB], cut:.5}  {art:png, bg:{src,ss,..}, pos:[x0,y0,s0,x1,y1,s1]}  {card:png|jpg, crop:[x0,y0,x1,y1], bg:{...}, hl:[x0,y0,x1,y1]}
ov:   ring{x,y,r,t}  arrow{x,y,a,t}  big{text,y,t,color,size}  tag{text}  chap{text}  time{years,at}"""
import json, math, os, subprocess, sys, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
MODE, WORK = sys.argv[1], os.path.abspath(sys.argv[2]); SRC = f'{WORK}/src'; OUT = f'{WORK}/out'; os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f'{WORK}/spec.json'))
W, H, FPS = S.get('w', 1080), S.get('h', 1920), S.get('fps', 30); VERT = H > W; U = min(W, H) / 1080
ANTON, OSW = f'{HERE}/fonts/Anton-Regular.ttf', f'{HERE}/fonts/BebasNeue-Regular.ttf'
YEL, WHT, RED, CYN = (255, 214, 10), (255, 255, 255), (240, 45, 45), (90, 220, 255)
COL = {'y': YEL, 'w': WHT, 'r': RED, 'c': CYN}; SR = 48000
def sh(*a): subprocess.run([str(x) for x in a], check=True)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 0)
import hashlib
def vkey(ln): return 'v_' + hashlib.md5(json.dumps([ln.get('say', ln['text']), ln.get('ex', .6), ln.get('cfg', .4), ln.get('temp', .8), ln.get('tempo', S.get('tempo', 1.0)), ln.get('gain', 0), ln.get('seed', S.get('seed', 7)), S.get('voice', '')]).encode()).hexdigest()[:12]
VO = f'{WORK}/vo'; os.makedirs(VO, exist_ok=True)
_f = {}
def font(p, s):
    k = (p, int(s)); _f[k] = _f.get(k) or ImageFont.truetype(p, int(s)); return _f[k]
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)

# ---------- voice ----------
def voice():
    import torch, soundfile as sf
    from huggingface_hub import snapshot_download, hf_hub_download
    torch.set_num_threads(os.cpu_count()); ORPH = S.get('voice', '').startswith('orpheus_')
    if ORPH:   # Orpheus 3B direct (built-in made-up voice); emotion tags such as <sigh> <chuckle> <gasp> go in "say"
        from llama_cpp import Llama
        from snac import SNAC
        V = S['voice'].split('_', 1)[1]; m = type('M', (), {'sr': 24000})
        llm = Llama(model_path=hf_hub_download('PkmX/orpheus-3b-0.1-ft-Q8_0-GGUF', 'orpheus-3b-0.1-ft-q8_0.gguf'), n_ctx=4096, n_threads=os.cpu_count(), verbose=False)
        snac = SNAC.from_pretrained('hubertsiuzdak/snac_24khz').eval()
        def orph(text, seed, temp):
            llm.reset(); llm.set_seed(seed); cap = int(len(text.split()) / 1.9 * 84) + 220; o = []
            ids = [128259] + llm.tokenize(f'{V}: {text}'.encode(), add_bos=True, special=False) + [128009, 128260]
            for tk in llm.generate(ids, temp=temp, top_p=0.95, repeat_penalty=1.1, reset=True):
                if tk == 128258 or len(o) >= cap: break
                o.append(tk)
            if 128257 in o: o = o[len(o) - o[::-1].index(128257):]
            c = [t - 128266 for t in o if t >= 128266]; c = c[:len(c) // 7 * 7]; l1, l2, l3 = [], [], []
            for q in range(len(c) // 7):
                k = c[7 * q:7 * q + 7]; l1.append(k[0]); l2 += [k[1] - 4096, k[4] - 16384]; l3 += [k[2] - 8192, k[3] - 12288, k[5] - 20480, k[6] - 24576]
            if not l1 or min(l1 + l2 + l3) < 0 or max(l1 + l2 + l3) > 4095: return None
            with torch.inference_mode(): return snac.decode([torch.tensor(z).unsqueeze(0) for z in (l1, l2, l3)]).squeeze().numpy()
    else:
        from chatterbox.tts import ChatterboxTTS
        m = ChatterboxTTS.from_local(snapshot_download('ResembleAI/chatterbox', token=False), device='cpu')
    from faster_whisper import WhisperModel
    asr = WhisperModel('small.en', device='cpu', compute_type='int8')
    import difflib, re
    norm = lambda s: re.sub(r'[^a-z0-9 ]', '', re.sub(r'<[a-z]+>', ' ', s.lower()).replace('-', ' ')).split()
    part = os.environ.get('PART', ''); a, b = (int(v) for v in part.split('/')) if part else (0, 1)
    rep = []
    for i, ln in enumerate(S['lines']):
        if i % b != a or ln.get('silent') or os.path.exists(f'{VO}/{vkey(ln)}.wav'): continue
        best = None
        for k in range(ln.get('takes', S.get('takes', 2))):
            sd = ln.get('seed', S.get('seed', 7)) + 100 * k; torch.manual_seed(sd)
            if ORPH:
                x = orph(ln.get('say', ln['text']), sd, ln.get('temp', S.get('temp', 0.6)))
                if x is None or len(x) < 2400: continue
            else: x = m.generate(ln.get('say', ln['text']), audio_prompt_path=f'{WORK}/ref.wav', exaggeration=ln.get('ex', 0.6), cfg_weight=ln.get('cfg', 0.4),
                           temperature=ln.get('temp', 0.8)).squeeze().numpy()
            p = f'{OUT}/raw.wav'; sf.write(p, x, m.sr)
            words = [w for s in asr.transcribe(p, word_timestamps=True)[0] for w in (s.words or [])]
            got = norm(' '.join(w.word for w in words)); want = norm(ln.get('say', ln['text']))
            score = difflib.SequenceMatcher(None, want, got).ratio(); wps = len(want) / max(0.3, len(x) / m.sr)
            pen = 0.15 * max(0, wps - 3.9) + 0.15 * max(0, 2.0 - wps)
            if best is None or score - pen > best[0]: best = (score - pen, x, words, score, wps)
            if best[3] > 0.97 and (k >= 1 or (ORPH and 2.0 < best[4] < 3.9)): break
        if best is None: rep.append(f'line {i:03d} FAILED'); print(rep[-1], flush=True); continue
        _, x, words, score, wps = best
        lo, hi = (max(0, words[0].start - 0.06), min(len(x) / m.sr, words[-1].end + 0.16)) if words else (0, len(x) / m.sr)
        if ORPH:   # keep breaths and sighs: cut on level, not on the first word
            e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); q = np.where(e > 0.012 * max(0.05, np.abs(x).max()) * 2)[0]
            if len(q): lo, hi = max(0, q[0] / m.sr - 0.03), min(len(x) / m.sr, q[-1] / m.sr + 0.08)
        x = x[int(lo * m.sr):int(hi * m.sr)]; n = int(0.012 * m.sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        sf.write(f'{OUT}/raw.wav', x, m.sr); tp = ln.get('tempo', S.get('tempo', 1.0))
        sh('ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/raw.wav', '-af', f'atempo={tp},loudnorm=I={-16 + ln.get("gain", 0)}:TP=-2:LRA=11', '-ar', SR, '-ac', 1, f'{VO}/{vkey(ln)}.wav')
        json.dump([[w.word.strip(), round((w.start - lo) / tp, 3), round((w.end - lo) / tp, 3)] for w in words], open(f'{VO}/{vkey(ln)}.json', 'w'))
        rep.append(f'line {i:03d} match {score:.2f} wps {wps:.1f}'); print(rep[-1], flush=True)
    os.path.exists(f'{OUT}/raw.wav') and os.remove(f'{OUT}/raw.wav')

# ---------- timing ----------
def timing():
    t = S.get('lead', 0.0); L = []
    for i, ln in enumerate(S['lines']):
        p = f'{VO}/{vkey(ln)}.wav' if not ln.get('silent') else ''
        d = ln['silent'] if ln.get('silent') else (dur(p) if os.path.exists(p) else len(ln['text'].split()) / 3.1)
        L.append(dict(ln, i=i, t0=t, t1=t + d, wav=p if os.path.exists(p) else None)); t += d + ln.get('pause', S.get('gap', 0.22))
        L[-1]['end'] = t
    return L, t + S.get('tail', 0.0)

# ---------- sources ----------
_cap = {}
class Clip:
    def __init__(s, path): s.c = cv2.VideoCapture(path); s.fps = s.c.get(cv2.CAP_PROP_FPS) or 30; s.n = -1; s.last = None; assert s.c.isOpened(), path
    def at(s, t):
        k = max(0, int(round(t * s.fps)))
        if k == s.n and s.last is not None: return s.last
        if k < s.n or k > s.n + 90 or s.n < 0: s.c.set(cv2.CAP_PROP_POS_FRAMES, k); s.n = k - 1
        while s.n < k:
            ok, f = s.c.read()
            if not ok: break
            s.last = f; s.n += 1
        s.n = k; return s.last
def clip(name, slot=0):
    k = (name, slot)
    if k not in _cap: _cap[k] = Clip(f'{SRC}/{name}')
    return _cap[k]
_img = {}
def img(name):
    if name not in _img:
        a = cv2.imread(f'{SRC}/{name}', cv2.IMREAD_UNCHANGED); assert a is not None, name
        if a.dtype != np.uint8: a = (a / 257).astype(np.uint8)
        _img[name] = a
    return _img[name]
def crop_cover(f, cx, cy, z, w, h):
    fh, fw = f.shape[:2]; sc = max(w / fw, h / fh) * z; cw, ch = w / sc, h / sc
    x = min(max(cx * fw - cw / 2, 0), fw - cw); y = min(max(cy * fh - ch / 2, 0), fh - ch)
    M = np.float32([[sc, 0, -x * sc], [0, sc, -y * sc]])
    return cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_CUBIC if sc > 1.15 else cv2.INTER_LINEAR), (sc, x, y, fw, fh)
_rs = {}
def paste(dst, im, cx, cy, s, rot=0, shadow=True):
    """blit (only the touched box, so a frame stays cheap)"""
    h, w = im.shape[:2]
    if im.shape[2] == 3: im = np.dstack([im, np.full((h, w), 255, np.uint8)])
    pad = int(46 * U) if shadow else 2; c, q = abs(math.cos(math.radians(rot))), abs(math.sin(math.radians(rot)))
    bw, bh = int((w * c + h * q) * s) + 2 * pad, int((w * q + h * c) * s) + 2 * pad
    if bw < 3 or bh < 3: return dst
    x0, y0 = int(round(cx - bw / 2)), int(round(cy - bh / 2)); fx, fy = cx - x0, cy - y0
    R = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s); R[0, 2] += fx - w / 2; R[1, 2] += fy - h / 2
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(dst.shape[1], x0 + bw), min(dst.shape[0], y0 + bh)
    if X1 <= X0 or Y1 <= Y0: return dst
    R[0, 2] -= X0 - x0; R[1, 2] -= Y0 - y0
    if s < .5:  # pre-shrink for clean minification
        k = round(s * 2, 2); key = (id(im) if im.base is None else id(im.base), k, w, h)
        if key not in _rs: _rs[key] = (cv2.resize(im, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_AREA), im)
        sm = _rs[key][0]; f = w / sm.shape[1]; R[:, 0] *= f; R[:, 1] *= h / sm.shape[0]; im = sm
    o = cv2.warpAffine(im, R, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR); roi = dst[Y0:Y1, X0:X1]
    if shadow:
        a8 = o[:, :, 3]; z = 4; m = cv2.resize(a8, (max(1, a8.shape[1] // z), max(1, a8.shape[0] // z)), interpolation=cv2.INTER_AREA)
        m = cv2.GaussianBlur(np.roll(m, int(16 * U / z), 0), (0, 0), max(1, 9 * U / z)); m = cv2.resize(m, (a8.shape[1], a8.shape[0]))
        roi = cv2.multiply(roi, cv2.merge([255 - (m * .65).astype(np.uint8)] * 3), scale=1 / 255)
    a = cv2.merge([o[:, :, 3]] * 3); r = cv2.add(cv2.multiply(roi, 255 - a, scale=1 / 255), cv2.multiply(o[:, :, :3], a, scale=1 / 255))
    if not dst.flags.writeable or not dst.flags.owndata: dst = dst.copy()
    dst[Y0:Y1, X0:X1] = r; return dst
_glow = {}
def base(sh_, t, d, w, h, slot=0):
    """returns frame + source->screen mapping"""
    x = ease(t / d) if sh_.get('ease', 1) else t / d; c = sh_.get('cam', [.5, .5, 1.0, .5, .5, 1.08])
    if len(c) == 3: c = c + [c[0], c[1], c[2] * 1.08]
    cx, cy, z = (c[k] + (c[k + 3] - c[k]) * x for k in range(3))
    n = sh_['src']
    f = img(n) if n.lower().endswith(('.png', '.jpg')) else clip(n, slot).at(sh_.get('ss', 0) + (0 if sh_.get('freeze') else max(0, sh_['rev'] - t * sh_.get('speed', 1.0)) if sh_.get('rev') else t * sh_.get('speed', 1.0)))   # rev: seconds, the take runs backwards from there
    if sh_.get('freeze_at') is not None and not sh_.get('freeze'):
        f = clip(n, slot).at(sh_['ss'] + min(t, sh_['freeze_at']) * sh_.get('speed', 1.0))
    o, m = crop_cover(f[:, :, :3], cx, cy, z, w, h)
    if sh_.get('blur'): q = cv2.resize(o, (w // 6, h // 6), interpolation=cv2.INTER_AREA); o = cv2.resize(cv2.GaussianBlur(q, (0, 0), max(.8, sh_['blur'] * U / 18)), (w, h))
    br, ga = sh_.get('bright', 1.0), sh_.get('gamma', 1.0)
    if ga != 1.0: o = cv2.LUT(o, (np.power(np.arange(256) / 255.0, 1 / ga) * 255).astype(np.uint8))
    if sh_.get('lv'): a, b, q = sh_['lv']; x = np.clip((o.astype(np.float32) / 255 - a) / (b - a), 0, 1); l = x.mean(2, keepdims=True); o = (np.clip(l + (x - l) * q, 0, 1) * 255).astype(np.uint8)   # levels: black point, white point, colour
    if br != 1.0: o = cv2.convertScaleAbs(o, alpha=br)
    return o, m
_card = {}
def frame(sh_, t, d, w=W, h=H, slot=0):
    if 'split' in sh_:
        a, b = sh_['split']; g = int(8 * U)
        if VERT: c = int(h * sh_.get('cut', .5)); A, _ = frame(a, t, d, w, c - g // 2, 1); B, _ = frame(b, t, d, w, h - c - g // 2, 2); o = np.vstack([A, np.full((g, w, 3), 255, np.uint8), B])
        else: A, _ = frame(a, t, d, w // 2 - g // 2, h, 1); B, _ = frame(b, t, d, w - w // 2 - g // 2, h, 2); o = np.hstack([A, np.full((h, g, 3), 255, np.uint8), B])
        return o, None
    if 'wipe' in sh_:   # before -> after: a bright edge runs over the picture; labels BEFORE / AFTER
        a, b = sh_['wipe']; t0, L = sh_.get('at', d * .42), sh_.get('len', .55); u = ease((t - t0) / L); A = B = None
        if u < 1: A, _ = frame(a, t, d, w, h, 1)
        if u > 0: B, _ = frame(b, max(0, t - t0), max(.1, d - t0), w, h, 2)
        o = A if B is None else B if A is None else None
        if o is None: x = int(w * (1 - u)); o = np.hstack([A[:, :x], B[:, x:]]) if x > 0 else B; o = np.ascontiguousarray(o); cv2.rectangle(o, (max(0, x - int(5 * U)), 0), (x + int(5 * U), h), (255, 255, 255), -1)
        o = np.ascontiguousarray(o); lb = sh_.get('labels', ['BEFORE', 'NOW'])
        for tx, on, c in ((lb[0], u < .5, (20, 24, 32, 235)), (lb[1], u >= .5, (196, 38, 48, 240))):
            if on and tx: im = text_im(tx, 60 * U, WHT, 0, ANTON, c); o = paste(o, im, im.shape[1] / 2 + 48 * U, h * sh_.get('ly', .10), 1, 0, False)
        return o, None
    if 'art' in sh_:
        o, _ = base(dict({'cam': [.5, .5, 1.1, .5, .5, 1.2], 'blur': 31, 'bright': .75}, **sh_['bg']), t, d, w, h, slot); im = img(sh_['art'])
        p = sh_.get('pos', [.5, .5, .8, .5, .5, .9]); x = ease(t / d); px, py, s = (p[k] + (p[k + 3] - p[k]) * x for k in range(3))
        s = s * min(w / im.shape[1], h / im.shape[0]); inn = ease(t / 0.22) if sh_.get('pop') else 1
        kg = (w, h, tuple(sh_.get('glow', [205, 215, 225])), round(p[0], 2), round(p[1], 2))
        if kg not in _glow:
            gl = np.zeros((h // 8, w // 8), np.float32); cv2.ellipse(gl, (int(p[0] * w / 8), int(p[1] * h / 8)), (int(w * .42 / 8), int(h * .30 / 8)), 0, 0, 360, .55, -1)
            gl = cv2.resize(cv2.GaussianBlur(gl, (0, 0), w / 60), (w, h)); _glow[kg] = (cv2.merge([((1 - gl) * 255).astype(np.uint8)] * 3), (gl[:, :, None] * np.float32(kg[2])).astype(np.uint8))
        o = cv2.add(cv2.multiply(o, _glow[kg][0], scale=1 / 255), _glow[kg][1])
        return paste(o, im, px * w, py * h + math.sin(t * 2.2) * 9 * U, s * (0.8 + .2 * inn), math.sin(t * 1.6) * 1.6), None
    if 'card' in sh_:
        o, _ = base(dict({'cam': [.5, .5, 1.05, .5, .5, 1.12], 'blur': 9, 'bright': .55}, **sh_['bg']), t, d, w, h, slot); k = (sh_['card'], str(sh_.get('crop')), str(sh_.get('hl')))
        if k not in _card:
            c = img(sh_['card'])[:, :, :3]; q = sh_.get('crop', [0, 0, 1, 1]); c = c[int(q[1] * c.shape[0]):int(q[3] * c.shape[0]), int(q[0] * c.shape[1]):int(q[2] * c.shape[1])].copy()
            if sh_.get('hl'):
                for z in (sh_['hl'] if isinstance(sh_['hl'][0], list) else [sh_['hl']]):
                    x0, y0, x1, y1 = (int(v * n) for v, n in zip(z, (c.shape[1], c.shape[0]) * 2)); r = c[y0:y1, x0:x1].astype(np.float32); r *= np.float32([.25, .92, 1.0]); c[y0:y1, x0:x1] = r.astype(np.uint8)
            _card[k] = cv2.copyMakeBorder(c, 10, 10, 10, 10, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        c = _card[k]; s = min(w * sh_.get('cw', .88) / c.shape[1], h * sh_.get('chh', .62) / c.shape[0]); inn = ease(t / .25)
        return paste(o, c, w * sh_.get('x', .5), h * (sh_.get('y', .5) + .06 * (1 - inn)), s * (1 + .05 * t / d), sh_.get('rot', -1.2)), None
    return base(sh_, t, d, w, h, slot)

# ---------- overlays (PIL -> cached, premade at full size) ----------
_tx = {}
def text_im(txt, size, col, stroke=None, fp=ANTON, box=None):
    k = (txt, int(size), col, stroke, fp, box)
    if k not in _tx:
        f = font(fp, size); st = int(stroke if stroke is not None else size * .085); d = ImageDraw.Draw(Image.new('L', (4, 4)))
        parts = txt.split('|'); ws = [d.textlength(p, font=f) for p in parts]; pad = st * 2 + 14; hh = int(size * 1.18)
        im = Image.new('RGBA', (int(max(ws)) + pad * 2, hh * len(parts) + pad * 2), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        if box: dr.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(size * .22), fill=box)
        for j, p in enumerate(parts): dr.text((im.width / 2, pad + hh * (j + .5)), p, font=f, fill=col if not (len(parts) > 1 and j == 0) else WHT, anchor='mm', stroke_width=st, stroke_fill=(0, 0, 0))
        _tx[k] = cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
    return _tx[k]
def pop(t, d=.16): return 1 if t >= d else (.6 + .55 * ease(t / d)) if t < d * .8 else 1.05
def overlays(o, sh_, m, t, d):
    for v in sh_.get('ov', []):
        tt = t - v.get('t', 0); ty = v['type']
        if tt < 0 or tt > v.get('len', 99): continue
        if ty in ('ring', 'arrow'):
            if m is not None and not v.get('scr'): sc, x, y, fw, fh = m; px, py = (v['x'] * fw - x) * sc, (v['y'] * fh - y) * sc; r = v.get('r', .06) * fw * sc
            else: px, py, r = v['x'] * W, v['y'] * H, v.get('r', .1) * W
            if ty == 'ring':
                e = ease(tt / .25); r2 = int(r * (1.6 - .6 * e) + 3 * math.sin(tt * 7)); a = int(360 * e)
                for th, c in ((int(16 * U), (0, 0, 0)), (int(9 * U), (45, 45, 240))): cv2.ellipse(o, (int(px), int(py)), (r2, r2), -90, 0, a, c, th, cv2.LINE_AA)
            else:
                an = math.radians(v.get('a', 225)); off = (14 * math.sin(tt * 8) + 14) * U; L = v.get('l', 170) * U
                tip = (px + math.cos(an) * off, py + math.sin(an) * off); tail = (tip[0] + math.cos(an) * L, tip[1] + math.sin(an) * L)
                for th, c in ((int(34 * U), (0, 0, 0)), (int(20 * U), (45, 45, 240))): cv2.arrowedLine(o, tuple(int(q) for q in tail), tuple(int(q) for q in tip), c, th, cv2.LINE_AA, tipLength=.38)
        elif ty == 'big':
            im = text_im(v['text'], v.get('size', 150 if VERT else 130) * U, COL[v.get('color', 'y')]); mx = W * (.80 if VERT else .92); s = min(1, mx / im.shape[1])
            o = paste(o, im, W * v.get('x', .46 if VERT else .5), H * v.get('y', .25), s * pop(tt), v.get('rot', 0), False)
        elif ty == 'tag':
            c = {'CONFIRMED': (20, 150, 70, 235), 'THEORY': (130, 50, 190, 235), 'REPORTED': (200, 110, 10, 235)}.get(v['text'], (20, 24, 32, 235))
            im = text_im(v['text'], (52 if VERT else 56) * U, WHT, 0, OSW, c); o = paste(o, im, W * v.get('x', .46 if VERT else .5) if VERT else W - im.shape[1] / 2 - 40 * U, H * v.get('y', .13) if VERT else 60 * U, pop(tt), 0, False)
        elif ty == 'chap':
            im = text_im(v['text'], 74 * U, WHT, 0, ANTON, (12, 14, 20, 225)); e = ease(tt / .3) * (1 - ease((tt - 2.6) / .3))
            cy = H * v['y'] if 'y' in v else H - 130 * U
            if e > 0: o = paste(o, im, -im.shape[1] / 2 + (im.shape[1] + 60 * U) * e, cy, 1, 0, False); cv2.rectangle(o, (int(48 * U * e), int(cy - im.shape[0] / 2)), (int(58 * U * e), int(cy + im.shape[0] / 2)), (10, 214, 255), -1)
        elif ty == 'quote':   # what a game character says: dark box, thin cyan bar
            k = ('q', v['text'], v.get('who', ''))
            if k not in _tx:
                f1, f2 = font(OSW, 40 * U), font(OSW, 64 * U); dd = ImageDraw.Draw(Image.new('L', (4, 4))); ls = v['text'].split('|'); ww = int(max([dd.textlength(q, font=f2) for q in ls] + [dd.textlength(v.get('who', ''), font=f1)])) + int(84 * U); hh = int((46 if v.get('who') else 0) * U + len(ls) * 68 * U + 34 * U)
                im = Image.new('RGBA', (ww, hh), (10, 12, 18, 205)); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, int(9 * U), hh], fill=(90, 220, 255, 255)); y = 14 * U
                if v.get('who'): dr.text((36 * U, y), v['who'], font=f1, fill=(90, 220, 255, 255)); y += 46 * U
                for q in ls: dr.text((36 * U, y), q, font=f2, fill=(255, 255, 255, 255)); y += 68 * U
                _tx[k] = cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
            im = _tx[k]; o = paste(o, im, W * v.get('x', .5), H * v.get('y', .84) + 14 * U * (1 - ease(tt / .14)), min(1, W * .86 / im.shape[1]), 0, False)
        elif ty == 'msg':   # phone messages, one under the other: {'msgs': [[who, text, at], ..]}
            y = H * v.get('y', .30)
            for who, tx, at in v['msgs']:
                if tt < at: break
                k = ('m', who, tx)
                if k not in _tx:
                    f1, f2 = font(OSW, 34 * U), font(OSW, 58 * U); dd = ImageDraw.Draw(Image.new('L', (4, 4))); ls = tx.split('|'); ww = int(max(dd.textlength(q, font=f2) for q in ls) + 88 * U); hh = int(len(ls) * 62 * U + 82 * U); me = who.startswith('>')
                    im = Image.new('RGBA', (ww, hh), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); dr.rounded_rectangle([0, 0, ww - 1, hh - 1], 34 * U, fill=(38, 130, 255, 245) if me else (236, 238, 242, 248)); c = (255, 255, 255) if me else (18, 20, 26); dr.text((44 * U, 14 * U), who.strip('>'), font=f1, fill=(214, 232, 255) if me else (120, 126, 138))
                    for j, q in enumerate(ls): dr.text((44 * U, (52 + 62 * j) * U), q, font=f2, fill=c)
                    _tx[k] = cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
                im = _tx[k]; o = paste(o, im, W * (v.get('x', .5) + (.09 if who.startswith('>') else -.09)), y + im.shape[0] / 2, pop(tt - at, .2), 0, True); y += im.shape[0] + 26 * U
        elif ty == 'fob':   # the key of this place swings in at the top left, with its name
            e = ease(tt / .35) * (1 - ease((tt - v.get('stay', 2.4)) / .3))
            if e > 0:
                im = img(v['img']); an = 16 * math.exp(-tt * 1.6) * math.sin(tt * 7) ; o = paste(o, im, W * .085 + 0, -im.shape[0] * .5 * .8 * U + (im.shape[0] * .8 * U + 34 * U) * e, .8 * U, an, True)
                nm = text_im(v['text'], 82 * U, WHT, 0, ANTON, (12, 14, 20, 225)); o = paste(o, nm, W * .085 + im.shape[1] * .42 * U + nm.shape[1] / 2 * e, 190 * U, max(.02, e), 0, False)
        elif ty == 'stamp':   # ink stamp slams onto the picture: CONFIRMED / HINTED / NEVER SAID (colour by word)
            k = ('st', v['text'], v.get('size', 190))
            if k not in _tx:
                c = v.get('rgb') or {'CONFIRMED': (24, 170, 78), 'HINTED': (240, 150, 20), 'NEVER SAID': (226, 34, 40)}.get(v['text'], (226, 34, 40)); f = font(ANTON, v.get('size', 190) * U); dd = ImageDraw.Draw(Image.new('L', (4, 4))); tw = int(dd.textlength(v['text'], font=f)); p = int(46 * U); hh = int(v.get('size', 190) * U * 1.12)
                ma = Image.new('L', (tw + 4 * p, hh + 3 * p), 0); dr = ImageDraw.Draw(ma); dr.rounded_rectangle([4, 4, ma.width - 5, ma.height - 5], int(26 * U), outline=255, width=int(15 * U)); dr.rounded_rectangle([int(24 * U), int(24 * U), ma.width - int(25 * U), ma.height - int(25 * U)], int(16 * U), outline=255, width=int(5 * U)); dr.text((ma.width / 2, ma.height / 2), v['text'], font=f, fill=255, anchor='mm')
                r = np.random.default_rng(len(v['text'])); g = cv2.resize(r.random((ma.height // 5 + 2, ma.width // 5 + 2)).astype(np.float32), ma.size, interpolation=cv2.INTER_CUBIC); g2 = cv2.resize(r.random((ma.height // 40 + 2, ma.width // 40 + 2)).astype(np.float32), ma.size, interpolation=cv2.INTER_CUBIC); a = np.asarray(ma, np.float32) * np.clip(1.28 - .62 * np.clip((g - .72) * 5, 0, 1) - .35 * np.clip((g2 - .6) * 3, 0, 1), 0, 1)
                pl = np.asarray(ma.filter(ImageFilter.GaussianBlur(0)), np.float32) * 0; cv2.rectangle(pl, (10, 10), (ma.width - 11, ma.height - 11), 150, -1); im = np.zeros((ma.height, ma.width, 4), np.float32); im[:, :, 3] = np.maximum(a, pl); w_ = (a / 255)[:, :, None]; im[:, :, :3] = np.float32([244, 246, 248]) * (1 - w_) + np.float32(c[::-1]) * w_; _tx[k] = np.clip(im, 0, 255).astype(np.uint8)
            im = _tx[k]; e = ease(tt / .13); z = 2.3 - 1.3 * e if tt < .13 else 1 + .035 * math.exp(-(tt - .13) * 16) * math.cos((tt - .13) * 40); s = min(1, W * (.80 if VERT else .62) / im.shape[1]) * z
            if tt < .13: im = im.copy(); im[:, :, 3] = (im[:, :, 3] * (.35 + .65 * e)).astype(np.uint8)
            o = paste(o, im, W * v.get('x', .46 if VERT else .5), H * v.get('y', .5), s, v.get('rot', 7), tt >= .13)
        elif ty == 'pod':   # podcast player card: title, host line, moving wave (own drawing)
            k = ('pod', v['title'], v.get('sub', ''))
            if k not in _tx:
                w2, h2 = int(760 * U), int(250 * U); im = Image.new('RGBA', (w2, h2), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); dr.rounded_rectangle([0, 0, w2 - 1, h2 - 1], int(30 * U), fill=(14, 16, 24, 232)); dr.rounded_rectangle([int(24 * U), int(24 * U), int(134 * U), int(134 * U)], int(18 * U), fill=(188, 28, 46, 255)); cx, cy = int(79 * U), int(70 * U)
                dr.rounded_rectangle([cx - int(16 * U), cy - int(32 * U), cx + int(16 * U), cy + int(12 * U)], int(16 * U), fill=(255, 255, 255, 255)); dr.arc([cx - int(28 * U), cy - int(22 * U), cx + int(28 * U), cy + int(28 * U)], 0, 180, fill=(255, 255, 255, 255), width=int(6 * U)); dr.line([cx, cy + int(28 * U), cx, cy + int(44 * U)], fill=(255, 255, 255, 255), width=int(6 * U))
                dr.text((int(160 * U), int(26 * U)), v['title'], font=font(ANTON, 58 * U), fill=(255, 255, 255, 255)); dr.text((int(160 * U), int(98 * U)), v.get('sub', ''), font=font(OSW, 36 * U), fill=(168, 176, 192, 255)); _tx[k] = cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA)
            im = _tx[k].copy(); n = 46; y0 = int(196 * U)
            for j in range(n): a = abs(math.sin(j * .9 + tt * 7.3) * math.sin(j * .37 + tt * 3.1)) * (.35 + .65 * abs(math.sin(tt * 2.3 + j * .11))); x = int((34 + j * 15.2) * U); q = int((4 + 34 * a) * U); cv2.line(im, (x, y0 - q), (x, y0 + q), (70, 60, 235, 255) if j / n < (tt / 9) % 1 else (190, 190, 200, 255), max(2, int(7 * U)), cv2.LINE_AA)
            e = ease(tt / .25); o = paste(o, im, W * v.get('x', .5), H * v.get('y', .2) - (1 - e) * 60 * U, min(1, W * .86 / im.shape[1]) * (.9 + .1 * e), 0, True)
        elif ty == 'time':
            ys = v['years']; n = len(ys); y = int(H * v.get('y', .86)); x0, x1 = (.10, .84) if VERT else (.12, .88); X = lambda j: int(W * (x0 + (x1 - x0) * j / (n - 1)))
            cv2.line(o, (X(0), y), (X(n - 1), y), (0, 0, 0), int(14 * U)); cv2.line(o, (X(0), y), (X(n - 1), y), (170, 170, 170), int(6 * U))
            at = v['at']; fr = at - 1 + ease(tt / .5) if at > 0 else 0; cv2.line(o, (X(0), y), (int(X(0) + (X(n - 1) - X(0)) * fr / (n - 1)), y), (10, 214, 255), int(10 * U))
            for j, yy in enumerate(ys):
                on = j <= at; cv2.circle(o, (X(j), y), int((20 if j == at else 13) * U), (0, 0, 0), -1, cv2.LINE_AA); cv2.circle(o, (X(j), y), int((15 if j == at else 9) * U), (10, 214, 255) if on else (170, 170, 170), -1, cv2.LINE_AA)
                o = paste(o, text_im(str(yy), (54 if j == at else 40) * U, YEL if j == at else WHT, None, OSW), X(j), y - 52 * U, 1, 0, False)
    return o
def captions(L):
    C = []
    for ln in L:
        if ln.get('silent') or ln.get('nocap'): continue
        ws = ln['text'].split(); p = f"{VO}/{vkey(ln)}.json"; n = len(ws); tm = None
        if os.path.exists(p):
            j = json.load(open(p))
            if len(j) == n: tm = [(ln['t0'] + a, ln['t0'] + b) for _, a, b in j]
        if tm is None:
            wt = np.array([len(w) + 2 + (3 if w[-1] in ',.!?' else 0) for w in ws], float); e = np.concatenate([[0], np.cumsum(wt) / wt.sum()]) * (ln['t1'] - ln['t0']); tm = [(ln['t0'] + e[k], ln['t0'] + e[k + 1]) for k in range(n)]
        k = 0; keys = [x.upper() for x in ln.get('key', [])]
        while k < n:
            q = k + 1
            while q < n and q - k < S.get('cap_words', 3) and len(' '.join(ws[k:q + 1])) <= S.get('cap_chars', 13) and ws[q - 1][-1] not in ',.!?': q += 1
            C.append([tm[k][0], None, ' '.join(ws[k:q]).upper().strip('.,"').replace('...', ''), any(w.upper().strip('.,!?"\'') in keys for w in ws[k:q]), ln.get('cap_y')]); k = q
        # last chunk of a line ends with the line
        C[-1][1] = ln['t1'] + .12
    for a, b in zip(C, C[1:]): a[1] = min(a[1] or 1e9, b[0])
    return C
def shots(L):
    R = []
    for ln in L:
        ss = ln['shots']; a = ln['t0'] if R or True else 0; span = ln['end'] - (R[-1][1] if R else 0); st = R[-1][1] if R else 0
        fx = sum(s.get('dur', 0) for s in ss); fw = sum(s.get('w', 1) for s in ss if 'dur' not in s) or 1
        for s in ss: d = s['dur'] if 'dur' in s and fx < span else s.get('w', 1) / fw * (span - fx) if 'dur' not in s else span / len(ss); R.append((st, st + d, s, ln)); st += d
        R[-1] = (R[-1][0], ln['end'], R[-1][2], ln)
    CU = S.get('cuts', {}); bad = []   # never run over a cut inside the source clip: slow the shot down instead
    for k, (a, b, s, ln) in enumerate(R):
        q = s.get('bg') if 'art' in s else {} if 'wipe' in s or 'split' in s else s; cu = CU.get((q or {}).get('src', ''))
        if not cu or q.get('freeze') or q.get('rev'): continue
        sp = q.get('speed', 1.0); nx = next((c for c in cu if c > q['ss'] + .02), 1e9); av = nx - q['ss'] - .06
        if (b - a) * sp > av:
            q['speed'] = max(.05, av / (b - a))
            if q['speed'] < .5 * min(1, sp): q['freeze'] = 1   # too short a take: hold the picture, the camera keeps moving
            if q['speed'] < .55 * min(1, sp) and 'art' not in s: bad.append(f"{k} L{ln['i']} {q['src']} {q['ss']} speed {q['speed']:.2f} of {b - a:.1f}s")
    if bad and MODE == 'board': print('SLOWED', len(bad)); print('\n'.join(bad))
    return R
_g = np.linspace(0, 1, H); SHADE = np.repeat(np.repeat(((1 - .42 * np.clip((_g - .55) / .2, 0, 1) * np.clip((.98 - _g) / .2, 0, 1)) * 255).astype(np.uint8)[:, None, None], W, 1), 3, 2)
def draw(T, R, C, idx=None):
    k = idx if idx is not None else next((j for j, r in enumerate(R) if r[0] <= T < r[1]), len(R) - 1); a, b, s, ln = R[k]; t, d = T - a, b - a
    o, m = frame(s, t, d); o = np.ascontiguousarray(o)
    if VERT: o = cv2.multiply(o, SHADE, scale=1 / 255)
    o = overlays(o, s, m, t, d)
    if S.get('captions') and not s.get('nocap'):
        for c in C:
            if c[0] <= T < c[1] and c[2]:
                im = text_im(c[2], S.get('cap_size', 118) * U, YEL if c[3] else WHT); o = paste(o, im, W * (.46 if VERT else .5), H * (c[4] or S.get('cap_y', .66)), min(1, W * .80 / im.shape[1]) * pop(T - c[0], .1), 0, False); break
    return o

# ---------- sound ----------
def sfx(kind, rng=np.random.default_rng(3)):
    def bp(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))
    if kind == 'whoosh': n = int(.42 * SR); e = np.sin(np.linspace(0, math.pi, n)) ** 3; return bp(rng.normal(size=n), 300, 3800) * e * .55
    if kind == 'boom': n = int(1.9 * SR); t = np.arange(n) / SR; r = rng.normal(size=n); x = bp(r, 28, 420) * np.exp(-t * 2.6) * 2.6 + bp(r[::-1], 420, 5200) * np.exp(-t * 7) * .8 + .8 * np.sin(2 * math.pi * (34 * t + 9 * (1 - np.exp(-t * 7)))) * np.exp(-t * 2.4); return np.tanh(x * 1.3) * .8
    if kind == 'shot': n = int(1.6 * SR); t = np.arange(n) / SR; r = rng.normal(size=n); return np.tanh(bp(r, 700, 9000) * np.exp(-t * 60) * 3.2 + bp(r[::-1], 90, 1400) * np.exp(-t * 11) * 1.5 + bp(r, 40, 260) * np.exp(-t * 5) * 1.1 + bp(np.roll(r, 900), 200, 2600) * np.exp(-np.abs(t - .16) * 9) * .22) * .9   # one gunshot, own sound
    if kind == 'hit': n = int(1.3 * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * (46 * t + 22 * (1 - np.exp(-t * 14)) / 14 * 6)) * np.exp(-t * 3.6) * .95 + bp(rng.normal(size=n), 60, 1800) * np.exp(-t * 22) * .5
    if kind == 'rise': n = int(1.1 * SR); t = np.linspace(0, 1, n); return bp(rng.normal(size=n), 500, 6000) * t ** 3 * .35 + np.sin(2 * math.pi * np.cumsum(180 + 520 * t ** 2) / SR) * t ** 3 * .14
    if kind == 'tick': n = int(.09 * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * 1700 * t) * np.exp(-t * 70) * .4
    if kind == 'steel': n = int(1.6 * SR); t = np.arange(n) / SR; return sum(a * np.sin(2 * math.pi * f * t) * np.exp(-t * q) for f, a, q in ((523, .16, 3), (1318, .13, 4), (2217, .10, 5), (3540, .07, 7), (5120, .05, 10)))
    if kind == 'bell': n = int(1.8 * SR); t = np.arange(n) / SR; return sum(a * np.sin(2 * math.pi * f * t) * np.exp(-t * q) for f, a, q in ((659, .2, 2.2), (1318, .1, 3), (1976, .06, 4)))
def audio(L, R, total):
    n = int((total + .5) * SR); vo = np.zeros(n); fx = np.zeros(n)
    import wave
    for ln in L:
        if ln['wav']:
            w = wave.open(ln['wav']); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; i = int(ln['t0'] * SR); vo[i:i + len(x)] += x[:n - i]
    for a, b, s, ln in R:
        for q in ([s['sfx']] if isinstance(s.get('sfx'), str) else s.get('sfx', [])):
            nm, _, off = q.partition('@'); x = sfx(nm); i = int((a + float(off or 0)) * SR)
            if nm == 'whoosh': i -= int(.12 * SR)
            if nm == 'rise': i = int((b - 1.1) * SR)
            i = max(0, i); x = x[:max(0, n - i)]; fx[i:i + len(x)] += x * S.get('sfx_gain', .55)
    import tempfile
    for a, b, s, ln in R:
        if not s.get('game'): continue
        tp = tempfile.mktemp('.wav'); r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, s.get('gss', s.get('ss', 0)))), '-i', f"{SRC}/{s.get('gsrc', s.get('src'))}", '-t', f"{s.get('gdur', b - a):.3f}", '-vn', '-ar', str(SR), '-ac', '1', tp])
        if r.returncode or not os.path.exists(tp): print('NO GAME SOUND', s.get('gsrc', s.get('src'))); continue
        w = wave.open(tp); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; w.close(); os.remove(tp); x = x.copy()
        e = np.sqrt(np.convolve(x ** 2, np.ones(4800) / 4800, 'same')); lv = np.percentile(e, 85) + 1e-6; x = np.clip(x * min(8, .11 / lv) * s['game'], -.9, .9)
        for q0, q1 in s.get('bleep', []): i0, i1 = int(q0 * SR), min(len(x), int(q1 * SR)); x[i0:i1] = .13 * np.sin(2 * np.pi * 1000 * np.arange(max(0, i1 - i0)) / SR)
        f = int(.05 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); i = int(a * SR); fx[i:i + len(x)] += x[:n - i]
    def wr(p, x): w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    wr(f'{OUT}/vo.wav', vo); wr(f'{OUT}/fx.wav', fx); mu = f'{WORK}/music.mp3'; args = ['-i', f'{OUT}/vo.wav', '-i', f'{OUT}/fx.wav']; g = S.get('music_db', -21)
    if S.get('music_parts'):   # one bed out of several tracks: each starts at its line, 2.5 s crossfades
        bed = np.zeros(n); MP = S['music_parts']; st = [L[q['line']]['t0'] - (1.2 if k else 0) for k, q in enumerate(MP)] + [total + .5]
        for k, q in enumerate(MP):
            d = st[k + 1] - st[k] + 2.5; sh('ffmpeg', '-v', 'error', '-y', '-stream_loop', '-1', '-ss', q.get('ss', 0), '-i', f'{WORK}/music_{k}.mp3', '-t', f'{d:.2f}', '-af', f"loudnorm=I={-16 + q.get('db', 0)}:TP=-1.5:LRA=9,afade=t=in:d={2.5 if k else .3},afade=t=out:st={d - 2.5:.2f}:d=2.5", '-ar', SR, '-ac', 1, f'{WORK}/mp.wav')
            w = wave.open(f'{WORK}/mp.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; w.close(); i = max(0, int(st[k] * SR)); x = x[:n - i]; bed[i:i + len(x)] += x
        for a, b in [(L[i]['t0'], L[i]['t1']) for i in sorted(set(S.get('music_mute', []) + [k for k, q in enumerate(L) if any(z.get('game', 0) >= .6 for z in q['shots'])]))]: i0, i1 = int((a - .9) * SR), int((b + .2) * SR); r = int(.5 * SR); bed[i0:i0 + r] *= np.linspace(1, .08, r); bed[i0 + r:i1] *= .08; bed[i1:i1 + 2 * r] *= np.linspace(.08, 1, len(bed[i1:i1 + 2 * r]))
        wr(f'{WORK}/bed.wav', bed); mu = f'{WORK}/bed.wav'
    if os.path.exists(mu):
        args += ['-stream_loop', '-1', '-ss', S.get('music_ss', 0), '-i', mu]
        fc = f'[0]asplit[v][k];[2]loudnorm=I=-16,volume={g + 6}dB,afade=t=in:d=0.4[m0];[m0][k]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=350[m];[v][1][m]amix=3:normalize=0:duration=first[x]'
    else: fc = '[0][1]amix=2:normalize=0:duration=first[x]'
    sh('ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', fc + ';[x]' + ('volume=-6dB,aresample=48000[o]' if S.get('linear') else 'loudnorm=I=-12.6:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false,aresample=48000[o]'), '-map', '[o]', '-ac', 2, '-t', f'{total:.3f}', *(['-c:a', 'pcm_f32le', f'{WORK}/mix0.wav'] if S.get('linear') else [f'{OUT}/mix.wav']))
    if S.get('linear'): level(f'{WORK}/mix0.wav', f'{OUT}/mix.wav', S.get('mix_lufs', -14), 2)

NUM = {'twenty twenty-seven': '2027', 'twenty twenty-six': '2026', 'twenty twenty-five': '2025', 'twenty nineteen': '2019', 'twenty eighteen': '2018', 'twenty seventeen': '2017', 'twenty fourteen': '2014', 'thirty-five thousand': '35,000'}
def digits(t):  # subtitles show years and sums as numbers
    import re
    for a, b in NUM.items(): t = re.sub(a, b, t, flags=re.I)
    return t
def lufs(p):   # whole-file loudness, for one steady gain (a moving gain would flatten the emotion)
    import re
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
def level(src, dst, I, ch):
    g = I - lufs(src); sh('ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'aresample=192000,volume={g:.2f}dB,alimiter=limit=0.81:attack=4:release=70:level=false,aresample={SR}', '-ac', ch, dst); print('level', round(g, 1), 'dB ->', lufs(dst), 'LUFS')
def sel_read():
    """S['read_sel'] = [[wav, a, b], ..]: a new read out of pieces of finished reads (seconds), .35 s apart or by a 4th value -> S['read'] with its word times"""
    import wave
    if os.path.exists(f'{VO}/read_done'): return
    X, W_, T, sr0 = [], [], 0.0, None
    for f, a, b, *gp in S['read_sel']:
        gp = gp[0] if gp else .35
        w = wave.open(f'{WORK}/src/{f}'); sr = w.getframerate(); assert sr0 in (None, sr), (f, sr); sr0 = sr; w.setpos(max(0, int(a * sr))); x = np.frombuffer(w.readframes(int((b - max(0, a)) * sr)), np.int16).astype(np.float32); w.close(); n = int(.008 * sr); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        W_ += [[q[0], round(q[1] - a + T, 3), round(q[2] - a + T, 3)] for q in [[z[0], max(0, z[1]), z[2]] for z in json.load(open(f"{WORK}/src/{f[:-4]}.json"))['words']] if q[1] >= a - .02 and q[2] <= b + .06]; X += [x, np.zeros(int(gp * sr), np.float32)]; T += len(x) / sr + int(gp * sr) / sr
    w = wave.open(f"{WORK}/src/{S['read']}", 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr0); w.writeframes(np.concatenate(X).astype(np.int16).tobytes()); w.close(); json.dump({'words': W_}, open(f"{WORK}/src/{S['read'][:-4]}.json", 'w')); print('read from pieces', len(S['read_sel']), round(T, 1), 's', len(W_), 'words')
def use_read():
    """One continuous read (S['read'] = wav in work/src, its .json = word times) cut into the script's lines, so breath, melody and pauses stay real."""
    import re, difflib, wave
    src = f"{WORK}/src/{S['read']}"; q0 = f'{VO}/read_done'; tp = S.get('read_speed', 1.0)
    if os.path.exists(q0): return   # segment workers run main() too
    os.makedirs(VO, exist_ok=True); W_ = json.load(open(src[:-4] + '.json'))['words']; nz = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
    LN = [ln for ln in S['lines'] if not ln.get('silent')]; sc = [(i, w) for i, ln in enumerate(LN) for w in ln.get('say', ln['text']).split() if nz(w)]
    tm = [None] * len(sc)
    for a, b, n in difflib.SequenceMatcher(None, [nz(w) for _, w in sc], [nz(w[0]) for w in W_], autojunk=False).get_matching_blocks():
        for k in range(n): tm[a + k] = W_[b + k][1:3]
    for k in range(len(tm)):   # words the ear check wrote differently (2018, let's ...): share the gap
        if tm[k] is None:
            e = next((j for j in range(k, len(tm)) if tm[j]), None); a = tm[k - 1][1] if k else 0; b = tm[e][0] if e is not None else a + .3; n = (e or k + 1) - k; tm[k] = [a, a + (b - a) / n]
    sh('ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f"highpass=f=60,{('rubberband=tempo=%s:transients=smooth:window=short' if S.get('read_rb') else 'atempo=%s') % tp},{S.get('read_af', 'anull')}{'' if S.get('linear') else ',loudnorm=I=-16:TP=-2:LRA=11'}", '-ar', SR, '-ac', 1, f'{VO}/read0.wav'); level(f'{VO}/read0.wav', f'{VO}/read.wav', -16, 1) if S.get('linear') else os.replace(f'{VO}/read0.wav', f'{VO}/read.wav')
    w = wave.open(f'{VO}/read.wav', 'rb'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32); w.close(); e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); keep = np.ones(len(x), bool); mx = S.get('read_gap', .30)
    q = np.flatnonzero(np.diff(np.r_[0, (np.convolve(x ** 2, np.ones(960) / 960, 'same') < (.0125 * 32767) ** 2).astype(np.int8), 0]))   # long silences shrink to read_gap, breaths stay
    for a, b in zip(q[::2], q[1::2]):
        if b - a > mx * SR: h = int(mx * SR / 2); keep[a + h:b - h] = False
    cs = np.cumsum(keep); f = lambda t: cs[min(len(cs) - 1, max(0, int(t * SR)))] / SR
    tm = [[f(a / tp) * tp, f(b / tp) * tp] for a, b in tm]; y = x[keep]
    ed = np.flatnonzero(np.diff(np.flatnonzero(keep)) > 1); n = int(.006 * SR)
    for k in ed: y[max(0, k - n):k + 1] *= np.linspace(1, 0, min(n, k) + 1); y[k + 1:k + 1 + n] *= np.linspace(0, 1, len(y[k + 1:k + 1 + n]))
    print('read', round(len(x) / SR, 1), 's ->', round(len(y) / SR, 1), 's'); x = y; e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); T0 = len(x) / SR
    rng = [[tm[k] for k in range(len(sc)) if sc[k][0] == i] for i in range(len(LN))]; cut = [0.0]
    for a, b in zip(rng, rng[1:]):   # cut at the quietest spot between two lines
        lo, hi = a[-1][1] / tp - .05, max(b[0][0] / tp + .03, a[-1][1] / tp + .04); seg = e[int(lo * SR):int(hi * SR)]; cut.append(lo + int(np.argmin(seg)) / SR)
    cut.append(T0)
    for i, ln in enumerate(LN):
        a, b = cut[i], cut[i + 1]; y = x[int(a * SR):int(b * SR)].copy(); g = np.where(np.sqrt(np.convolve(y ** 2, np.ones(480) / 480, 'same')) > .010 * 32767)[0]
        h0, h1 = (max(0, g[0] - int(.03 * SR)), min(len(y), g[-1] + int(.07 * SR))) if len(g) else (0, len(y)); y = y[h0:h1]; n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); o = a + h0 / SR
        w = wave.open(f'{VO}/{vkey(ln)}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.astype(np.int16).tobytes()); w.close()
        jw = [[sc[k][1], round(max(0, tm[k][0] / tp - o), 3), round(tm[k][1] / tp - o, 3)] for k in range(len(sc)) if sc[k][0] == i]
        for k in range(len(jw) - 1, 0, -1):   # spoken year -> one written word
            if len(ln['text'].split()) < len(jw) and digits(jw[k - 1][0] + ' ' + jw[k][0].strip(',.')) .isdigit(): jw[k - 1:k + 1] = [[digits(jw[k - 1][0] + ' ' + jw[k][0].strip(',.')), jw[k - 1][1], jw[k][2]]]
        json.dump(jw, open(f'{VO}/{vkey(ln)}.json', 'w')); print('read line', i, round(len(y) / SR, 2), 's, gap after', round((len(x[int(a * SR):int(b * SR)]) - h1) / SR, 2), flush=True)
    open(q0, 'w').write('1')
def main():
    if MODE == 'voice': return voice()
    if S.get('read_sel'): sel_read()
    if S.get('read'): use_read()
    if S.get('vo_speed') and not S.get('read'):   # tighter read without a new recording (pitch stays)
        for ln in S['lines']:
            q = f'{VO}/{vkey(ln)}'
            if not os.path.exists(q + '.wav') or os.path.exists(q + '_raw.wav'): continue   # once only: segment workers run main() too
            v = ln.get('vo_speed', S['vo_speed']); os.replace(q + '.wav', q + '_raw.wav'); sh('ffmpeg', '-v', 'error', '-y', '-i', q + '_raw.wav', '-af', f'atempo={v}', '-ar', SR, '-ac', 1, q + '.wav')
            if os.path.exists(q + '.json'): j = json.load(open(q + '.json')); json.dump([[w, round(a / v, 3), round(b / v, 3)] for w, a, b in j], open(q + '.json', 'w'))
    L, total = timing(); R = shots(L); C = captions(L)
    json.dump({'total': total, 'shots': [[round(a, 2), round(b, 2), ln['i']] for a, b, _, ln in R]}, open(f'{OUT}/timing.json', 'w'))
    print('TOTAL', round(total, 1), 's', len(L), 'lines', len(R), 'shots avg', round(total / len(R), 2))
    if MODE == 'board':
        tw = 270 if VERT else 480; th = int(tw * H / W); cols = 7 if VERT else 5; per = cols * (4 if VERT else 6); f = font(OSW, 20)
        for pg in range(0, len(R), per):
            r = R[pg:pg + per]; im = Image.new('RGB', (cols * tw, -(-len(r) // cols) * (th + 74)), (18, 18, 22)); dr = ImageDraw.Draw(im)
            for j, (a, b, s, ln) in enumerate(r):
                o = draw(a + (b - a) * .62, R, C, pg + j); x, y = j % cols * tw, j // cols * (th + 74)
                im.paste(Image.fromarray(cv2.cvtColor(cv2.resize(o, (tw, th), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)), (x, y)); dr.text((x + 4, y + th + 2), f'{pg + j} L{ln["i"]} {a:.1f}-{b:.1f}', font=f, fill=YEL)
                ws, row, yy = ln['text'].split(), '', y + th + 22
                for w in ws + ['\0' * 1]:
                    if w == '\0' or dr.textlength(row + w, font=f) > tw - 8: dr.text((x + 4, yy), row, font=f, fill=WHT); yy += 17; row = ''
                    if yy > y + th + 60: break
                    row += w.strip('\0') + ' '
            im.save(f'{OUT}/board_{pg // per:02d}.jpg', quality=82)
        return
    # render in parallel segments, then join
    N = int(round(total * FPS)); k = int(os.environ.get('SEG', '-1')); J = int(os.environ.get('JOBS', os.cpu_count()))
    if k < 0:
        audio(L, R, total); ps = [subprocess.Popen([sys.executable, __file__, 'render', WORK], env=dict(os.environ, SEG=str(j), JOBS=str(J))) for j in range(J)]
        assert all(p.wait() == 0 for p in ps)
        open(f'{OUT}/seg.txt', 'w').write(''.join(f"file 'seg{j}.mp4'\n" for j in range(J))); fin = f"{OUT}/{S['name']}.mp4"
        sh('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/seg.txt', '-i', f'{OUT}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', fin)
        for j in range(J): os.remove(f'{OUT}/seg{j}.mp4')
        if S.get('srt'):
            ts = lambda x: f'{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(x % 1 * 1000):03d}'; q = 1
            with open(f"{OUT}/{S['name']}.srt", 'w') as fh:
                for ln in L:
                    qt = next((v['text'] for z in ln['shots'] for v in z.get('ov', []) if v['type'] == 'quote'), '') if ln.get('silent') else ln['text']
                    if not qt: continue
                    ws = digits(qt.replace('|', ' ')).split(); g = [ws[z:z + 10] for z in range(0, len(ws), 10)]
                    if len(g) > 1 and len(g[-1]) < 4: x = g.pop(); g[-1] += x
                    e = ln['t0']
                    for z in g: dd = (ln['t1'] - ln['t0']) * len(z) / len(ws); fh.write(f'{q}\n{ts(e)} --> {ts(e + dd)}\n{" ".join(z)}\n\n'); e += dd; q += 1
        print('RENDER OK', round(dur(fin), 1), 's', os.path.getsize(fin) // 1000000, 'MB'); return
    a, b = N * k // J, N * (k + 1) // J
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast' if N > 6000 else 'medium', '-crf', str(S.get('crf', 18)),
                          '-pix_fmt', 'yuv420p', '-g', str(FPS * 2), '-threads', '2', f'{OUT}/seg{k}.mp4'], stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    for i in range(a, b): p.stdin.write(draw(i / FPS, R, C).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == "__main__": main()
