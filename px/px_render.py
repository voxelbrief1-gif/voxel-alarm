#!/usr/bin/env python3
"""Playnox Cheat Sheet renderer (graphics-first Shorts, CPU only).

Usage: python px_render.py spec.json out.mp4
Spec keys:
  w,h,fps            default 1080,1920,30
  audio              voice-over wav (optional; silent if missing)
  music              optional music bed (mixed -18 dB under VO)
  bg                 list of {"src": file, "ss": start_s, "dur": s} (CC BY clips, already trimmed)
                     or empty -> animated dark placeholder
  headline           [line1, line2] shown 0..hook_end (line2 yellow)
  hook_end           seconds
  card               {"title": str, "rows": [{"name": str, "seq": [tokens]}]}
  lines              [{"t0","t1","text","key"(yellow word, optional),"show":{...}}]
                     show.type: card | tooltip | stat | money | text | none
  save_at            second where the silent SAVE THIS pop-up shows (1.6 s)
Overlay frames are drawn with Pillow and composited by ffmpeg over the background.
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KIT = os.path.dirname(os.path.abspath(__file__))
FONT_BIG = os.path.join(KIT, "fonts", "Anton-Regular.ttf")
FONT_UI = os.path.join(KIT, "fonts", "BebasNeue-Regular.ttf")
FONT_ROUND = os.path.join(KIT, "fonts", "Fredoka.ttf")
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        if path == FONT_ROUND:
            try:
                f.set_variation_by_name("Bold")
            except Exception:
                pass
        _fc[k] = f
    return _fc[k]


WHITE = (255, 255, 255, 255)
YELLOW = (255, 214, 10, 255)
RED = (235, 38, 38, 255)
GREEN = (60, 220, 90, 255)
PANEL = (10, 12, 18, 215)
PANEL_LINE = (255, 214, 10, 255)
PINK = (255, 60, 140, 255)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pop(t, t0, d=0.18):
    """scale factor for a pop-in at t0"""
    if t < t0:
        return 0.0
    x = (t - t0) / d
    if x >= 1:
        return 1.0
    return 1.0 + 0.12 * math.sin(math.pi * x) if x > 0.6 else ease(x / 0.6) * 1.08


def text_stroke(draw, xy, txt, f, fill, stroke=8, anchor="mm"):
    draw.text(xy, txt, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))


# ---------- button / d-pad chips ----------
ARROWS = {"U": 0, "R": 90, "D": 180, "L": 270}
FACE = {"X": ((90, 150, 255, 255), "x"), "O": ((255, 80, 80, 255), "o"),
        "SQ": ((255, 120, 220, 255), "sq"), "TRI": ((70, 220, 160, 255), "tri")}


def chip(tok, size, lit):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bg = (255, 214, 10, 255) if lit else (40, 44, 56, 255)
    fg = (0, 0, 0, 255) if lit else WHITE
    d.rounded_rectangle([2, 2, size - 3, size - 3], radius=size // 4, fill=bg, outline=(0, 0, 0, 255), width=3)
    c = size / 2
    r = size * 0.28
    if tok in ARROWS:
        a = math.radians(ARROWS[tok])
        pts = []
        for ang, rad in ((0, r), (140, r * 0.9), (220, r * 0.9)):
            th = a + math.radians(ang) - math.pi / 2
            pts.append((c + rad * math.cos(th), c + rad * math.sin(th)))
        d.polygon(pts, fill=fg)
    elif tok in FACE:
        col, shape = FACE[tok]
        col = fg if lit else col
        w = max(3, size // 14)
        if shape == "x":
            d.line([c - r, c - r, c + r, c + r], fill=col, width=w)
            d.line([c - r, c + r, c + r, c - r], fill=col, width=w)
        elif shape == "o":
            d.ellipse([c - r, c - r, c + r, c + r], outline=col, width=w)
        elif shape == "sq":
            d.rectangle([c - r, c - r, c + r, c + r], outline=col, width=w)
        else:
            d.polygon([(c, c - r), (c + r, c + r * 0.8), (c - r, c + r * 0.8)], outline=col, width=w)
    else:  # L1 R2 etc.
        d.text((c, c + 2), tok, font=font(FONT_UI, int(size * 0.5)), fill=fg, anchor="mm")
    return im


# ---------- cheat card ----------
def draw_card(canvas, spec, t, show, t_line0):
    card = spec["card"]
    W = spec["w"]
    rows = card["rows"]
    upto = show.get("upto", len(rows) - 1)
    active = show.get("active", None)
    x0, y0, cw = 70, int(spec["h"] * 0.47), W - 140 - 120  # keep right ~120 px free for Shorts buttons
    row_h = 156
    shown = min(upto, len(rows) - 1) + 1
    ch = 110 + row_h * shown + 14
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=26, fill=PANEL, outline=PANEL_LINE, width=5)
    d.rectangle([x0 + 5, y0 + 5, x0 + cw - 5, y0 + 95], fill=(255, 214, 10, 235))
    d.text((x0 + cw / 2, y0 + 52), card["title"], font=font(FONT_BIG, 62), fill=(0, 0, 0, 255), anchor="mm")
    for i, row in enumerate(rows):
        if i > upto:
            break
        ry = y0 + 108 + i * row_h
        dx = 0
        if i == upto and show.get("animate", True):
            dx = int((1 - ease((t - t_line0) / 0.25)) * -80)
        is_act = (active == i)
        if is_act:
            d.rounded_rectangle([x0 + 12 + dx, ry, x0 + cw - 12 + dx, ry + row_h - 10], radius=16,
                                fill=(255, 214, 10, 60), outline=YELLOW, width=3)
        d.text((x0 + 32 + dx, ry + 34), row["name"], font=font(FONT_BIG, 46),
               fill=YELLOW if is_act else WHITE, anchor="lm")
        seq = row["seq"]
        avail = cw - 64
        csz = min(66, int(avail / max(1, len(seq))) - 6)
        sx = x0 + 32 + dx
        lit_n = len(seq)
        if is_act:
            lit_n = int((t - t_line0) / 0.18) + 1
        for j, tok in enumerate(seq):
            canvas.alpha_composite(chip(tok, csz, is_act and j < lit_n), (int(sx + j * (csz + 6)), int(ry + 66)))
    return (x0, y0, cw, ch)


def draw_tooltip(canvas, spec, t, show, t_line0):
    W, H = spec["w"], spec["h"]
    s = ease((t - t_line0) / 0.2)
    bw, x0 = W - 260, 90
    y0 = int(H * 0.50)
    d = ImageDraw.Draw(canvas)
    lines = show.get("body", [])
    bh = 120 + 70 * len(lines)
    off = int((1 - s) * 40)
    d.rounded_rectangle([x0, y0 + off, x0 + bw, y0 + bh + off], radius=18, fill=PANEL, outline=YELLOW, width=4)
    d.text((x0 + 36, y0 + 60 + off), show.get("title", ""), font=font(FONT_BIG, 56), fill=YELLOW, anchor="lm")
    for i, ln in enumerate(lines):
        d.text((x0 + 36, y0 + 130 + i * 70 + off), ln, font=font(FONT_UI, 58), fill=WHITE, anchor="lm")
    if show.get("warn"):
        draw_arrow(canvas, (x0 + bw - 40, y0 - 20 + off), t, t_line0)


def draw_stat(canvas, spec, t, show, t_line0):
    W, H = spec["w"], spec["h"]
    d = ImageDraw.Draw(canvas)
    x0, y0, bw = 90, int(H * 0.52), W - 300
    for i, (label, frm, to) in enumerate(show["bars"]):
        y = y0 + i * 150
        v = frm + (to - frm) * ease((t - t_line0 - 0.15 * i) / 0.6)
        d.text((x0, y), label, font=font(FONT_BIG, 50), fill=WHITE, anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0, 255))
        d.rounded_rectangle([x0, y + 40, x0 + bw, y + 90], radius=12, fill=(20, 20, 26, 220), outline=(0, 0, 0, 255), width=3)
        col = GREEN if to >= frm else RED
        d.rounded_rectangle([x0 + 4, y + 44, x0 + 4 + max(8, int((bw - 8) * v)), y + 86], radius=10, fill=col)


def draw_money(canvas, spec, t, show, t_line0):
    W, H = spec["w"], spec["h"]
    d = ImageDraw.Draw(canvas)
    v = show["from"] + (show["to"] - show["from"]) * ease((t - t_line0) / max(0.3, show.get("secs", 1.0)))
    txt = "$" + f"{int(v):,}"
    sc = pop(t, t_line0)
    f = font(FONT_BIG, max(10, int(150 * sc)))
    text_stroke(d, (W / 2 - 50, int(H * 0.58)), txt, f, GREEN, stroke=10)
    if show.get("label"):
        text_stroke(d, (W / 2 - 50, int(H * 0.58) + 120), show["label"], font(FONT_BIG, 60), WHITE, stroke=6)


def draw_bigtext(canvas, spec, t, show, t_line0):
    W, H = spec["w"], spec["h"]
    d = ImageDraw.Draw(canvas)
    sc = pop(t, t_line0)
    for i, ln in enumerate(show["lines"]):
        col = YELLOW if i == show.get("yellow", 1) else WHITE
        f = font(FONT_BIG, max(10, int(110 * sc)))
        text_stroke(d, (W / 2 - 50, int(H * 0.56) + i * 130), ln, f, col, stroke=10)


def draw_arrow(canvas, tip, t, t0, angle=135):
    """red arrow pointing at tip; bobs a little"""
    d = ImageDraw.Draw(canvas)
    bob = 12 * math.sin((t - t0) * 9)
    a = math.radians(angle)
    L = 170
    tx, ty = tip[0] + bob * math.cos(a), tip[1] + bob * math.sin(a)
    bx, by = tx + L * math.cos(a), ty + L * math.sin(a)
    d.line([bx, by, tx + 40 * math.cos(a), ty + 40 * math.sin(a)], fill=(0, 0, 0, 255), width=34)
    d.line([bx, by, tx + 40 * math.cos(a), ty + 40 * math.sin(a)], fill=RED, width=24)
    p = math.radians(28)
    pts = [(tx, ty), (tx + 70 * math.cos(a + p), ty + 70 * math.sin(a + p)), (tx + 70 * math.cos(a - p), ty + 70 * math.sin(a - p))]
    d.polygon(pts, fill=RED, outline=(0, 0, 0, 255))


# ---------- captions: 1-3 words, one yellow keyword ----------
def build_caption_chunks(lines, maxw=3):
    chunks = []
    for ln in lines:
        words = ln["text"].split()
        if not words:
            continue
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= maxw or len(" ".join(cur)) > 14 or w[-1] in ",.!?":
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        weights = [sum(len(w) + 2 for w in g) for g in groups]
        tot = sum(weights)
        t = ln["t0"]
        span = ln["t1"] - ln["t0"]
        for g, wgt in zip(groups, weights):
            dur = span * wgt / tot
            chunks.append({"t0": t, "t1": t + dur, "words": g, "key": ln.get("key", "").upper()})
            t += dur
    return chunks


def draw_caption_round(canvas, spec, chunk, t):
    W, H = spec["w"], spec["h"]
    sc = pop(t, chunk["t0"], 0.10)
    f = font(FONT_ROUND, max(10, int(spec.get("caption_size", 112) * sc)))
    txt = " ".join(w.strip() for w in chunk["words"])
    x, y = (W - 120) / 2, int(H * spec.get("caption_y", 0.20))
    bb = ImageDraw.Draw(canvas).textbbox((x, y), txt, font=f, anchor="mm")
    pad = 30
    bw, bh = int(bb[2] - bb[0]) + 2 * pad, int(bb[3] - bb[1]) + 2 * pad
    sh = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((bw / 2 + 6, bh / 2 + 8), txt, font=f, fill=(0, 0, 0, 200), anchor="mm")
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (max(0, int(x - bw / 2)), max(0, int(y - bh / 2))))
    ImageDraw.Draw(canvas).text((x, y), txt, font=f, fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, 255))


def draw_payoff(canvas, spec, t):
    """big 2-colour heavy text over the first seconds (Viceprint 'GET RIPPED!')"""
    po = spec.get("payoff")
    if not po or not (po.get("t0", 0) <= t < po["t1"]):
        return
    W, H = spec["w"], spec["h"]
    d = ImageDraw.Draw(canvas)
    sc = pop(t, po.get("t0", 0), 0.15)
    f = font(FONT_BIG, max(10, int(po.get("size", 150) * sc)))
    a, b = po["text"]
    wa, wb = d.textlength(a + " ", font=f), d.textlength(b, font=f)
    x = (W - 120) / 2 - (wa + wb) / 2
    y = int(H * po.get("y", 0.30))
    col = tuple(po.get("color", [60, 255, 60])) + (255,)
    d.text((x, y), a, font=f, fill=WHITE, anchor="lm", stroke_width=12, stroke_fill=(0, 0, 0, 255))
    d.text((x + wa, y), b, font=f, fill=col, anchor="lm", stroke_width=12, stroke_fill=(0, 0, 0, 255))


def draw_caption(canvas, spec, chunk, t):
    W, H = spec["w"], spec["h"]
    d = ImageDraw.Draw(canvas)
    sc = pop(t, chunk["t0"], 0.12)
    f = font(FONT_BIG, max(10, int(104 * sc)))
    words = [w.upper().strip() for w in chunk["words"]]
    clean = [w.strip(",.!?\"'") for w in words]
    total = sum(d.textlength(w + " ", font=f) for w in words)
    x = (W - 120) / 2 - total / 2  # centred in the area left of the Shorts buttons
    y = int(H * spec.get("caption_y", 0.38))
    for w, c in zip(words, clean):
        col = YELLOW if chunk["key"] and c == chunk["key"] else WHITE
        d.text((x, y), w, font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0, 255))
        x += d.textlength(w + " ", font=f)


def draw_headline(canvas, spec, t):
    W, H = spec["w"], spec["h"]
    d = ImageDraw.Draw(canvas)
    l1, l2 = spec["headline"]
    text_stroke(d, ((W - 120) / 2, int(H * 0.17)), l1.upper(), font(FONT_BIG, 92), WHITE, stroke=9)
    text_stroke(d, ((W - 120) / 2, int(H * 0.17) + 112), l2.upper(), font(FONT_BIG, 104), YELLOW, stroke=10)


def draw_save(canvas, spec, t):
    W, H = spec["w"], spec["h"]
    s0 = spec["save_at"]
    if not (s0 <= t < s0 + 1.6):
        return
    sc = pop(t, s0, 0.2)
    d = ImageDraw.Draw(canvas)
    bw, bh = int(430 * sc), int(120 * sc)
    cx, cy = (W - 120) / 2, int(H * 0.29)
    if bw < 20:
        return
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=24, fill=PINK, outline=(0, 0, 0, 255), width=5)
    d.text((cx, cy), "SAVE THIS", font=font(FONT_BIG, max(10, int(72 * sc))), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 255))


def render_overlay(spec, t, chunks):
    W, H = spec["w"], spec["h"]
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # top/bottom gradient for legibility
    if spec.get("layout") != "band":
        canvas.alpha_composite(spec["_grad"])
    if t < spec.get("hook_end", 0):
        draw_headline(canvas, spec, t)
    cur = None
    for ln in spec["lines"]:
        if ln["t0"] <= t < ln["t1"]:
            cur = ln
            break
    if cur is None and spec["lines"] and t >= spec["lines"][-1]["t1"]:
        cur = spec["lines"][-1]
    if cur:
        show = cur.get("show", {"type": "none"})
        typ = show.get("type", "none")
        if typ == "card":
            box = draw_card(canvas, spec, t, show, cur["t0"])
            if show.get("arrow"):
                draw_arrow(canvas, (box[0] + box[2] - 10, box[1] + 140 + show.get("active", 0) * 156), t, cur["t0"], angle=-30)
        elif typ == "tooltip":
            draw_tooltip(canvas, spec, t, show, cur["t0"])
        elif typ == "stat":
            draw_stat(canvas, spec, t, show, cur["t0"])
        elif typ == "money":
            draw_money(canvas, spec, t, show, cur["t0"])
        elif typ == "text":
            draw_bigtext(canvas, spec, t, show, cur["t0"])
    draw_payoff(canvas, spec, t)
    po = spec.get("payoff")
    if spec.get("caption_style") != "none" and not (po and po.get("t0", 0) <= t < po["t1"]):
        for ch in chunks:
            if ch["t0"] <= t < ch["t1"]:
                (draw_caption_round if spec.get("caption_style") == "round" else draw_caption)(canvas, spec, ch, t)
                break
    if spec.get("handle"):
        ImageDraw.Draw(canvas).text(((W - 120) / 2, int(H * spec.get("handle_y", 0.105))), spec["handle"],
                                    font=font(FONT_ROUND, 38), fill=(255, 255, 255, 200), anchor="mm")
    if "save_at" in spec:
        draw_save(canvas, spec, t)
    return canvas


def make_grad(W, H):
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if y < H * 0.28:
            a = int(150 * (1 - y / (H * 0.28)))
        elif y > H * 0.80:
            a = int(140 * (y - H * 0.80) / (H * 0.20))
        g.putpixel((0, y), a)
    g = g.resize((W, H))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.putalpha(g)
    return im


def audio_len(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def build_bg(spec, dur, tmp):
    """concat trimmed CC clips -> 9:16 cover crop, slight darken + slow push-in. Placeholder if none."""
    W, H, fps = spec["w"], spec["h"], spec["fps"]
    out = os.path.join(tmp, "bg.mp4")
    clips = spec.get("bg") or []
    if not clips:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                        f"gradients=s={W}x{H}:c0=0x101425:c1=0x2a1440:x0=0:y0=0:x1={W}:y1={H}:speed=0.01:d={dur}:r={fps}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], check=True)
        return out
    parts = []
    for i, c in enumerate(clips):
        p = os.path.join(tmp, f"bg{i}.mp4")
        if spec.get("layout") == "band":
            bh, by = spec.get("band_h", 1215), spec.get("band_y", 250)
            if spec.get("band_fit") or c.get("fit"):
                # whole 16:9 frame (split-screen races, HUD on the edges), a little zoom, centred in the band
                z = spec.get("band_zoom", 1.12)
                fw = int(W * z) // 2 * 2
                fh = int(fw * 9 / 16) // 2 * 2
                fy = by + (bh - fh) // 2
                vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,"
                      f"eq=brightness=-0.12[bg];[b]scale={fw}:{fh},crop={W}:{fh}[fg];[bg][fg]overlay=0:{fy},fps={fps},setsar=1,"
                      f"tpad=stop_mode=clone:stop_duration=10")
            else:
                vf = (f"split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,"
                      f"eq=brightness=-0.12[bg];[b]scale=-2:{bh},crop={W}:{bh}[fg];[bg][fg]overlay=0:{by},fps={fps},setsar=1,tpad=stop_mode=clone:stop_duration=10")
        else:
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"zoompan=z='min({spec.get('zoom0', 1.0)}+0.0012*on,{spec.get('zoom0', 1.0) + 0.10})':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps={fps},"
                  f"eq=brightness=-0.06:saturation=1.1,setsar=1,tpad=stop_mode=clone:stop_duration=10")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(c.get("ss", 0)), "-i", c["src"], "-t", str(c["dur"]),
                        "-an", "-vf", vf, "-r", str(fps), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-pix_fmt", "yuv420p", p], check=True)
        parts.append(p)
    lst = os.path.join(tmp, "bg.txt")
    with open(lst, "w") as fh:
        fh.write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    return out


def main():
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    spec.setdefault("w", 1080); spec.setdefault("h", 1920); spec.setdefault("fps", 30)
    W, H, fps = spec["w"], spec["h"], spec["fps"]
    audio = spec.get("audio")
    if audio and not os.path.isabs(audio):
        audio = os.path.join(base, audio)
    for c in spec.get("bg") or []:
        if not os.path.isabs(c["src"]):
            c["src"] = os.path.join(base, c["src"])
    dur = spec.get("duration") or (audio_len(audio) + 0.3 if audio and os.path.exists(audio) else spec["lines"][-1]["t1"] + 0.5)
    tmp = os.path.abspath(out) + ".tmp"
    os.makedirs(tmp, exist_ok=True)
    bg = build_bg(spec, dur, tmp)
    spec["_grad"] = make_grad(W, H)
    chunks = build_caption_chunks(spec["lines"], spec.get("caption_words", 3))
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", bg,
           "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
    if audio and os.path.exists(audio):
        cmd += ["-i", audio]
        amap = ["-map", "2:a", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo"]
        amap = ["-map", "2:a", "-c:a", "aac", "-b:a", "128k"]
    cmd += ["-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]"] + amap
    cmd += ["-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(fps),
            "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(math.ceil(dur * fps))
    for i in range(n):
        frame = render_overlay(spec, i / fps, chunks)
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    p.wait()
    if p.returncode:
        sys.exit("ffmpeg failed")
    print("OK", out, f"{dur:.2f}s", n, "frames")


if __name__ == "__main__":
    main()
