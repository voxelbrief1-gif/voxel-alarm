# vb_frames.py (Dec 17 night): frame checks shared by `vb_tools.py clean` (every second of a trailer) and the
# oneflow storyboard audit (3 frames of every planned cut). Catches what the Dec 17 QC found after the gate:
#   - trailer text / date / release cards ("On February 4", "Coming 2025", "Wishlist now") -> OCR + card shape
#   - upside-down / rotated shots (Baldur's Gate 3 at 0:48, the upside-down chair in Short 2) -> image model (CLIP)
# Everything here only marks moments as NOT usable; the engine then picks another moment of the SAME clip.
import os, re, shutil, subprocess, tempfile
import numpy as np
from PIL import Image

DATE_RX = re.compile(r'^(jan|feb|febr|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*$|'
                     r'^(coming|available|preorder|pre-order|wishlist|launch|launches|launching|release|releases|'
                     r'early|access|soon|edition|today|tomorrow|tbd|rated|esrb|pegi|demo|beta|season|'
                     r'20[0-9][0-9]|q[1-4]|[0-9]{1,2}(st|nd|rd|th))$', re.I)
TESS = shutil.which('tesseract')


def _words(fp, psm='11'):
    r = subprocess.run([TESS, fp, '-', '--psm', psm, 'tsv'], capture_output=True, text=True, timeout=120,
                       env=dict(os.environ, OMP_THREAD_LIMIT='1'))
    out = []
    for ln in r.stdout.splitlines()[1:]:
        c = ln.split('\t')
        if len(c) < 12 or not c[11].strip():
            continue
        try:
            out.append((re.sub(r'[^A-Za-z0-9-]', '', c[11]), float(c[10]), int(c[9])))
        except ValueError:
            pass
    return out


def text_kind(fp):
    """'' = no text; 'date' = a release/date/rating word; 'text' = other readable on-screen text"""
    H = Image.open(fp).size[1]; strong = weak = 0
    for w, conf, h in _words(fp):
        if len(w) >= 3 and conf >= 35 and DATE_RX.match(w):
            return 'date'
        if len(w) >= 3 and conf >= 70 and h >= 0.025 * H:
            strong += 1
        elif len(w) >= 2 and conf >= 60:
            weak += 1
    return 'text' if (strong >= 1 or weak >= 3) else ''


def card_shape(fp):
    """a title/date/logo card: mostly a flat background with one compact block of sharp shapes (text or a logo)"""
    import cv2
    g = np.asarray(Image.open(fp).convert('L').resize((320, 180)), np.float32)
    m = cv2.blur(g, (7, 7)); sd = np.sqrt(np.maximum(cv2.blur(g * g, (7, 7)) - m * m, 0))
    fm = sd < 4; flat = float(fm.mean())
    if flat < 0.70 or float(g[fm].std()) > 12:       # a card's background is ONE even colour (blurry footage is smooth but varied)
        return False, flat
    e = cv2.Canny(g.astype(np.uint8), 60, 160); ys, xs = np.nonzero(e)
    if len(xs) < 40:
        return False, flat                      # plain black/fade frame: the DARK check handles it
    bb = (xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1) / (320.0 * 180.0)
    return (bb < 0.6, flat) if flat <= 0.9 else (bb < 0.3, 1.0)   # flat 1.0 = logo/text alone on a plain screen


def text_enhanced(fp):
    """second OCR pass for card-like frames (thin/stylised trailer fonts): 2x size, black/white, both polarities"""
    import cv2
    g = np.asarray(Image.open(fp).convert('L'))
    g = cv2.resize(g, (g.shape[1] * 2, g.shape[0] * 2), interpolation=cv2.INTER_CUBIC)
    _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    td = tempfile.mkdtemp(prefix='vbf')
    try:
        for k, im in enumerate((b, 255 - b)):
            p = os.path.join(td, '%d.png' % k); Image.fromarray(im).save(p)
            for w, conf, h in _words(p, '11'):
                if len(w) >= 3 and ((conf >= 30 and DATE_RX.match(w)) or conf >= 55):
                    return True
    finally:
        shutil.rmtree(td, ignore_errors=True)
    return False


def bad_text(fp):
    """'' or the reason this frame must not be used (text/date/card)"""
    k = text_kind(fp)
    if k == 'date':
        return 'DATE/RELEASE CARD'
    if k:
        return 'ON-SCREEN TEXT'
    card, flat = card_shape(fp)
    if card and (flat >= 1.0 or text_enhanced(fp)):     # card shape alone is not enough (a dark shot with one light)
        return 'TEXT/LOGO CARD'
    return ''


class Flip:
    """upside-down detector. Real: CLIP (openai/clip-vit-base-patch32, Colab GPU) scores each frame against its own
    180-degree turn, so the picture's content cancels out; the clip's own frames calibrate the margin (trailers are
    mostly upright). Test stand-in: VB_FLIP_STUB = json {cid: [[from_s, to_s], ...]}. Any failure -> OFF with a printed
    reason, never a crash (text/date checks still run)."""
    UP = ['a photo', 'a screenshot of a video game', 'a normal upright picture']
    DOWN = ['an upside-down photo', 'an upside-down screenshot of a video game', 'a picture rotated 180 degrees']

    def __init__(self):
        self.ok, self.why, self.stub = False, '', None
        sp = os.environ.get('VB_FLIP_STUB')
        if sp:
            import json
            self.stub = json.load(open(sp)); self.ok = True; self.why = 'test stand-in'; return
        try:
            import torch
            from transformers import CLIPModel, CLIPProcessor
            self.torch = torch
            self.dev = 'cuda' if torch.cuda.is_available() else 'cpu'
            name = 'openai/clip-vit-base-patch32'
            self.m = CLIPModel.from_pretrained(name).to(self.dev).eval()
            self.p = CLIPProcessor.from_pretrained(name)
            with torch.no_grad():
                t = self.p(text=self.UP + self.DOWN, return_tensors='pt', padding=True).to(self.dev)
                f = self.m.get_text_features(**t); self.tf = f / f.norm(dim=-1, keepdim=True)
            self.ok = True; self.why = 'CLIP on ' + self.dev
        except Exception as e:                       # no model / no internet / no torch -> check is off, said loudly
            self.why = 'OFF (%s)' % str(e)[:120]

    def _s(self, imgs):
        torch = self.torch; out = []
        for i in range(0, len(imgs), 64):
            with torch.no_grad():
                x = self.p(images=imgs[i:i + 64], return_tensors='pt').to(self.dev)
                f = self.m.get_image_features(**x); f = f / f.norm(dim=-1, keepdim=True)
                lg = 100.0 * f @ self.tf.T
            n = len(self.UP)
            out += (lg[:, n:].mean(1) - lg[:, :n].mean(1)).cpu().tolist()
        return np.array(out)

    def scores(self, fps):
        """d per frame: > 0 looks upside-down, < 0 looks upright (difference to its own 180-degree turn)"""
        ims = [Image.open(f).convert('RGB') for f in fps]
        return self._s(ims) - self._s([im.rotate(180) for im in ims])

    def flags(self, cid, times, fps, margin=None):
        """bool per frame (True = upside-down) and the margin used. margin None = calibrate from these frames"""
        if not self.ok or not fps:
            return [False] * len(fps), None
        if self.stub is not None:
            rg = self.stub.get(cid, [])
            return [any(a <= t <= b for a, b in rg) for t in times], 9.9
        d = self.scores(fps)
        if margin is None:
            margin = float(-np.median(d)) if len(d) >= 20 else 2.0
        if margin < 0.5:                             # model can't tell this clip's orientation: don't guess
            return [False] * len(fps), margin
        return [bool(x > 0.3 * margin) for x in d], margin
