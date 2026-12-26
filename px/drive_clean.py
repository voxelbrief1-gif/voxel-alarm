"""One agreed clean-up of the Drive (the user said yes, Dec 24): every target is a full fixed path or a fixed file id. Stops if a finished video is missing."""
import json, subprocess
R = lambda *a: subprocess.run(['rclone', *a], capture_output=True, text=True)
ls = lambda p, *a: json.loads(R('lsjson', p, '--files-only', *a).stdout or '[]')
def one(p, lo): f = ls(p); assert len(f) == 1 and f[0]['Size'] > lo, ('missing or small', p); print('kept', p.split('/')[-1], f[0]['Size'] // 10**6, 'MB')
one('gdsafe:PX_build/L02_v2/out/PXL02_gta6_missables.mp4', 200e6); one('gd:PX_FINAL_2026-12-24/PX_Long_Silksong_Steelslayer.mp4', 280e6)
free = lambda: round(json.loads(R('about', 'gdsafe:', '--json').stdout)['free'] / 2**20); print('free MB before', free())
def purge(p):
    n = ls(p, '-R'); r = R('purge', '--drive-use-trash=false', p); print('PURGED' if r.returncode == 0 else 'FAILED', p, len(n), 'files', sum(f['Size'] for f in n) // 10**6, 'MB')
def dele(p, lo=0):
    f = ls(p); r = R('deletefile', '--drive-use-trash=false', p) if f else None; print('DELETED' if r and r.returncode == 0 else 'FAILED', p, f[0]['Size'] // 10**6 if f else 0, 'MB')
purge('gdsafe:PX_build/L02_missables')
purge('gdsafe:PX_build/L02_v2/out/PXL02_gta6_missables.mp4.tmp')
dele('gdsafe:PX_build/2026-12-24_L/out/PX_L_steelslayer.mp4'); dele('gdsafe:PX_build/2026-12-24_L/out/mix.wav')
for d in ('2026-12-23', '2026-12-23b', '2026-12-23c', '2026-12-23d', '2026-12-23f', '2026-12-23g', '2026-12-23h', '2026-12-23i', '2026-12-24', '2026-12-24b', '2026-12-24c', '2026-12-24d', '2026-12-24e', '2026-12-24f', '2026-12-24g'): purge('gd:VB_daily/' + d)
# trash: only our own publish copies of the Dec 21 set, by exact path, and only while the same-size video stays outside the trash
live = {f['Size'] for f in ls('gd:VB_2026-12-21_OUT/FINAL', '-R')}; B = 'gd:VB_2026-12-21_OUT/FINAL/'
T = {'YouTube_Facebook_Long/PUB_FB_long_2026-12-21.mp4': '1lUgR9SCbPNABUVDgJM9g9jTj83sFbnmI', 'YouTube_Facebook_Long/PUB_long_GTA6_PC.mp4': '1QZhf34XRCGHhSrrSI3nGdGn6aA2iB18K', 'Instagram_Long/PUB_long_IG.mp4': '14qTzDBs9pLQsLV5m3QWqdGHM0K9aMMyt',
     'GTA6_Hiding_Liberty_City_Short/All_Platforms/PUB_fb_short2_LibertyCity.mp4': '1d4p7iQP4uOzfmJTdHS5_31F2rKIZrQVS', 'GTA6_Hiding_Liberty_City_Short/All_Platforms/PUB_short2_LibertyCity.mp4': '1EnXtFi1zFkVMF7JE8VyGuu0Bjk9msy-6',
     'AI_Is_Eating_Your_PS6_Short/All_Platforms/PUB_fb_short1_PS6.mp4': '1jAJy2pUewtMq-47h4yo3R9GOlURy0fPX', 'AI_Is_Eating_Your_PS6_Short/All_Platforms/PUB_short1_PS6.mp4': '1dxbmsbfm8yGC-LAtodzFYlHjLfbMc1F6'}
for p, i in T.items():
    d, n = p.rsplit('/', 1); f = [x for x in ls(B + d, '--drive-trashed-only') if x['Name'] == n]
    if len(f) == 1 and f[0]['ID'] == i and f[0]['Size'] in live: r = R('deletefile', '--drive-trashed-only', '--drive-use-trash=false', B + p); print('DELETED from trash' if r.returncode == 0 else 'FAILED', n, f[0]['Size'] // 10**6, 'MB')
    else: print('LEFT in trash', n, 'found', len(f), 'same video outside the trash:', bool(f and f[0]['Size'] in live))
one('gdsafe:PX_build/L02_v2/out/PXL02_gta6_missables.mp4', 200e6); one('gd:PX_FINAL_2026-12-24/PX_Long_Silksong_Steelslayer.mp4', 280e6); print('free MB after', free())
