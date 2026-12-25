"""Official press-kit folders (public Drive) -> small working copies + contact sheets. presskit.py "hk:FOLDERID,ss:FOLDERID" OUT"""
import sys, os, subprocess, glob, re
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None; out = sys.argv[2]; F = ImageFont.load_default(size=20)
for it in sys.argv[1].split(','):
    k, fid = it.split(':'); d = f'dl/{k}'; o = f'{out}/{k}'; os.makedirs(o, exist_ok=True)
    subprocess.run(['rclone', 'copy', '--drive-root-folder-id', fid, 'gd:', d, '-q', '--transfers', '8', '--drive-skip-gdocs', '--max-size', '700M', '--ignore-errors'])
    man = []; th = []
    for p in sorted(glob.glob(d + '/**/*', recursive=True)):
        if not os.path.isfile(p): continue
        n = re.sub(r'[^A-Za-z0-9._-]+', '_', os.path.relpath(p, d)); e = n.rsplit('.', 1)[-1].lower()
        if e in ('png', 'jpg', 'jpeg'):
            try:
                im = Image.open(p); im.load(); a = im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 250; im = im.convert('RGBA' if a else 'RGB'); s0 = im.size; im.thumbnail((2880, 2880), Image.LANCZOS); b = n.rsplit('.', 1)[0] + ('.png' if a else '.jpg'); im.save(f'{o}/{b}', quality=93)
                t = Image.new('RGB', (320, 220), (70, 70, 80)); q = im.copy(); q.thumbnail((320, 180)); t.paste(q, (0, 0), q if a else None); i = len(th); ImageDraw.Draw(t).text((4, 184), f'{i} {b[-34:]}', font=F, fill=(255, 255, 0)); th.append(t); man.append(f'{i} {b} {s0} alpha={bool(a)}')
            except Exception as x: man.append(f'ERR {n} {x}')
        elif e in ('mp4', 'mov', 'webm', 'gif', 'mkv', 'm4v'):
            b = n.rsplit('.', 1)[0] + '.mp4'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', "scale='min(1920,iw)':-2", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', '-g', '15', '-an', f'{o}/{b}'])
            man.append(f'VID {b} ' + subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'csv=p=0', f'{o}/{b}'], capture_output=True, text=True).stdout.replace('\n', ' '))
        else: man.append('SKIP ' + n)
    for s in range(0, len(th), 48):
        g = th[s:s + 48]; S = Image.new('RGB', (320 * 6, 220 * ((len(g) + 5) // 6))); [S.paste(t, (320 * (i % 6), 220 * (i // 6))) for i, t in enumerate(g)]; os.makedirs(f'{out}/sheets', exist_ok=True); S.save(f'{out}/sheets/{k}_{s // 48}.jpg', quality=82)
    open(f'{out}/sheets/{k}.txt', 'w').write('\n'.join(man)); print(k, len(man)); print('\n'.join(man))
