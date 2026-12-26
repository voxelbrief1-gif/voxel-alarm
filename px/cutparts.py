"""cutparts.py WORK LONG.mp4 : the finished long as parts. spec keys: part_starts = first line of parts 2.., part_ends = 'SMALL|BIG' per part.
Nothing is cut out; each part gets 2 s more: its last picture goes dark, the line comes up, music only (from bed.wav, same track running on)."""
import sys, json, os, subprocess as sp, wave, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, LONG = sys.argv[1], sys.argv[2]; ONLY = int(sys.argv[3]) if len(sys.argv) > 3 else 0; g = 1.0; S = json.load(open(W + '/spec.json')); T = json.load(open(W + '/out/timing.json')); OUT = W + '/out'; FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts/')
st = [0.0] + [min(a for a, b, i in T['shots'] if i == k) for k in S['part_starts']] + [T['total']]; E = 2.0
def rd(p): w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels()).mean(1); return x, w.getframerate()
mix, sr = rd(OUT + '/mix.wav'); bed, sb = rd(W + '/bed.wav'); rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1))
ff = lambda *a: sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *map(str, a)], check=True)
for k, q in enumerate(S['part_ends']):
    a, b = st[k], st[k + 1]; n = f'PX_Part{k + 1}'
    if ONLY and k + 1 != ONLY: continue
    for back in (.12, .3, .6, 1.):   # the picture track can end a few frames before the sound
        ff('-ss', f'{b - back:.3f}', '-i', LONG, '-frames:v', 1, f'{W}/l{k}.png')
        if os.path.exists(f'{W}/l{k}.png'): break
    im = Image.open(f'{W}/l{k}.png').convert('RGB'); w, h = im.size
    base = im.filter(ImageFilter.GaussianBlur(16)); s, t = q.split('|'); L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f1 = ImageFont.truetype(FD + 'Anton-Regular.ttf', 104); z = 210
    while ImageFont.truetype(FD + 'Anton-Regular.ttf', z).getlength(t) > w * .86: z -= 6
    f2 = ImageFont.truetype(FD + 'Anton-Regular.ttf', z); x = f1.getlength(s); d.rectangle([w / 2 - x / 2 - 34, h * .27 - 82, w / 2 + x / 2 + 34, h * .27 + 82], fill=(255, 255, 255, 255)); d.text((w / 2, h * .27), s, font=f1, fill=(0, 0, 0, 255), anchor='mm')
    d.text((w / 2, h * .56), t, font=f2, fill=(255, 214, 10, 255), stroke_width=12, stroke_fill=(0, 0, 0, 255), anchor='mm')
    p = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', f'{W}/e{k}.mp4'], stdin=sp.PIPE); A = np.float32(im); B = np.float32(base) * .34; Z = np.float32(L); al = Z[:, :, 3:] / 255
    for i in range(int(E * 30)):
        u = min(1, i / 7); o = A * (1 - u) + B * u; v = min(1, max(0, (i - 4) / 5)); o = o * (1 - al * v) + Z[:, :, :3] * al * v; p.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    last = k == len(S['part_ends']) - 1; i1 = int((b - (8 if last else 0)) * sb); g = rms(mix[int((b - .5) * sr):int((b - .05) * sr)]) / max(30, rms(bed[int((b - .5) * sb):int((b - .05) * sb)])) if not last else g
    y = bed[i1:i1 + int(E * sb)] * min(g, 1.0); y = np.concatenate([y, np.zeros(int(E * sb) - len(y))]); m = int(.9 * sb); y[-m:] *= np.linspace(1, 0, m); o = wave.open(f'{W}/e{k}.wav', 'wb'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sb); o.writeframes(np.clip(y, -32000, 32000).astype(np.int16).tobytes()); o.close()
    ff('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', LONG, '-i', f'{W}/e{k}.mp4', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', OUT + '/mix.wav', '-i', f'{W}/e{k}.wav', '-filter_complex', '[0:v]setsar=1,fps=30,format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]setsar=1,fps=30,format=yuv420p[b];[a][b]concat=n=2:v=1[v];[2:a]aresample=48000,aformat=channel_layouts=stereo[c];[3:a]aresample=48000,aformat=channel_layouts=stereo[d];[c][d]concat=n=2:v=0:a=1[s]', '-map', '[v]', '-map', '[s]', '-c:v', 'libx264', '-preset', 'fast', '-crf', 18, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{OUT}/{n}.mp4')
    print(n, round(a, 2), round(b, 2), 'len', round(b - a + E, 1), 'MB', os.path.getsize(f'{OUT}/{n}.mp4') // 1000000, 'bed gain', round(g, 2))
