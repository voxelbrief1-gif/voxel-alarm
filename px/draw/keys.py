"""Motel key rack (own drawing): 7 hooks, 7 diamond key fobs. keys.py OUTDIR [still]  -> rack_<name>.mp4 (1920x1080, 30 fps) + fob_<n>.png
States: which keys are done (green lamp), which one is taken now (camera goes in, the fob swings), which one is lost (red cross), the office stays under a padlock."""
import sys, math, os, subprocess, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; STILL = len(sys.argv) > 2; os.makedirs(OUT, exist_ok=True); W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__)); AN, BE = HERE + '/../fonts/Anton-Regular.ttf', HERE + '/../fonts/BebasNeue-Regular.ttf'
NAMES = json.loads(os.environ.get('NAMES', '["THE MOTEL","THE HOUSE","THE ROOF","THE FARM","THE LAKE","THE CAR","THE OFFICE"]'))
rng = np.random.default_rng(4); F = {}
def font(p, s): F[(p, s)] = F.get((p, s)) or ImageFont.truetype(p, s); return F[(p, s)]
def noise(w, h, sx, sy, seed, oct=4):
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); a = 1.0
    for k in range(oct): g = r.random((int(h / sy * 2 ** k) + 3, int(w / sx * 2 ** k) + 3)).astype(np.float32); o += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); a *= .5
    return (o - o.min()) / (o.max() - o.min())
def wood(w, h):   # old varnished board: planks, long grain, edges
    base = np.zeros((h, w, 3), np.float32); ph = h // 5
    for j in range(6):
        y0, y1 = j * ph, min(h, (j + 1) * ph)
        if y1 <= y0: break
        g = noise(w, y1 - y0, 520, 9, 20 + j, 4); g2 = noise(w, y1 - y0, 900, 60, 60 + j, 3); v = .62 + .30 * g + .22 * (g2 - .5); c = np.float32([38, 62, 104]) * (1 + .10 * (rng.random() - .5))
        base[y0:y1] = v[:, :, None] * c; base[y0:y0 + 4] *= .35; base[y1 - 5:y1] *= .55
    return base
def fob(n, name, s=3, col=(196, 38, 48)):   # diamond plastic fob with ring hole at the top; returns RGBA
    w, h = 300 * s, 392 * s; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); cx = w / 2; pts = [(cx, 26 * s), (w - 18 * s, h / 2 + 10 * s), (cx, h - 14 * s), (18 * s, h / 2 + 10 * s)]
    d.polygon(pts, fill=255); im = im.filter(ImageFilter.GaussianBlur(15 * s)).point(lambda v: 255 if v > 118 else 0).filter(ImageFilter.GaussianBlur(.8 * s)); d = ImageDraw.Draw(im); d.ellipse([cx - 13 * s, 58 * s, cx + 13 * s, 84 * s], fill=0)
    m = np.asarray(im, np.float32) / 255; yy, xx = np.mgrid[0:h, 0:w]; g = 1.12 - .42 * (yy / h) + .16 * np.exp(-(((xx - w * .36) / (w * .2)) ** 2 + ((yy - h * .36) / (h * .12)) ** 2)); rgb = np.float32(col) * g[:, :, None]
    e = cv2.GaussianBlur(m, (0, 0), 4 * s); rgb = rgb * (.55 + .45 * np.clip((e - .5) * 2.4, 0, 1))[:, :, None] + 50 * np.clip(1 - np.abs(e - .62) * 9, 0, 1)[:, :, None] * (yy < h * .5)[:, :, None]
    o = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(o); q = .80; c2 = h / 2 + 8 * s
    d.line([(cx + (x - cx) * q, c2 + (y - c2) * q) for x, y in pts + pts[:1]], fill=(255, 246, 232, 235), width=int(4.5 * s), joint='curve')
    d.text((cx, h * .475), str(n), font=font(AN, 124 * s), fill=(255, 248, 236), anchor='mm'); a, b = (name.split(' ', 1) + [''])[:2]; t = b or a; f = font(BE, 46 * s)
    while d.textlength(t, font=f) > 150 * s: f = font(BE, f.size - 2 * s)
    d.text((cx, h * .665), t, font=f, fill=(255, 248, 236), anchor='mm'); return o.resize((w // s, h // s), Image.LANCZOS)
def key(s=3):   # brass key, hangs beside the fob
    w, h = 120 * s, 300 * s; im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); cx = w / 2; d.ellipse([cx - 44 * s, 10 * s, cx + 44 * s, 98 * s], fill=255); d.rectangle([cx - 11 * s, 90 * s, cx + 11 * s, 286 * s], fill=255); d.polygon([(cx - 11 * s, 286 * s), (cx + 11 * s, 286 * s), (cx, 298 * s)], fill=255)
    for y, L in ((178, 20), (200, 30), (222, 16), (244, 27), (264, 14)): d.rectangle([cx + 9 * s, y * s, cx + (11 + L) * s, (y + 13) * s], fill=255)
    d.ellipse([cx - 13 * s, 22 * s, cx + 13 * s, 48 * s], fill=0); m = np.asarray(im.filter(ImageFilter.GaussianBlur(.8 * s)), np.float32) / 255; e = cv2.GaussianBlur(m, (0, 0), 3 * s); xx = np.mgrid[0:h, 0:w][1] / w; g = .62 + .55 * np.clip((e - .5) * 2, 0, 1) - .35 * xx + .2 * noise(w, h, 40 * s, 90 * s, 5)
    return Image.fromarray(np.dstack([np.clip(np.float32([232, 186, 96]) * g[:, :, None], 0, 255), m * 255]).astype(np.uint8), 'RGBA').resize((w // s, h // s), Image.LANCZOS)
def lock(s=3):
    w, h = 190 * s, 240 * s; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.arc([42 * s, 12 * s, 148 * s, 150 * s], 180, 360, fill=(196, 202, 210, 255), width=22 * s); d.rectangle([42 * s, 78 * s, 64 * s, 124 * s], fill=(176, 182, 190, 255)); d.rectangle([126 * s, 78 * s, 148 * s, 124 * s], fill=(150, 156, 164, 255))
    d.rounded_rectangle([16 * s, 110 * s, 174 * s, 228 * s], 16 * s, fill=(222, 170, 62, 255)); d.rounded_rectangle([16 * s, 110 * s, 174 * s, 150 * s], 16 * s, fill=(244, 200, 98, 255)); d.ellipse([80 * s, 146 * s, 110 * s, 176 * s], fill=(38, 26, 12, 255)); d.polygon([(88 * s, 166 * s), (102 * s, 166 * s), (108 * s, 208 * s), (82 * s, 208 * s)], fill=(38, 26, 12, 255)); return im.resize((w // s, h // s), Image.LANCZOS)
bgr = lambda im: cv2.cvtColor(np.array(im), cv2.COLOR_RGBA2BGRA).astype(np.float32)
BW, BH = 2400, 1350; POS = [(420, 330), (940, 330), (1460, 330), (1980, 330), (680, 830), (1200, 830), (1720, 830)]   # hook points on the big board
FOB = [bgr(fob(i + 1, n, col=(196, 38, 48) if i < 6 else (24, 96, 104))) for i, n in enumerate(NAMES)]; KEY, LOCK = bgr(key()), bgr(lock())
def blit(o, sp, cx, cy, px, py, ang, s=1.0, sh=(10, 18)):   # sprite point (px,py) sits on (cx,cy)
    h, w = sp.shape[:2]; M = cv2.getRotationMatrix2D((px, py), ang, s); M[0, 2] += cx - px; M[1, 2] += cy - py; R = int(math.hypot(w, h) * s) + 40; x0, y0, x1, y1 = max(0, int(cx - R)), max(0, int(cy - R)), min(o.shape[1], int(cx + R)), min(o.shape[0], int(cy + R))
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0; p = sp.copy(); p[:, :, :3] *= p[:, :, 3:] / 255; r = cv2.warpAffine(p, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); a = r[:, :, 3:] / 255; roi = o[y0:y1, x0:x1]
    if sh: k = cv2.GaussianBlur(np.roll(np.roll(a[:, :, 0], sh[1], 0), sh[0], 1), (0, 0), 9); roi *= (1 - .55 * k)[:, :, None]
    o[y0:y1, x0:x1] = roi * (1 - a) + r[:, :, :3]
def plate(o, x, y, t):   # little brass name plate over the hook
    im = Image.new('RGBA', (330, 66), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([2, 2, 327, 63], 8, fill=(206, 170, 98, 255), outline=(120, 90, 40, 255), width=3); d.text((165, 34), t, font=font(BE, 44), fill=(48, 30, 12), anchor='mm'); blit(o, bgr(im), x, y, 165, 33, 0, 1, (3, 6))
def lamp(o, x, y, col, on):
    c = np.float32(col[::-1]); cv2.circle(o, (x, y), 24, (30, 30, 34), -1, cv2.LINE_AA); cv2.circle(o, (x, y), 18, tuple(float(v) for v in (c if on else c * .22)), -1, cv2.LINE_AA); cv2.circle(o, (x - 6, y - 6), 5, tuple(float(v) for v in (c * .4 + 150 if on else c * .22 + 40)), -1, cv2.LINE_AA)
    if on: x0, y0 = max(0, x - 150), max(0, y - 150); r = o[y0:y + 150, x0:x + 150]; yy, xx = np.mgrid[0:r.shape[0], 0:r.shape[1]]; r += (np.exp(-((xx - (x - x0)) ** 2 + (yy - (y - y0)) ** 2) / 3600) * .5)[:, :, None] * c
BASE = np.zeros((BH, BW, 3), np.float32); BASE[:] = wood(BW, BH)
_v = np.mgrid[0:BH, 0:BW]; LIGHT = (.40 + .95 * np.exp(-(((_v[1] / BW - .5) / .52) ** 2 + ((_v[0] / BH - .30) / .55) ** 2)))[:, :, None].astype(np.float32); BASE *= LIGHT
for x, y, w in ((0, 0, 1),): cv2.rectangle(BASE, (0, 0), (BW - 1, BH - 1), (14, 24, 44), 46)
for i, (x, y) in enumerate(POS): plate(BASE, x, y - 92, NAMES[i])
def board(t, done, lost, take=None, locked=True, swing=0, flash=None):
    o = BASE.copy()
    for i, (x, y) in enumerate(POS):
        cv2.ellipse(o, (x, y + 4), (17, 22), 0, 0, 360, (70, 100, 130), -1, cv2.LINE_AA); cv2.ellipse(o, (x, y), (11, 14), 0, 0, 360, (150, 200, 230), -1, cv2.LINE_AA)
        a = 2.0 * math.sin(t * 1.3 + i * 1.7) + (9 * math.exp(-t * 1.1) * math.sin(t * 6.2) if take == i else 0); s = .86
        if i in lost and i != take: blit(o, KEY, x, y, 60, 35, a * .7 - 14, s * .9)
        blit(o, KEY, x, y, 60, 35, a * .8 - 15, s * .9); blit(o, FOB[i], x, y + 4, 150, 71, a, s)
        on = i in done; lamp(o, x + 128, y - 6, (70, 235, 110) if on or i not in lost else (250, 50, 50), (on or i in lost) and not (flash == i and t < .55 and int(t * 9) % 2))
        if i in lost: k = 1 if flash != i else min(1, max(0, (t - .3) / .18)); c = (34, 34, 236); [cv2.line(o, (int(x - 105 * k), int(y + 165 - q * 120 * k)), (int(x + 105 * k), int(y + 165 + q * 120 * k)), c, 26, cv2.LINE_AA) for q in (1, -1)] if k > 0 else 0
        if i == 6 and locked: blit(o, LOCK, x + 4, y + 168, 95, 120, 3 * math.sin(t * 1.1), 1.05)
    return o
def cam(o, cx, cy, z):   # z = 1 shows the whole board width
    cw = BW / z; ch = cw * H / W; x = min(max(cx - cw / 2, 0), BW - cw); y = min(max(cy - ch / 2, 0), BH - ch); return cv2.warpAffine(o, np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]]), (W, H), flags=cv2.INTER_AREA if z < 1.2 else cv2.INTER_CUBIC)
E = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
VIG = 1 - .55 * np.clip((np.mgrid[0:H, 0:W][1] / W - .5) ** 2 * 2.4 + (np.mgrid[0:H, 0:W][0] / H - .5) ** 2 * 2, 0, 1).astype(np.float32)[:, :, None]
def go(i, zoom=2.35): x, y = POS[i]; return x, y + 120, zoom
C0 = (BW / 2, BH / 2 - 6, 1.02)
SC = {'intro': (3.4, dict(done=[], lost=[]), [C0, (BW / 2, BH / 2, 1.14)], None)}
for i in range(7): SC[f'to{i + 1}'] = (2.8, dict(done=[j for j in range(i) if j != 5], lost=[5] if i > 5 else []), [go(i - 1, 1.9) if i else C0, go(i)], i)
SC['lost'] = (2.4, dict(done=[0, 1, 2, 3, 4], lost=[5], flash=5), [go(5, 2.1), go(5, 2.35)], 5); SC['end'] = (3.6, dict(done=[0, 1, 2, 3, 4, 6], lost=[5], locked=False, flash=6), [go(6, 2.1), C0], None)
def render(name):
    d, st, (a, b), take = SC[name]; n = int(d * FPS); ps = None if STILL else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/rack_{name}.mp4'], stdin=subprocess.PIPE)
    for k in ([int(n * .8)] if STILL else range(n)):
        t = k / FPS; u = E(t / (d * .55)) if name != 'intro' else E(t / d); u = E((t - .7) / (d - 1.2)) if name == 'end' else u; c = [a[j] + (b[j] - a[j]) * u for j in range(3)]; f = cam(board(t, take=take, **st), *c) * VIG; f = np.clip(f + np.random.default_rng(k % 6).normal(0, 1.4, (H, W, 1)), 0, 255).astype(np.uint8)
        cv2.imwrite(f'{OUT}/rack_{name}.jpg', f, [1, 88]) if STILL else ps.stdin.write(f.tobytes())
    if ps: ps.stdin.close(); ps.wait()
if __name__ == '__main__':
    for i, s in enumerate(FOB): cv2.imwrite(f'{OUT}/fob_{i + 1}.png', s.astype(np.uint8))
    from multiprocessing import Pool
    with Pool(4) as p: p.map(render, list(SC))
