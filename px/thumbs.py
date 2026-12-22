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
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', os.path.join(WORK, 'clips', f + '.mp4'), '-frames:v', '1',
                    '-vf', 'scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720', p], check=True)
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
# B: game shot only
b = frame(th['b_frame'], 'thumb_b_src.jpg')
text(b, th['b_text'], 50, 380, 130, [W_, Y])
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
text(a, th['a_text'], 50, 60, 120, [W_, R])
a.convert('RGB').save(os.path.join(OUT, 'thumb_A_avatar.jpg'), quality=92)
for f in ('thumb_a_src.jpg', 'thumb_b_src.jpg'):
    os.remove(os.path.join(OUT, f))
print('THUMBS OK')
