"""Own drawn scenes for the long (1920x1080, 30 fps, no game footage). scenes.py NAME[,NAME] OUTDIR [still]"""
import sys, math, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw
W, H, FPS = 1920, 1080, 30; OUT = sys.argv[2]; STILL = len(sys.argv) > 3
rs = np.random.default_rng
def blur(a, s):
    k = max(1, int(s / 3)); h, w = a.shape[:2]
    if k > 1: q = cv2.resize(a, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k), (w, h))
    return cv2.GaussianBlur(a, (0, 0), s)
def noise(w, h, sc, seed, oct=4):
    r = rs(seed); o = np.zeros((h, w), np.float32); a = 1
    for k in range(oct): g = r.random((int(h / sc * 2 ** k) + 3, int(w / sc * 2 ** k) + 3)).astype(np.float32); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    return (o - o.min()) / (o.max() - o.min())
def rad(cx, cy, rx, ry, p=2.0):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); return np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** (p / 2))
G = lambda c: np.float32(c[::-1])   # rgb -> bgr
def add(o, m, c): o += m[:, :, None] * G(c)
def shift(a, dx, dy=0):  return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
def over(o, spr, x, y):   # premade BGRA float sprite, top-left
    h, w = spr.shape[:2]; x, y = int(x), int(y); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[:, :, 3:] ; o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * (1 - a) + s[:, :, :3] * a
VIG = 1 - .75 * np.clip(((np.mgrid[0:H, 0:W][1] / W - .5) ** 2 * 2.6 + (np.mgrid[0:H, 0:W][0] / H - .5) ** 2 * 2.2), 0, 1).astype(np.float32)[:, :, None]
GR = [rs(9 + i).normal(0, 1.6, (H, W, 1)).astype(np.float32) for i in range(6)]
class Dust:
    def __init__(s, n, seed, vy=-12, col=(200, 215, 235), r=(1, 3.2)): q = rs(seed); s.x, s.y, s.z, s.p = q.random(n) * W, q.random(n) * H, q.random(n), q.random(n) * 6.3; s.vy, s.c, s.r = vy, G(col), r
    def draw(s, o, t, k=1.0):
        l = np.zeros((H // 2, W // 2), np.float32)
        for x, y, z, p in zip(s.x, s.y, s.z, s.p):
            yy = (y + s.vy * t * (.5 + z)) % H; xx = (x + math.sin(t * .6 + p) * 26) % W; cv2.circle(l, (int(xx * 8), int(yy * 8)), int((s.r[0] + z * (s.r[1] - s.r[0])) * 8), float(.25 + .75 * z * abs(math.sin(t * .8 + p))), -1, cv2.LINE_AA, 4)
        o += cv2.resize(l + cv2.GaussianBlur(l, (0, 0), 3) * 1.6, (W, H))[:, :, None] * s.c * k
# ---------- bug masks: many different, plain, broken
def mask(seed, size):
    q = rs(seed); S = 4; n = size * S; im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); c = n / 2; w = n * q.uniform(.17, .23); h = n * q.uniform(.19, .26); cy = n * .62
    d.ellipse([c - w, cy - h, c + w, cy + h], fill=255); kind = q.integers(0, 5)
    def horn(sx, L, cur, th):
        P = []; bx = c + sx * w * .62; by = cy - h * .62
        for k in range(25): u = k / 24; a = -math.pi / 2 + sx * cur * u; r = L * u; x = bx + sx * w * .18 * math.sin(u * 3) + math.cos(a) * r * .55; y = by + math.sin(a) * r; e = th * (1 - u) + 1.5 * S; d.ellipse([x - e, y - e, x + e, y + e], fill=255)
    if kind != 4: horn(-1, n * q.uniform(.12, .36), q.uniform(.2, 1.3), n * .05); 
    if kind != 3: horn(1, n * q.uniform(.12, .36), q.uniform(.2, 1.3), n * .05)
    if kind == 2: horn(.2, n * .22, .3, n * .04)
    ho = Image.new('L', (n, n), 0); e = ImageDraw.Draw(ho); ex, ey = w * q.uniform(.36, .46), h * q.uniform(.24, .4); ox = w * q.uniform(.42, .52)
    for sx in (-1, 1): e.ellipse([c + sx * ox - ex * .5, cy + h * .02 - ey * .5, c + sx * ox + ex * .5, cy + h * .02 + ey], fill=255)
    if q.random() < .75:   # crack or missing piece
        x, y = c + q.uniform(-.5, .5) * w, cy - h; P = [(x, y)]
        for k in range(6): x += q.uniform(-.28, .28) * w; y += h * q.uniform(.2, .4); P.append((x, y))
        e.line(P, fill=255, width=int(n * .012), joint='curve')
        if q.random() < .45: s = 1 if q.random() < .5 else -1; d.polygon([(p[0], p[1]) for p in P] + [(c + s * n * .5, P[-1][1]), (c + s * n * .5, 0), (P[0][0], 0)], fill=0)
    a = np.array(im.resize((size, size), Image.LANCZOS), np.float32) / 255; b = np.array(ho.resize((size, size), Image.LANCZOS), np.float32) / 255
    yy, xx = np.mgrid[0:size, 0:size] / size; sh = np.clip(1.12 - 1.05 * np.clip(yy - .34, 0, 1) - .55 * np.abs(xx - .42), .25, 1); sh = sh * (.9 + .1 * cv2.GaussianBlur(q.random((size, size)), (0, 0), max(1, size / 60)) * 2)
    rim = np.clip(a - cv2.erode(a, np.ones((3, 3))), 0, 1); col = np.dstack([sh * 226, sh * 219, sh * 212]) * (1 - rim[:, :, None] * .75)
    al = a * (1 - b); spr = np.dstack([col, al]).astype(np.float32); inner = np.dstack([np.full((size, size), 13.), np.full((size, size), 10.), np.full((size, size), 9.), a * b * (0 if False else 1)]).astype(np.float32)
    inner[:, :, 3] *= .96; return spr, inner
def rot(sp, a):
    n = sp.shape[0]; M = cv2.getRotationMatrix2D((n / 2, n / 2), a, 1); p = sp.copy(); p[:, :, :3] *= p[:, :, 3:]; r = cv2.warpAffine(p, M, (n, n), flags=cv2.INTER_LINEAR); r[:, :, :3] /= np.maximum(r[:, :, 3:], 1e-3); return r
def pile(seed, n, WW, y0, y1, s0, s1, dark):   # one depth layer, wide canvas
    q = rs(seed); L = np.zeros((H, WW, 4), np.float32); it = sorted([(q.uniform(y0, y1), q.uniform(-60, WW)) for _ in range(n)]); bank = [mask(seed * 50 + k, 240) for k in range(26)]
    for y, x in it:
        u = (y - y0) / max(1, y1 - y0); s = int(s0 + (s1 - s0) * u); sp, inn = bank[q.integers(0, 26)]; a = q.uniform(-120, 120) if q.random() < .75 else q.uniform(-15, 15)
        full = sp.copy(); m = inn[:, :, 3:]; full[:, :, :3] = full[:, :, :3] * (1 - m) + inn[:, :, :3] * m; full[:, :, 3] = np.maximum(full[:, :, 3], inn[:, :, 3]); full = cv2.resize(rot(full, a), (s, s), interpolation=cv2.INTER_AREA); br = dark * (.45 + .55 * u) * q.uniform(.75, 1.05); full[:, :, :3] *= br
        sd = np.zeros_like(full); sd[:, :, 3] = cv2.GaussianBlur(full[:, :, 3], (0, 0), max(2, s / 22)) * .7
        for S_, dx, dy in ((sd, s * .03, s * .07), (full, 0, 0)):
            X, Y = int(x + dx), int(y - s * .5 + dy); a0, b0, a1, b1 = max(0, X), max(0, Y), min(WW, X + s), min(H, Y + s)
            if a1 <= a0 or b1 <= b0: continue
            c = S_[b0 - Y:b1 - Y, a0 - X:a1 - X]; d = L[b0:b1, a0:a1]; al = c[:, :, 3:]; na = al + d[:, :, 3:] * (1 - al); d[:, :, :3] = (c[:, :, :3] * al + d[:, :, :3] * d[:, :, 3:] * (1 - al)) / np.maximum(na, 1e-3); d[:, :, 3:] = na
    return L
_pl = {}
def masks(mode):
    if not _pl:
        _pl['b'] = pile(3, 620, 2700, 560, 700, 52, 92, .34); _pl['m'] = pile(4, 520, 3000, 690, 960, 104, 210, 1.0); _pl['f'] = pile(5, 46, 3400, 1040, 1200, 300, 440, .95)
        for k, s in (('f', 5),): _pl[k] = np.dstack([blur(_pl[k][:, :, i], s) for i in range(4)])
        _pl['n'] = noise(2600, H, 420, 2)
    fl = blur(np.clip((np.mgrid[0:H, 0:W][0].astype(np.float32) - 560) / 200, 0, 1), 20)
    beam = rad(980, 420, 330, 900, 2.4); D = Dust(120, 8, -10)
    def f(t, d):
        u = t / d; px = {'pan': 520 * u, 'push': 260, 'end': 260}[mode]; o = np.zeros((H, W, 3), np.float32) + G((5, 7, 12)); add(o, _pl['n'][:, int(200 + px * .3):][:, :W] * .8, (16, 24, 40)); add(o, beam * .8, (38, 58, 92)); add(o, fl * .6, (8, 11, 18))
        for k, z in (('b', .55), ('m', 1.0), ('f', 1.75)):
            x0 = int(min(_pl[k].shape[1] - W, 120 + px * z)); L = _pl[k][:, x0:x0 + W]; a = L[:, :, 3:]; lit = (.42 + .95 * beam)[:, :, None]; o = o * (1 - a) + L[:, :, :3] * lit * a
            if k != 'f': add(o, shift(_pl['n'][:, 300:300 + W], -t * 14 * z) * fl * .5, (15, 22, 36))
        D.draw(o, t, .8)
        if mode in ('push', 'end'): z = 1 + .26 * u; c = cv2.getRotationMatrix2D((W * .5, H * .72), 0, z); o = cv2.warpAffine(o, c, (W, H))
        return o * VIG * 1.28
    return f
def tree_light(cx, cy, col, glow): 
    return rad(cx, cy, *glow)
def sea(eggs=False, drop=False):
    N = noise(W, H, 520, 5); N2 = noise(W, H, 240, 6); D = Dust(70, 4, 8, (150, 170, 210)); led = np.zeros((H, W), np.float32); q = rs(2); P = [(0, 0), (W, 0)]
    pts = [(W, 330)] + [(W - k * 60, 250 + 90 * math.sin(k * .5) + q.uniform(-22, 22)) for k in range(1, 33)] ; cv2.fillPoly(led, [np.int32([(0, 0), (W, 0)] + pts + [(0, 260)])], 1.0); led = 1 - blur(led, 1.2); hole = rad(960, 120, 300, 420)
    egg = [(q.uniform(260, 1660), q.uniform(-500, 700), q.uniform(24, 52), q.uniform(0, 6)) for _ in range(34)]
    def f(t, d):
        o = np.zeros((H, W, 3), np.float32) + G((3, 4, 8)); add(o, shift(N, t * 18, t * 9) * np.linspace(1, .1, H)[:, None].astype(np.float32), (14, 20, 34)); add(o, rad(960, -60, 420, 900) * 1.0, (70, 96, 140))
        # slow black arms below
        for k in range(16):
            bx = 60 + k * 122; pt = []; 
            for j in range(30): v = j / 29; pt.append((bx + math.sin(v * 3 + t * .9 + k) * 70 * v + math.sin(t * .5 + k * 2) * 40 * v, H + 40 - v * (330 + 130 * math.sin(k * 1.7))))
            for j in range(29): cv2.line(o, tuple(int(c) for c in pt[j]), tuple(int(c) for c in pt[j + 1]), (3, 2, 2), int(46 * (1 - j / 29) + 3), cv2.LINE_AA)
        if eggs:
            for x, y, r, p in egg:
                yy = y + t * 46; xx = x + math.sin(t * .7 + p) * 16; k = float(np.clip(1.15 - yy / 900, .05, 1)); 
                if yy < -60: continue
                cv2.ellipse(o, (int(xx), int(yy)), (int(r * .72), int(r)), math.sin(t + p) * 14, 0, 360, tuple(float(v) * k for v in (196, 186, 176)), -1, cv2.LINE_AA); cv2.ellipse(o, (int(xx - r * .2), int(yy - r * .3)), (int(r * .22), int(r * .36)), 10, 0, 360, tuple(float(v) * k for v in (236, 230, 224)), -1, cv2.LINE_AA)
        o *= (.0 + led)[:, :, None]
        if drop:
            u = np.clip((t - .5) / (d - .5), 0, 1); y = 250 + u * u * 900; s = int(330 * (1 - .7 * u)) ; sp, inn = drop; m = inn[:, :, 3:]; a = sp.copy(); a[:, :, :3] = a[:, :, :3] * (1 - m) + inn[:, :, :3] * m; a[:, :, 3] = np.maximum(a[:, :, 3], inn[:, :, 3]); s = max(20, s); a = cv2.resize(rot(a, 18 + 150 * u), (s, s), interpolation=cv2.INTER_AREA); a[:, :, :3] *= (1 - .8 * u); over(o, a, 960 - s / 2, y - s / 2)
        D.draw(o, t, .55); return o * VIG * 1.25
    return f
def sun():
    ang = np.arctan2(*(np.mgrid[0:H, 0:W].astype(np.float32) - np.float32([H * .46, W / 2])[:, None, None])); R = np.hypot(np.mgrid[0:H, 0:W][1] - W / 2, np.mgrid[0:H, 0:W][0] - H * .46).astype(np.float32); N = noise(W, H, 380, 12); D = Dust(150, 3, -40, (255, 205, 120), (1.5, 5))
    def f(t, d):
        p = 1 + .06 * math.sin(t * 2.6); o = np.zeros((H, W, 3), np.float32) + G((26, 12, 6)); add(o, shift(N, t * 20, -t * 12) * .9, (120, 62, 16)); ray = (.5 + .5 * np.sin(ang * 14 + t * .5)) * (.5 + .5 * np.sin(ang * 9 - t * .8)); add(o, ray * np.exp(-R / (520 * p)) * 1.2, (255, 180, 80)); add(o, np.exp(-(R / (230 * p)) ** 2) * 1.0, (255, 214, 140)); add(o, np.exp(-(R / (92 * p)) ** 4) * 1.0, (255, 250, 230))
        for k in (300, 420): add(o, np.exp(-((R - k * p) / 5) ** 2) * .5, (255, 200, 110))
        D.draw(o, t, .9); return o * VIG * 1.05
    return f
def eyes():
    q = rs(21); N = noise(W, H, 420, 31); E = []; 
    for k in range(240):
        z = q.uniform(.35, 1); x, y = q.uniform(40, W - 40), 200 + 800 * z + q.uniform(-60, 60) - 40
        if all(abs(x - e[0]) > 110 * z or abs(y - e[1]) > 60 * z for e in E): E.append((x, y, z, q.uniform(.0, 1)))
    E.sort(key=lambda e: e[2])
    def f(t, d):
        o = np.zeros((H, W, 3), np.float32) + G((7, 7, 12)); add(o, shift(N, t * 22) * .8, (30, 24, 34)); g = np.zeros((H, W, 3), np.float32); u = t / d
        for x, y, z, p in E:
            on = np.clip((u * 1.25 - p * .85) * 9, 0, 1); r = 46 * z; cv2.ellipse(o, (int(x), int(y + 64 * z)), (int(62 * z), int(110 * z)), 0, 180, 360, (9 * z, 7 * z, 7 * z), -1, cv2.LINE_AA); cv2.rectangle(o, (int(x - 62 * z), int(y + 62 * z)), (int(x + 62 * z), H), (9 * z, 7 * z, 7 * z), -1)
            c = (60 * (1 - on) * z + 20 * on, 62 * (1 - on) * z + 138 * on, 60 * (1 - on) * z + 255 * on)
            for sx in (-1, 1): cv2.ellipse(o, (int(x + sx * 21 * z), int(y)), (int(8 * z), int(13 * z)), 0, 0, 360, c, -1, cv2.LINE_AA)
            if on > .05: 
                for sx in (-1, 1): cv2.circle(g, (int(x + sx * 21 * z), int(y)), int(20 * z), (10 * on, 90 * on, 220 * on), -1)
        o += np.dstack([blur(g[:, :, i], 20) for i in range(3)]) * .9; add(o, rad(960, 1100, 1200, 420) * u, (120, 58, 10)); return o * VIG * 1.2
    return f
def threads(mode):
    q = rs(41); N = noise(W, H, 460, 44); T = [(q.uniform(0, W), q.uniform(-.25, .25), q.uniform(.4, 1), q.uniform(0, 6)) for _ in range(90)]; D = Dust(110, 6, -14, (255, 240, 235)); cx, cy = 960, 430
    def f(t, d):
        u = t / d; o = np.zeros((H, W, 3), np.float32) + G((12, 8, 14)); add(o, shift(N, t * 14) * .8, (46, 28, 40)); l = np.zeros((H, W), np.float32)
        if mode == 'web':   # silk running into one bright place
            for k in range(150): a = k / 150 * 6.283 + math.sin(k * 7) * .05; R = 1300; b = math.sin(t * 1.2 + k) * 14; mx, my = cx + math.cos(a) * 480 + b, cy + math.sin(a) * 480 - b; P = [((1 - s) ** 2 * cx + 2 * s * (1 - s) * mx + s * s * (cx + math.cos(a) * R), (1 - s) ** 2 * cy + 2 * s * (1 - s) * my + s * s * (cy + math.sin(a) * R)) for s in np.linspace(0, 1, 14)]; cv2.polylines(l, [np.int32(np.array(P) * 8)], False, .22 + .5 * abs(math.sin(k * 3.3 + t)), 1 + (k % 9 == 0), cv2.LINE_AA, 3)
            add(o, rad(cx, cy, 300, 300) * (1 + .08 * math.sin(t * 2)), (190, 150, 160)); add(o, rad(cx, cy, 90, 90, 4), (255, 250, 246))
        elif mode == 'puppet':
            for j in range(7):
                x = 210 + j * 250; y = 700 + 50 * math.sin(j * 2.1); s = 1 + .25 * math.sin(j * 5); sw = math.sin(t * 1.5 + j) * 26; add(o, rad(x + sw, y, 120, 180) * .22, (150, 120, 130))
                for k in range(5): cv2.line(l, (int((x - 60 + k * 30) * 8), -80), (int((x + sw + (k - 2) * 26 * s) * 8), int((y - 30 + abs(k - 2) * 34 * s) * 8)), .75, 1, cv2.LINE_AA, 3)
                c = (6, 4, 6); X = int(x + sw); cv2.ellipse(o, (X, int(y)), (int(38 * s), int(46 * s)), 0, 0, 360, c, -1, cv2.LINE_AA); cv2.ellipse(o, (X, int(y + 116 * s)), (int(54 * s), int(96 * s)), 0, 0, 360, c, -1, cv2.LINE_AA)
                for sx in (-1, 1): cv2.line(o, (X + int(sx * 30 * s), int(y + 70 * s)), (X + int(sx * 54 * s), int(y + (30 + 20 * math.sin(t * 2 + j + sx)) * s)), c, int(13 * s), cv2.LINE_AA)
        else:   # hold: last threads around a small light, the dark comes up
            n = int(60 * (1 - .8 * u)) + 6
            for k in range(n): a = k * 2.4; r0 = 90; b = math.sin(t * 3 + k) * 8; cv2.line(l, (int((cx + math.cos(a) * r0) * 8), int((cy + 90 + math.sin(a) * r0) * 8)), (int((cx + math.cos(a) * 1300 + b) * 8), int((cy + 90 + math.sin(a) * 1300) * 8)), .3 + .4 * abs(math.sin(k + t * 2)), 1, cv2.LINE_AA, 3)
            for k in range(40): a = k * 1.9 + t * .5; cv2.ellipse(l, (int(cx * 8), int((cy + 90) * 8)), (int(96 * 8), int((30 + k * 2.2) * 8)), a * 57, 0, 360, .4, 1, cv2.LINE_AA, 3)
            add(o, rad(cx, cy + 90, 210, 210) * (1 - .45 * u), (210, 180, 190))
        add(o, l + blur(l, 5) * 1.8, (236, 226, 232))
        if mode == 'hold':
            for k in range(26):
                a = k / 26 * 6.283; r1 = 760 - 420 * u; pt = [(cx + math.cos(a + math.sin(v * 3 + t + k) * .16 * v) * (1300 - (1300 - r1) * v), cy + 90 + math.sin(a + math.sin(v * 3 + t + k) * .16 * v) * (1300 - (1300 - r1) * v)) for v in np.linspace(0, 1, 16)]
                for j in range(15): cv2.line(o, tuple(int(c) for c in pt[j]), tuple(int(c) for c in pt[j + 1]), (3, 2, 2), int(150 * (1 - j / 15) + 6), cv2.LINE_AA)
        D.draw(o, t, .6); return o * VIG * 1.2
    return f
def flower(mode):
    N = noise(W, H, 460, 71); D = Dust(120, 13, -16, (235, 242, 255), (1.2, 4)); cx, cy = 960, 470
    def petal(l, a, L, w, op): P = [(cx + math.cos(a) * L * s - math.sin(a) * w * math.sin(s * math.pi) ** .8 * (1 if k == 0 else -1), cy + math.sin(a) * L * s + math.cos(a) * w * math.sin(s * math.pi) ** .8 * (1 if k == 0 else -1)) for k in (0, 1) for s in (np.linspace(0, 1, 20) if k == 0 else np.linspace(1, 0, 20))]; cv2.fillPoly(l, [np.int32(np.array(P) * 8)], op, cv2.LINE_AA, 3); cv2.polylines(l, [np.int32(np.array(P) * 8)], True, op * .55, 2, cv2.LINE_AA, 3); cv2.line(l, (int(cx * 8), int(cy * 8)), (int((cx + math.cos(a) * L * .8) * 8), int((cy + math.sin(a) * L * .8) * 8)), op * .72, 2, cv2.LINE_AA, 3)
    def f(t, d):
        u = t / d; op = min(1, .55 + .45 * u) if mode == 'bloom' else 1 - .82 * u; o = np.zeros((H, W, 3), np.float32) + G((6, 8, 14)); add(o, shift(N, t * 12) * .7, (24, 32, 52)); br = (1.0 if mode == 'bloom' else 1 - .75 * u); add(o, rad(cx, cy, 460, 420) * .9 * br, (92, 116, 160))
        st = [(cx + math.sin(s * 2.4) * 46, cy + s * 640) for s in np.linspace(0, 1, 30)]; cv2.polylines(o, [np.int32(st)], False, (74 * br + 10, 84 * br + 10, 66 * br + 8), 9, cv2.LINE_AA); l = np.zeros((H, W), np.float32); dr = (1 - op) * .7
        for ring, L, w, k in ((0, 300, 62, 8), (1, 220, 50, 8), (2, 130, 34, 6)):
            for j in range(k): a = j / k * 6.283 + ring * .39 - math.pi / 2; a += dr * math.cos(a) * -1 * (1 if math.cos(a) > 0 else -1) * -1; petal(l, a, L * (.35 + .65 * op) * (1 + .015 * math.sin(t * 2 + j)), w * (.4 + .6 * op), (.62, .8, .98)[ring])
        fl = np.clip(l * 1.6, 0, 1)[:, :, None]; o = o * (1 - fl * .8); add(o, l ** 1.5 * (.2 + .62 * br) + blur(l, 30) * .28 * br, (226, 234, 250)); add(o, rad(cx, cy, 30, 30) * br * .8, (255, 236, 180)); D.draw(o, t, .8 * br + .1); return o * VIG * 1.1
    return f
def tide():
    N = noise(W, H, 420, 81); q = rs(82); T = [(q.uniform(0, W), q.uniform(.5, 1), q.uniform(0, 6)) for _ in range(44)]; S_ = [(q.uniform(-100, W + 100), q.uniform(-.2, .2)) for _ in range(70)]
    def f(t, d):
        u = t / d; o = np.zeros((H, W, 3), np.float32) + G((52, 40, 44)); add(o, shift(N, t * 14) * .9, (110, 84, 84)); add(o, rad(960, 200, 900, 520), (120, 104, 104)); l = np.zeros((H, W), np.float32)
        for x, a in S_: cv2.line(l, (int(x * 8), -40), (int((x + a * H) * 8), H * 8), .5, 1, cv2.LINE_AA, 3)
        add(o, l + blur(l, 4), (190, 176, 180)); top = H * (.92 - .62 * u)
        yy = np.mgrid[0:H, 0:W][0].astype(np.float32); edge = top + 46 * np.sin(np.arange(W) / 130 + t * 1.3) + 24 * np.sin(np.arange(W) / 47 - t * 2); m = np.clip((yy - edge[None]) / 26, 0, 1)[:, :, None]; o = o * (1 - m) + G((4, 3, 6)) * m
        for x, z, p in T:
            h = (260 + 240 * z) * (.6 + .5 * u); pt = [(x + math.sin(v * 3.4 + t * 1.4 + p) * 84 * v, top + 60 - v * h) for v in np.linspace(0, 1, 18)]
            for j in range(17): cv2.line(o, tuple(int(c) for c in pt[j]), tuple(int(c) for c in pt[j + 1]), (6, 3, 4), int(44 * z * (1 - j / 17) + 2), cv2.LINE_AA)
        return o * VIG * 1.1
    return f
def egg():
    N = noise(W, H, 420, 91); D = Dust(70, 5, -8); cx, cy = 960, 560
    def f(t, d):
        o = np.zeros((H, W, 3), np.float32) + G((6, 9, 14)); add(o, shift(N, t * 12) * .8, (22, 34, 48)); add(o, rad(cx, cy - 60, 560, 520) * .9, (46, 70, 96)); cv2.ellipse(o, (cx, cy + 290), (420, 46), 0, 0, 360, (6, 5, 4), -1, cv2.LINE_AA); l = np.zeros((H, W), np.uint8); cv2.ellipse(l, (cx, cy), (232, 300), 0, 0, 360, 255, -1, cv2.LINE_AA); a = l.astype(np.float32) / 255
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); s = np.clip(1.05 - np.hypot((xx - cx + 90) / 420, (yy - cy + 120) / 520), .12, 1); o = o * (1 - a[:, :, None]) + (s[:, :, None] * G((205, 212, 222))) * a[:, :, None]; q = rs(5); P = [(cx - 240, cy - 310), (cx + 240, cy - 310)] + [(cx + 232 - k * 46, cy - 60 + (-1) ** k * 34 + q.uniform(-16, 16)) for k in range(11)]; h = np.zeros((H, W), np.uint8); cv2.fillPoly(h, [np.int32(P)], 255, cv2.LINE_AA); h = h.astype(np.float32) / 255 * a
        o = o * (1 - h[:, :, None]); ins = np.zeros((H, W), np.uint8); cv2.ellipse(ins, (cx, cy - 56), (222, 70), 0, 0, 360, 255, -1, cv2.LINE_AA); i = ins.astype(np.float32)[:, :, None] / 255; o = o * (1 - i) + G((3, 4, 7)) * i
        add(o, rad(cx, cy - 200, 170, 260) * .25 * (1 + .1 * math.sin(t * 2)), (90, 130, 170)); D.draw(o, t, .8); return o * VIG * 1.2
    return f
def throne():
    N = noise(W, H, 480, 95); D = Dust(120, 15, -9, (255, 236, 220)); cx = 960
    def f(t, d):
        o = np.zeros((H, W, 3), np.float32) + G((16, 11, 13)); add(o, shift(N, t * 10) * .8, (54, 38, 38)); add(o, rad(cx, 330, 330, 620), (170, 138, 120)); c = (7, 5, 6)
        for k in range(9): a = (k - 4) * .20; cv2.fillPoly(o, [np.int32([(cx + (k - 4) * 46 - 15, 560), (cx + (k - 4) * 46 + 15, 560), (cx + (k - 4) * 82, 210 - 130 * math.cos((k - 4) * .5))])], c, cv2.LINE_AA)
        cv2.fillPoly(o, [np.int32([(cx - 180, 900), (cx - 210, 470), (cx + 210, 470), (cx + 180, 900)])], c, cv2.LINE_AA); cv2.fillPoly(o, [np.int32([(cx - 250, 900), (cx - 250, 660), (cx - 170, 640), (cx - 170, 900)])], (4, 3, 4), cv2.LINE_AA); cv2.fillPoly(o, [np.int32([(cx + 250, 900), (cx + 250, 660), (cx + 170, 640), (cx + 170, 900)])], (4, 3, 4), cv2.LINE_AA)
        for k in range(4): cv2.rectangle(o, (cx - 340 - k * 150, 880 + k * 54), (cx + 340 + k * 150, 1090), (9 - k, 7 - k, 8 - k), -1)
        for k in range(3): cv2.line(o, (cx - 340 - k * 150, 880 + k * 54), (cx + 340 + k * 150, 880 + k * 54), (70, 60, 74), 2, cv2.LINE_AA)
        l = np.zeros((H, W), np.float32)
        for k in range(26): x = cx + (k - 12.5) * 30; cv2.line(l, (int(x * 8), 0), (int((cx + (k - 12.5) * 13) * 8), 500 * 8), .4, 1, cv2.LINE_AA, 3)
        add(o, l + blur(l, 5), (180, 165, 165)); D.draw(o, t, .8); return o * VIG * 1.25
    return f
def lock():
    N = noise(W, H, 440, 61); D = Dust(80, 25, -8); cx, cy = 960, 470; S3 = [(cx - 330, 850), (cx, 905), (cx + 330, 850)]
    def f(t, d):
        o = np.zeros((H, W, 3), np.float32) + G((7, 8, 14)); add(o, shift(N, t * 10) * .8, (26, 30, 48)); add(o, rad(cx, cy, 620, 560), (58, 70, 108)); p = 1 + .03 * math.sin(t * 2.4); add(o, rad(cx, cy, 330 * p, 390 * p, 6) * .7, (255, 150, 40)); cv2.ellipse(o, (cx, cy), (250, 318), 0, 0, 360, (6, 5, 6), -1, cv2.LINE_AA)
        for k in range(5): cv2.ellipse(o, (cx, cy), (int(250 - k * 46), 318), 0, 0, 360, (26, 22, 24), 2, cv2.LINE_AA)
        for j, (x, y) in enumerate(S3):
            on = float(np.clip((t - .5 - j * .7) / .35, 0, 1)); l = np.zeros((H, W), np.float32); cv2.line(l, (x, y), (cx + int((x - cx) * .45), cy + 250), .9 * on, 4, cv2.LINE_AA); cv2.circle(l, (x, y), 74, .25 + .75 * on, 5, cv2.LINE_AA); cv2.ellipse(l, (x, y + 6), (32, 40), 0, 0, 360, .2 + .8 * on, -1, cv2.LINE_AA)
            for sx in (-1, 1): cv2.line(l, (x + sx * 6, y + 8), (x + sx * 24, y + 14), 0, 5, cv2.LINE_AA)
            add(o, l + blur(l, 12) * on, (225, 232, 250))
        D.draw(o, t, .7); return o * VIG * 1.2
    return f
def small(mode):  # one tiny light walking in / going out
    N = noise(W, H, 460, 55); D = Dust(90, 35, -6)
    def f(t, d):
        u = t / d; o = np.zeros((H, W, 3), np.float32) + G((4, 5, 9)); add(o, shift(N, -t * 26) * .7, (18, 24, 38)); k = 1 - .97 * u if mode == 'out' else min(1, t); x, y = (960, 520) if mode == 'out' else (520 + 420 * u, 700)
        add(o, rad(x, y, 330 * (.35 + .65 * k), 300 * (.35 + .65 * k)) * k, (130, 150, 190)); add(o, rad(x, y, 26, 26) * (.15 + k), (255, 252, 246)); D.draw(o, t, .25 + .6 * k); return o * VIG * 1.15
    return f
def halves():
    N = noise(W, H, 460, 55); N3 = noise(W, H, 60, 57); D = Dust(90, 35, -6); sz = 760; best = None
    for sd in range(200, 400):   # an unbroken two-horned mask
        q = rs(sd); q.uniform(.17, .23); q.uniform(.19, .26); k = q.integers(0, 5)
        if k in (0, 1): sp, inn = mask(sd, sz); best = (sp, inn) if best is None else best; 
        if k in (0, 1) and sp[int(sz * .5):int(sz * .8), int(sz * .4):int(sz * .6), 3].mean() > .80 and inn[int(sz * .3):int(sz * .45), :, 3].mean() < .01: best = (sp, inn); break
    sp, inn = best; m = inn[:, :, 3:]; sp = sp.copy(); sp[:, :, :3] = sp[:, :, :3] * (1 - m) + inn[:, :, :3] * m; sp[:, :, 3] = np.maximum(sp[:, :, 3], inn[:, :, 3]); q = rs(3); edge = np.interp(np.arange(sz), np.linspace(0, sz, 15), [sz / 2 + (-1) ** k * q.uniform(8, 34) for k in range(15)]); xx = np.mgrid[0:sz, 0:sz][1]; A, B = sp.copy(), sp.copy(); A[:, :, 3] *= xx < edge[:, None]; B[:, :, 3] *= xx >= edge[:, None]; A, B = rot(A, 17), rot(B, -24)
    fl = blur(np.clip((np.mgrid[0:H, 0:W][0].astype(np.float32) - 470) / 160, 0, 1), 20); lit = rad(960, 700, 760, 420)
    def f(t, d):
        z = 1 + .10 * t / d; o = np.zeros((H, W, 3), np.float32) + G((4, 5, 9)); add(o, N * .6, (18, 24, 38)); add(o, fl * lit * (.55 + .7 * N3), (62, 76, 104)); add(o, rad(960, 200, 330, 700) * .5, (60, 80, 120))
        for s_, x, y in ((A, 560, 330), (B, 690, 372)):
            sh = np.zeros_like(s_); sh[:, :, 3] = blur(s_[:, :, 3], 18) * .75; over(o, sh, x + 12, y + 34); over(o, s_, x, y)
        D.draw(o, t, .7); o = cv2.warpAffine(o, cv2.getRotationMatrix2D((960, 700), 0, z), (W, H)); return o * VIG * 1.2
    return f
SC = {'halves': halves, 'masks_push': lambda: masks('push'), 'masks_pan': lambda: masks('pan'), 'sea': sea, 'eggs': lambda: sea(True), 'fall': lambda: sea(drop=mask(12, 400)), 'sun': sun, 'eyes': eyes, 'web': lambda: threads('web'), 'puppet': lambda: threads('puppet'), 'hold': lambda: threads('hold'), 'bloom': lambda: flower('bloom'), 'wilt': lambda: flower('wilt'), 'tide': tide, 'egg': egg, 'throne': throne, 'lock': lock, 'out': lambda: small('out'), 'light': lambda: small('in')}
DUR = {'masks_push': 9, 'masks_pan': 11, 'fall': 4.5, 'eyes': 7, 'wilt': 6, 'out': 5}
for n in sys.argv[1].split(','):
    f = SC[n](); d = DUR.get(n, 8)
    if STILL: cv2.imwrite(f'{OUT}/{n}.jpg', np.hstack([cv2.resize(np.clip(f(d * k, d), 0, 255).astype(np.uint8), (640, 360), interpolation=cv2.INTER_AREA) for k in (.15, .55, .95)])); print(n, flush=True); continue
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-g', '15', f'{OUT}/{n}.mp4'], stdin=subprocess.PIPE)
    for k in range(int(d * FPS)): p.stdin.write(np.clip(f(k / FPS, d) + GR[k % 6], 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print(n, 'done', flush=True)
