# Contact sheets of public first frames (Shorts) or thumbnails (longs) for our own private study: six per row, strong left, weak right. Nothing is committed.
import os, io, urllib.request, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
try: from PIL import Image, ImageDraw
except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pillow'], check=True); from PIL import Image, ImageDraw
O = '/tmp/fr'; os.makedirs(O, exist_ok=True)
def get(i, names):
    for n in names:
        try:
            b = urllib.request.urlopen(f'https://i.ytimg.com/vi/{i}/{n}.jpg', timeout=20).read()
            if len(b) > 2500: return Image.open(io.BytesIO(b)).convert('RGB'), n
        except Exception: pass
    return None, None
for tag, names, w, h in (('S', ('frame0',), 200, 356), ('S', ('oardefault', 'oar1'), 200, 356), ('O', ('frame0',), 200, 356), ('O', ('oar1',), 200, 356), ('O', ('oardefault',), 200, 356), ('L', ('maxresdefault', 'hq720', 'hqdefault'), 320, 180)):
    f = f'jobs/types/pairs_{tag}.txt'
    if not os.path.exists(f): continue
    rows = [l.strip().split('|') for l in open(f) if l.strip()]
    with ThreadPoolExecutor(12) as ex: im = list(ex.map(lambda r: get(r[0], names), rows))
    for p in range(0, len(rows), 24):
        W = Image.new('RGB', (6 * (w + 8), 4 * (h + 24)), '#111'); d = ImageDraw.Draw(W)
        for k, (r, (m, n)) in enumerate(list(zip(rows, im))[p:p + 24]):
            x, y = (k % 6) * (w + 8), (k // 6) * (h + 24)
            if m:
                s = max(w / m.width, h / m.height); m = m.resize((round(m.width * s), round(m.height * s))); a, b = (m.width - w) // 2, (m.height - h) // 2; W.paste(m.crop((a, b, a + w, b + h)), (x, y + 16))
            d.text((x + 2, y + 2), f'{r[1]} {r[3]} {r[2]} {r[0][:4]}', fill='#7f7' if r[1] == 'WIN' else '#f77')
        W.save(f'{O}/{tag}_{names[0]}_{p // 24 + 1}.jpg', quality=90)
print(os.listdir(O))
