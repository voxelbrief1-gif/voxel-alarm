# Thumbnails for a Playnox long: A = made-up A.I. host (cut out) + game frame + 2-line text, B = game frame + text. 1280x720.
import json, os, subprocess, sys
WORK = os.path.abspath(sys.argv[1]); OUT = os.path.join(WORK, 'out')
HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(os.path.join(WORK, 'spec.json'))); th = spec['thumbs']
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FONT = os.path.join(HERE, 'fonts', 'Anton-Regular.ttf')


def frame(key, name):
    f, t = key.split(':')
    p = os.path.join(OUT, name)
    z = float(th.get('zoom', 1.0)); W, H = int(1280 * z) // 2 * 2, int(720 * z) // 2 * 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', os.path.join(WORK, 'clips', f + '.mp4'), '-frames:v', '1',
                    '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop=1280:720', p], check=True)
    im = Image.open(p).convert('RGB')
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.15)
    return im.convert('RGBA')


def text(im, lines, x, y, size, colors):
    d = ImageDraw.Draw(im)
    for i, (ln, col) in enumerate(zip(lines, colors)):
        f = ImageFont.truetype(FONT, size)
        while d.textlength(ln, font=f) > 700 and size > 40:
            size -= 4; f = ImageFont.truetype(FONT, size)
        d.text((x, y + i * int(size * 1.12)), ln, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))


Y, W_, R = (255, 225, 40), (255, 255, 255), (255, 60, 60)
import math


def arrow(im, tip, angle=200, L=230):
    if not tip:
        return
    d = ImageDraw.Draw(im); a = math.radians(angle); tx, ty = tip
    bx, by = tx + L * math.cos(a), ty + L * math.sin(a)
    for w, col in ((44, (0, 0, 0)), (30, R)):
        d.line([bx, by, tx + 50 * math.cos(a), ty + 50 * math.sin(a)], fill=col, width=w)
    p = math.radians(28)
    d.polygon([(tx, ty), (tx + 90 * math.cos(a + p), ty + 90 * math.sin(a + p)), (tx + 90 * math.cos(a - p), ty + 90 * math.sin(a - p))],
              fill=R, outline=(0, 0, 0), width=6)
# B: game shot only
b = frame(th['b_frame'], 'thumb_b_src.jpg')
text(b, th['b_text'], 50, 380, 130, [W_, Y])
arrow(b, th.get('b_arrow'), th.get('b_arrow_angle', 200))
b.convert('RGB').save(os.path.join(OUT, 'thumb_B_game.jpg'), quality=92)
# A: avatar cut-out on the right
a = frame(th['a_frame'], 'thumb_a_src.jpg').filter(ImageFilter.GaussianBlur(1))
av = os.path.join(WORK, th['avatar'])
if os.path.exists(av):
    from rembg import remove
    person = remove(Image.open(av).convert('RGB')).convert('RGBA')
    bbox = person.getbbox(); person = person.crop(bbox)
    h = 760; person = person.resize((int(person.width * h / person.height), h))
    glow = Image.new('RGBA', person.size, (0, 0, 0, 0)); glow.putalpha(person.split()[3].filter(ImageFilter.GaussianBlur(18)))
    a.alpha_composite(glow, (1280 - person.width + 40, 720 - h + 30))
    a.alpha_composite(person, (1280 - person.width + 40, 720 - h + 30))
text(a, th['a_text'], 50, 60, 120, th.get('a_colors') and [tuple(c) for c in th['a_colors']] or [W_, R])
arrow(a, th.get('a_arrow'), th.get('a_arrow_angle', 200))
a.convert('RGB').save(os.path.join(OUT, 'thumb_A_avatar.jpg'), quality=92)
if th.get('c_frame'):
    c = frame(th['c_frame'], 'thumb_c_src.jpg')
    text(c, th['c_text'], 50, 60, 140, [W_, Y])
    arrow(c, th.get('c_arrow'), th.get('c_arrow_angle', 200))
    c.convert('RGB').save(os.path.join(OUT, 'thumb_C_game.jpg'), quality=92)
    os.remove(os.path.join(OUT, 'thumb_c_src.jpg'))
for f in ('thumb_a_src.jpg', 'thumb_b_src.jpg'):
    os.remove(os.path.join(OUT, f))
print('THUMBS OK')
