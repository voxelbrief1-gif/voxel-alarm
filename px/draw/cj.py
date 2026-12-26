"""Two own drawings for CJ's last scene: the gold record on the wall, and the open door he walks out of.   cj.py OUTDIR [still]"""
import sys, math, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; STILL = 'still' in sys.argv; os.makedirs(OUT, exist_ok=True); W, H, FPS = 1920, 1080, 30
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../fonts/'); E = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
def noise(w, h, s, seed): r = np.random.default_rng(seed); return cv2.resize(r.random((int(h / s) + 3, int(w / s) + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def goldbase():
    o = np.zeros((H, W, 3), np.float32); o[:] = (44, 58, 92); st = ((xx // 96) % 2)[:, :, None]; o *= 1 - .14 * st; o *= (.8 + .3 * noise(W, H, 160, 1))[:, :, None]
    cv2.rectangle(o, (560 + 26, 90 + 34), (1360 + 26, 990 + 34), (12, 14, 20), -1); o = cv2.GaussianBlur(o, (0, 0), 5)
    cv2.rectangle(o, (560, 90), (1360, 990), (34, 52, 78), -1); cv2.rectangle(o, (582, 112), (1338, 968), (60, 92, 130), 6); cv2.rectangle(o, (600, 130), (1320, 950), (20, 18, 20), -1)
    im = Image.fromarray(np.uint8(np.clip(o, 0, 255))[:, :, ::-1]); d = ImageDraw.Draw(im); d.rounded_rectangle([760, 836, 1160, 922], 8, fill=(196, 158, 70)); d.text((960, 879), 'GOLD RECORD', font=ImageFont.truetype(FD + 'BebasNeue-Regular.ttf', 66), fill=(38, 28, 10), anchor='mm'); return np.float32(im)[:, :, ::-1].copy()
GB = goldbase(); R = np.hypot(xx - 960, yy - 480); A = np.arctan2(yy - 480, xx - 960)
def gold(t):
    o = GB.copy(); sh = .5 + .5 * np.cos(2 * (A - 1.1 * t * .5 - .6)); sh = sh ** 6; gr = .88 + .12 * np.sin(R * 1.9); c = np.float32([44, 158, 226])[None, None] * ((.42 + .75 * sh) * gr)[:, :, None]; m = np.clip((322 - R), 0, 1)[:, :, None]; o = o * (1 - m) + c * m
    m = np.clip(112 - R, 0, 1)[:, :, None]; o = o * (1 - m) + np.float32([40, 30, 150]) * (.7 + .3 * sh)[:, :, None] * m; m = np.clip(14 - R, 0, 1)[:, :, None]; o = o * (1 - m) + 12 * m
    o += (np.exp(-(((xx - yy * .5) - (-300 + 900 * t)) / 90) ** 2) * 46 * ((xx > 600) & (xx < 1320) & (yy > 130) & (yy < 950)))[:, :, None]; z = 1.0 + .05 * t / 4; M = np.float32([[z, 0, 960 * (1 - z)], [0, z, 520 * (1 - z)]]); return cv2.warpAffine(o, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def sky(w, h): g = np.linspace(0, 1, h)[:, None, None]; o = np.float32([150, 92, 70]) * (1 - g) + np.float32([70, 150, 250]) * g; o = np.repeat(o, w, 1).astype(np.float32); y, x = np.mgrid[0:h, 0:w]; o += (np.exp(-(((x - w * .6) / 120) ** 2 + ((y - h * .62) / 120) ** 2)) * 130)[:, :, None]; return o
def street():   # what stands behind the door: evening sky, roofs, palms, road
    w, h = 620, 900; o = sky(w, h); g = int(h * .70); im = Image.fromarray(np.uint8(np.clip(o, 0, 255))[:, :, ::-1]); d = ImageDraw.Draw(im)
    for x, ww, hh in ((-20, 210, 120), (170, 150, 90), (400, 260, 130)): d.polygon([(x, g), (x, g - hh), (x + ww / 2, g - hh - 60), (x + ww, g - hh), (x + ww, g)], fill=(52, 34, 46))
    for px, ph in ((130, 420), (352, 330), (520, 470)):
        d.line([(px, g), (px + 14, g - ph)], fill=(36, 24, 34), width=11)
        for a in range(0, 360, 40): r = math.radians(a); q = [(px + 14 + math.cos(r) * k * 78, g - ph + math.sin(r) * k * 40 + 44 * k * k) for k in np.linspace(0, 1, 8)]; d.line(q, fill=(34, 30, 34), width=9)
    d.rectangle([0, g, w, h], fill=(96, 70, 72)); d.polygon([(w * .5 - 40, g), (w * .5 + 40, g), (w + 160, h), (-160, h)], fill=(60, 50, 60)); return np.float32(im)[:, :, ::-1].copy()
SB = street(); X0, Y0, DW, DH = 690, 90, 540, 860
def man(d, x, y, s, ph):   # from behind: hoodie, jeans, walking
    c = (14, 12, 16); hip, sh = y - 150 * s, y - 330 * s; sw = 26 * math.sin(ph)
    for k in (-1, 1): a = sw * k * s; d.line([(x + 18 * k * s, hip), (x + 20 * k * s + a * .4, hip + 76 * s), (x + 20 * k * s, y - max(0, a) * .8)], fill=c, width=int(38 * s), joint='curve'); d.ellipse([x + 20 * k * s - 24 * s, y - max(0, a) * .8 - 14 * s, x + 20 * k * s + 24 * s, y - max(0, a) * .8 + 12 * s], fill=c); d.line([(x + 48 * k * s, sh + 26 * s), (x + 66 * k * s, sh + 104 * s), (x + 60 * k * s - a * .5, sh + 186 * s)], fill=c, width=int(23 * s), joint='curve')
    d.rounded_rectangle([x - 50 * s, sh, x + 50 * s, hip + 26 * s], int(34 * s), fill=c); d.ellipse([x - 34 * s, sh - 82 * s, x + 34 * s, sh + 6 * s], fill=c); d.rectangle([x - 18 * s, sh - 20 * s, x + 18 * s, sh + 14 * s], fill=c)
def door(t):
    o = np.zeros((H, W, 3), np.float32); o[:] = (30, 24, 26); o *= (.8 + .4 * noise(W, H, 200, 3))[:, :, None]; fl = yy > 950; o[fl] = np.float32([22, 26, 40]); op = E((t - .3) / 1.1); k = 1 - .82 * op
    g = np.clip(1 - np.abs(xx - 960) / (300 + 1.6 * np.clip(yy - 950, 0, 999) + 200), 0, 1) * fl * op; o += g[:, :, None] * np.float32([40, 96, 170]) * 1.1; o += (np.exp(-(((xx - 960) / 560) ** 2 + ((yy - 520) / 560) ** 2)) * 70 * op)[:, :, None] * np.float32([.35, .7, 1.1])
    v = cv2.resize(SB, (DW, DH)); im = Image.fromarray(np.uint8(np.clip(v, 0, 255))[:, :, ::-1]); d = ImageDraw.Draw(im); u = E((t - 1.0) / 4.6) if t > 1 else 0; s = 1.75 - 1.28 * u; man(d, DW * (.5 + .04 * u), DH * (1.02 - .30 * u), s, t * 7.2); o[Y0:Y0 + DH, X0:X0 + DW] = np.float32(im)[:, :, ::-1]
    e = int(DW * k); cv2.rectangle(o, (X0, Y0), (X0 + e, Y0 + DH), (40, 50, 72), -1)
    if e > 60:
        for a, b in ((.08, .46), (.54, .94)): cv2.rectangle(o, (X0 + int(e * .14), Y0 + int(DH * a)), (X0 + int(e * .84), Y0 + int(DH * b)), (30, 38, 56), 7)
    cv2.circle(o, (X0 + int(e * .92), Y0 + int(DH * .52)), 11, (60, 170, 220), -1, cv2.LINE_AA)
    cv2.rectangle(o, (X0 - 16, Y0 - 16), (X0 + DW + 16, Y0 + DH), (64, 78, 104), 32); z = 1.10 + .14 * E(t / 7); M = np.float32([[z, 0, 960 * (1 - z)], [0, z, 560 * (1 - z)]]); return cv2.warpAffine(o, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def render(a):
    n, f, d = a; N = int(d * FPS); p = None if STILL else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/fb_{n}.mp4'], stdin=subprocess.PIPE)
    for i in ([int(N * .3), int(N * .55), N - 2] if STILL else range(N)):
        o = np.clip(f(i / FPS) + np.random.default_rng(i % 6).normal(0, 1.4, (H, W, 1)), 0, 255).astype(np.uint8)
        cv2.imwrite(f'{OUT}/fb_{n}_{i}.jpg', o) if STILL else p.stdin.write(o.tobytes())
    if p: p.stdin.close(); p.wait()
if __name__ == '__main__':
    for a in (('gold', gold, 4.0), ('door', door, 7.0)): render(a)
