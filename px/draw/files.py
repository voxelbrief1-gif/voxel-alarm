"""Case board (own drawing): 7 photo files on a cork wall, red string, rubber stamps; + our own drawn copy of a graffiti wall.
files.py OUTDIR PHOTODIR [still] [scene,scene]   photos: 1.jpg..7.jpg (square); without a photo the card shows a dark figure -> fb_<scene>.mp4 1920x1080 30 fps"""
import sys, math, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, PH = sys.argv[1], sys.argv[2]; STILL = 'still' in sys.argv; ONLY = [a for a in sys.argv[3:] if a != 'still']; os.makedirs(OUT, exist_ok=True); W, H, FPS = 1920, 1080, 30
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../fonts/'); F = {}
def font(n, s): return F.setdefault((n, s), ImageFont.truetype(FD + n, s))
PM, SE, AN, BB = 'PermanentMarker-Regular.ttf', 'SpecialElite-Regular.ttf', 'Anton-Regular.ttf', 'BebasNeue-Regular.ttf'
WHO = [('CLAUDE', 'GTA III  2001', 2), ('TOMMY', 'VICE CITY  1986', 1), ('CJ', 'SAN ANDREAS  1992', 2), ('NIKO', 'GTA IV  2008', 0), ('MICHAEL', 'GTA V  2013', 0), ('FRANKLIN', 'GTA V  2013', 0), ('TREVOR', 'GTA V  2013', 1)]
ST = [('CONFIRMED', (24, 140, 62)), ('HINTED', (214, 122, 10)), ('NEVER SAID', (196, 26, 34))]
def noise(w, h, sx, sy, seed, oct=4):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.0
    for k in range(oct): g = r.random((int(h / sy * 2 ** k) + 3, int(w / sx * 2 ** k) + 3)).astype(np.float32); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    return (o - o.min()) / (o.max() - o.min())
bgr = lambda im: cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA).astype(np.float32)
CW, CH = 1080, 1340   # card sprite
def photo(i, known):
    p = f'{PH}/{i + 1}.jpg'
    if known and os.path.exists(p):
        im = cv2.resize(cv2.imread(p), (960, 960), interpolation=cv2.INTER_AREA); return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    n = noise(960, 960, 260, 260, 40 + i)[:, :, None]; b = (np.float32([26, 32, 44]) + 26 * n); im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.ellipse([340, 190, 620, 530], fill=(9, 11, 16)); d.rounded_rectangle([170, 560, 790, 1200], 210, fill=(9, 11, 16)); d.rectangle([425, 480, 535, 640], fill=(9, 11, 16)); im = im.filter(ImageFilter.GaussianBlur(7)); ImageDraw.Draw(im).text((480, 420), '?', font=font(AN, 420), fill=(238, 232, 214), anchor='mm'); return im
def card(i, known):
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4, 4, CW - 4, CH - 4], 10, fill=(240, 236, 224, 255)); im.paste(photo(i, known), (60, 60)); n, g, _ = WHO[i]
    d.text((CW / 2, 1140), n, font=font(PM, 176 if len(n) < 8 else 150), fill=(24, 24, 30), anchor='mm'); d.text((CW / 2, 1268), g, font=font(SE, 62), fill=(92, 84, 74), anchor='mm'); a = np.array(im).astype(np.float32); a[:, :, :3] *= (.93 + .1 * noise(CW, CH, 500, 500, 7 + i))[:, :, None]; return bgr(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))
def stamp(k):
    t, c = ST[k]; f = font(AN, 190); w = int(f.getlength(t)) + 150; h = 300; im = Image.new('RGBA', (w, h), c + (0,)); d = ImageDraw.Draw(im); d.rounded_rectangle([6, 6, w - 6, h - 6], 30, fill=(246, 240, 222, 255)); d.rounded_rectangle([12, 12, w - 12, h - 12], 26, outline=c + (255,), width=20); d.rounded_rectangle([42, 42, w - 42, h - 42], 14, outline=c + (255,), width=6); d.text((w / 2, h / 2 + 2), t, font=f, fill=c + (255,), anchor='mm'); a = np.array(im).astype(np.float32)
    n = noise(w, h, 26, 26, 90 + k, 3); ink = np.clip(np.abs(a[:, :, :3] - np.float32([246, 240, 222])).sum(2) / 200, 0, 1) * (1 - np.clip((n - .20) * 6, .30, 1)); a[:, :, :3] = a[:, :, :3] * (1 - ink[:, :, None]) + np.float32([246, 240, 222]) * ink[:, :, None]; return bgr(Image.fromarray(a.astype(np.uint8), 'RGBA'))
DARK, FACE = [card(i, 0) for i in range(7)], [card(i, 1) for i in range(7)]; STP = [stamp(k) for k in range(3)]
BW, BH = 2600, 1462.5; POS = [(420, 400), (1010, 350), (1600, 400), (2190, 360), (690, 1040), (1300, 1080), (1910, 1040)]; ANG = [-3.2, 2.2, -1.6, 3.0, 2.6, -2.4, 1.8]; CS = .40   # card scale on the board
def cork(w, h):
    n = noise(w, h, 420, 420, 1); g = np.random.default_rng(2).normal(0, 1, (h, w)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.6) * 3.2; s = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 5) * 9; o = np.float32([44, 74, 116]) * (.80 + .25 * n + .05 * g + .07 * s)[:, :, None]
    yy, xx = np.mgrid[0:h, 0:w]; return np.clip(o, 0, 255) * (.34 + .86 * np.exp(-(((xx / w - .5) / .50) ** 2 + ((yy / h - .42) / .55) ** 2)))[:, :, None].astype(np.float32)
BASE = cork(int(BW), int(BH)).astype(np.float32)
def cam(cx, cy, z): cw = BW / z; ch = cw * H / W; x = min(max(cx - cw / 2, 0), BW - cw); y = min(max(cy - ch / 2, 0), BH - ch); return W / cw, x, y
def blit(o, sp, x, y, ang, s, px=None, py=None, sh=16, mul=False):
    h, w = sp.shape[:2]; px = w / 2 if px is None else px; py = h / 2 if py is None else py; M = cv2.getRotationMatrix2D((px, py), ang, s); M[0, 2] += x - px; M[1, 2] += y - py; c = np.float32([[0, 0], [w, 0], [0, h], [w, h]]) @ M[:, :2].T + M[:, 2]; m = 120; x0, y0 = np.maximum(0, np.floor(c.min(0) - m)).astype(int); x1, y1 = min(W, int(c[:, 0].max() + m)), min(H, int(c[:, 1].max() + m))
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0; q = sp.copy(); q[:, :, :3] *= q[:, :, 3:] / 255
    if s < .6: k = .5; q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); M = M.copy(); M[:, :2] /= k
    r = cv2.warpAffine(q, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); a = r[:, :, 3:] / 255; roi = o[y0:y1, x0:x1]
    if sh: k = cv2.GaussianBlur(cv2.warpAffine(a[:, :, 0], np.float32([[1, 0, sh * .6], [0, 1, sh * 1.1]]), (a.shape[1], a.shape[0])), (0, 0), max(2, sh * .7)); roi *= (1 - .6 * k)[:, :, None]
    o[y0:y1, x0:x1] = roi * (1 - a) + r[:, :, :3]
E = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
VIG = 1 - .5 * np.clip((np.mgrid[0:H, 0:W][1] / W - .5) ** 2 * 2.4 + (np.mgrid[0:H, 0:W][0] / H - .5) ** 2 * 2, 0, 1).astype(np.float32)[:, :, None]
def board(c, known, stamped, flip=None, fk=1.0, hit=None, ht=9):
    k, x, y = c; o = cv2.warpAffine(BASE, np.float32([[k, 0, -x * k], [0, k, -y * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); P = lambda a, b: (int((a - x) * k), int((b - y) * k))
    for i in range(7):
        s = CS * k; X, Y = P(*POS[i]); f = FACE if i in known else DARK
        if i == flip and fk < 1: sp = (DARK if fk < .5 else FACE)[i]; q = abs(math.cos(fk * math.pi)); q = max(.04, q); sp = cv2.resize(sp, (max(8, int(CW * q)), CH), interpolation=cv2.INTER_AREA)
        else: sp = f[i]
        blit(o, sp, X, Y, ANG[i], s, sh=int(22 * k))
        if i in stamped or i == hit:
            z = 1.0 if i != hit else (1 + 1.6 * (1 - E(ht / .13)) if ht >= 0 else None)
            if z: blit(o, STP[WHO[i][2]], X + int(8 * k), Y + int(70 * k), 13 + ANG[i], s * 1.02 * z, sh=0)
    for a, b in list(zip(POS[:4], POS[1:4])) + list(zip(POS[4:], POS[5:])):   # string from pin to pin, hangs a little
        p, q = np.float32([a[0], a[1] - CH * CS / 2 + 26]), np.float32([b[0], b[1] - CH * CS / 2 + 26]); pts = [p + (q - p) * u + np.float32([0, 46 * 4 * u * (1 - u)]) for u in np.linspace(0, 1, 40)]; pts = np.int32([P(*z) for z in pts]); cv2.polylines(o, [pts + [int(3 * k), int(7 * k)]], False, (18, 22, 30), max(2, int(5 * k)), cv2.LINE_AA); cv2.polylines(o, [pts], False, (40, 34, 196), max(2, int(5 * k)), cv2.LINE_AA)
    for a in POS: X, Y = P(a[0], a[1] - CH * CS / 2 + 26); r = int(15 * k); cv2.circle(o, (X + r // 3, Y + r // 2), r, (14, 16, 22), -1, cv2.LINE_AA); cv2.circle(o, (X, Y), r, (44, 40, 214), -1, cv2.LINE_AA); cv2.circle(o, (X - r // 3, Y - r // 3), max(2, r // 3), (170, 168, 250), -1, cv2.LINE_AA)
    return o
C0 = (BW / 2, BH / 2, 1.0); go = lambda i, z=2.35: (POS[i][0], POS[i][1] + 6, z)
SC = {'intro': (4.0, (BW / 2, BH / 2 - 40, 1.28), C0)}
for i in range(7): SC[f'to{i + 1}'] = (3.2, go(i - 1, 1.6) if i else C0, go(i)); SC[f'st{i + 1}'] = (3.0, go(i, 2.2), go(i, 2.42))
SC['end'] = (7.0, go(6, 2.0), C0); SC['row'] = (8.0, (420, 400, 1.75), (2190, 400, 1.75)); SC['rowd'] = (4.0, (420, 400, 1.75), (1700, 400, 1.75)); SC['rowq'] = (8.0,) + SC['row'][1:]
for q in ('kca', 'khi', 'kns'): SC[q] = (2.4, C0, C0)   # a file nobody can read yet, and one of the three stamps
WHO.append(('? ? ?', 'FILE CLOSED', 0)); BLANK = card(7, 0)
def wallbase(w=3000, h=1500):
    n = noise(w, h, 700, 700, 11); n2 = noise(w, h, 90, 60, 12); g = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.3); o = np.float32([98, 116, 122]) * (.62 + .42 * n + .16 * (n2 - .5) + .05 * g)[:, :, None]
    m = (noise(w, h, 420, 300, 13) > .66).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 2); br = np.zeros((h, w, 3), np.float32); br[:] = (62, 68, 74)   # plaster gone, brick shows
    for r in range(0, h // 62 + 1):
        for c in range(-1, w // 150 + 1): x = c * 150 + (75 if r % 2 else 0); v = .75 + .4 * np.random.default_rng(r * 91 + c + 7).random(); cv2.rectangle(br, (x + 5, r * 62 + 5), (x + 145, r * 62 + 57), tuple(float(q * v) for q in (52, 66, 128)), -1)
    br *= (.8 + .4 * n2)[:, :, None]; e = np.clip(cv2.GaussianBlur(m, (0, 0), 6) - m, 0, 1); o = o * (1 - m[:, :, None]) + br * m[:, :, None]; return o * (1 - .8 * e)[:, :, None]
def wall():
    w, h = 3000, 1500; o = wallbase(w, h); im = Image.new('L', (w, h), 0); T = []
    def spray(t, x, y, s, col, rot=0, blur=2.2, drips=0, seed=0):
        L = Image.new('L', (w, h), 0); f = font(PM, s); ImageDraw.Draw(L).text((x, y), t, font=f, fill=255, anchor='mm'); L = L.rotate(rot, center=(x, y), resample=Image.BICUBIC); a = np.asarray(L, np.float32) / 255; r = np.random.default_rng(seed)
        ys, xs = np.nonzero(a > .9)
        for _ in range(drips): k = r.integers(len(ys)); L2 = int(r.integers(60, 230)); cv2.line(a, (int(xs[k]), int(ys[k])), (int(xs[k]), min(h - 1, int(ys[k]) + L2)), 1.0, int(r.integers(4, 9)), cv2.LINE_AA)
        a = cv2.GaussianBlur(a, (0, 0), blur); hal = cv2.GaussianBlur(a, (0, 0), 22) * .30; sp = (r.random((h, w)) < .02 * cv2.GaussianBlur(a, (0, 0), 30)).astype(np.float32); sp = cv2.GaussianBlur(sp, (0, 0), 1.4) * 2; a = np.clip(a * (.86 + .2 * noise(w, h, 60, 60, seed + 3)) + hal + sp, 0, .96)[:, :, None]; o[:] = o * (1 - a) + np.float32(col[::-1]) * a
    spray('R.I.P.', 1500, 300, 400, (232, 232, 226), 2, drips=9, seed=1); spray('CLAUDE', 760, 740, 250, (60, 150, 236), 5, drips=6, seed=2); spray('CARL', 2230, 720, 270, (40, 170, 84), -4, drips=6, seed=4); spray('REMEMBER TOMMY', 1500, 1080, 230, (238, 92, 160), 2, drips=9, seed=6); spray('U R STILL MY HERO', 1540, 1320, 170, (244, 214, 70), 1, drips=4, seed=8)
    yy, xx = np.mgrid[0:h, 0:w]; o *= (.38 + .85 * np.exp(-(((xx / w - .5) / .46) ** 2 + ((yy / h - .5) / .5) ** 2)))[:, :, None].astype(np.float32); return o
WS = {'wall': (3.6, (1500, 760, 1.02), (1500, 740, 1.14)), 'wclaude': (2.2, (820, 745, 2.2), (760, 745, 2.4)), 'wcarl': (2.2, (2180, 720, 2.2), (2230, 720, 2.4)), 'wtommy': (4.2, (1250, 1120, 1.5), (1600, 1180, 1.62)), 'wdark': (5.0, (1500, 700, 1.12), (1500, 620, 1.5))}
PHB = cv2.GaussianBlur(cork(960, 540), (0, 0), 14)
def phone(t, name):   # our own phone screen with the three choices
    o = cv2.resize(PHB, (W, H)) * np.float32([1.5, .85, .5]) * 1.1; hi = min(2, int(t / .95)) if name == 'choice' else 2; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x0, x1, y0, y1 = 560, 1360, 60, 1020
    d.rounded_rectangle([x0, y0, x1, y1], 70, fill=(14, 15, 19, 255), outline=(66, 70, 80, 255), width=6); d.rounded_rectangle([x0 + 34, y0 + 60, x1 - 34, y1 - 60], 26, fill=(30, 34, 44, 255)); d.rectangle([x0 + 34, y0 + 120, x1 - 34, y0 + 240], fill=(36, 116, 66, 255)); d.text(((x0 + x1) / 2, y0 + 182), 'WHO DIES?', font=font(BB, 96), fill=(240, 246, 240), anchor='mm')
    for i, q in enumerate(('KILL TREVOR', 'KILL MICHAEL', 'SAVE THEM BOTH')):
        y = y0 + 290 + i * 190; on = i == hi; z = 1 - math.exp(-(t - i * .95) * 9) if name == 'choice' and on else 1; g = int(8 * z) if on else 0; d.rounded_rectangle([x0 + 64 - g, y - g, x1 - 64 + g, y + 150 + g], 22, fill=((224, 60, 52, 255) if i < 2 else (52, 168, 84, 255)) if on else (54, 60, 74, 255)); d.text(((x0 + x1) / 2, y + 78), q, font=font(AN, 84), fill=(255, 255, 255) if on or name == 'choice' else (150, 154, 164), anchor='mm')
        if name == 'chosen' and i < 2:
            k = min(1, max(0, (t - .25 - i * .25) / .16)); d.line([x0 + 90, y + 80, x0 + 90 + (x1 - x0 - 180) * k, y + 80], fill=(232, 40, 40, 255), width=16) if k else 0
    c = 1 + .035 * t / 3; blit(o, bgr(im), W / 2, H / 2, 0, c, sh=24); return o
def enc(name): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/fb_{name}.mp4'], stdin=subprocess.PIPE)
def render(name):
    d, a, b = (SC.get(name) or WS.get(name) or (3.6, C0, C0)); n = int(d * FPS); ps = None if STILL else enc(name); wl = wall() if name in WS else None
    for f in ([int(n * .45), n - 2] if STILL else range(n)):
        t = f / FPS; u = E(t / (d * .5)) if name[:2] == 'to' else E((t - .3) / (d * .45)) if name == 'end' else t / d if name[:3] == 'row' or wl is not None or name[:2] == 'st' else E(t / d); c = [a[j] + (b[j] - a[j]) * u for j in range(3)]
        if name in ('choice', 'chosen'): o = phone(t, name)
        elif wl is not None:
            h, w = wl.shape[:2]; cw = w / c[2]; ch = cw * H / W; x, y = min(max(c[0] - cw / 2, 0), w - cw), min(max(c[1] - ch / 2, 0), max(0, h - ch)); k = W / cw; o = cv2.warpAffine(wl, np.float32([[k, 0, -x * k], [0, k, -y * k]]), (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            if name == 'wdark': o = o * (1 - .45 * E(t / 2.5))
        else:
            C = cam(*c); i = int(name[2]) - 1 if name[2:].isdigit() else None; jx = 0
            if name[:2] == 'to': o = board(C, set(range(i)), set(range(i)), i, E((t - 1.35) / .5) if t < 1.85 else 1.0) if t < 1.85 else board(C, set(range(i + 1)), set(range(i)))
            elif name[:2] == 'st': ht = t - .55; o = board(C, set(range(i + 1)), set(range(i)), hit=i, ht=ht); jx = 9 * math.exp(-ht * 11) * math.sin(ht * 70) if ht > .1 else 0
            elif name[0] == 'k':
                kk = ('kca', 'khi', 'kns').index(name); ht = t - .55; z = 1 + .035 * t; o = cv2.resize(BASE, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32); blit(o, BLANK, W / 2, H / 2 + 20, (-4, 3, -2)[kk], .72 * z, sh=40)
                if ht >= 0: blit(o, STP[kk], W / 2, H / 2 + 130, 8, 1.0 * z * (1 + 1.6 * (1 - E(ht / .13))), sh=0)
                jx = 9 * math.exp(-ht * 11) * math.sin(ht * 70) if ht > .1 else 0
            elif name in ('intro', 'rowd'): o = board(C, set(), set())
            elif name == 'rowq': o = board(C, {0, 1, 2}, {0, 1, 2})
            else: o = board(C, set(range(7)), set(range(7)))
            if jx: o = np.roll(o, (int(jx), int(jx * .6)), (0, 1))
        o = np.clip(o * VIG + np.random.default_rng(f % 6).normal(0, 1.3, (H, W, 1)), 0, 255).astype(np.uint8)
        cv2.imwrite(f'{OUT}/fb_{name}_{f}.jpg', o, [1, 88]) if STILL else ps.stdin.write(o.tobytes())
    if ps: ps.stdin.close(); ps.wait()
if __name__ == '__main__':
    from multiprocessing import Pool
    J = ONLY[0].split(',') if ONLY else list(SC) + list(WS) + ['choice', 'chosen']
    with Pool(4) as p: p.map(render, J, chunksize=1)
