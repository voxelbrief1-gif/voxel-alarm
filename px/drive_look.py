"""Read-only: lists the folders of an agreed clean-up and the trash -> look.json on Drive (names never in the public log)."""
import json, subprocess
def ls(*a):
    p = subprocess.run(['rclone', 'lsjson', '-R', '--fast-list', *a], capture_output=True, text=True); return json.loads(p.stdout or '[]'), p.stderr[-300:]
o = {}
for k, a in {'missables': ['gdsafe:PX_build/L02_missables'], 'v2': ['gdsafe:PX_build/L02_v2'], 'steel': ['gdsafe:PX_build/2026-12-24_L'], 'final24': ['gd:PX_FINAL_2026-12-24'], 'daily': ['gd:VB_daily'], 'trash': ['--drive-trashed-only', 'gdsafe:']}.items():
    r, e = ls(*a); o[k] = [[f['Path'], f['Size'], f['ModTime'][:16], f.get('MimeType', ''), f.get('ID', ''), f['IsDir']] for f in r]; print(k, len(r), sum(f['Size'] for f in r if f['Size'] > 0) // 10**6, 'MB', 'err' if e else '')
json.dump(o, open('look.json', 'w'))
