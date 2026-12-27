# Sends finished files from Drive to a one-time upload place. The places are read from a private Drive list, never from this repo or the log.
import subprocess,os
FI='vbsafe:BUILDS/PX_FINAL_2026-12-31_game_cheated'; L='gdsafe:PX_build/'+os.environ['JOB']+'/putlist.txt'
sh=lambda *c:subprocess.run(c,capture_output=True,text=True)
if sh('rclone','copyto',L,'putlist.txt','-q').returncode: raise SystemExit('list missing')
bad=0
for l in open('putlist.txt').read().split('\n'):
    if '|' not in l: continue
    f,n,u=l.strip().split('|'); print('::add-mask::'+u)
    sh('rclone','copyto',f'{FI}/{f}',f,'-q'); a=os.path.getsize(f) if os.path.exists(f) else 0
    h=sh('sha256sum',f).stdout[:64]; print(f,a,'want',n,h,flush=True)
    if a!=int(n): bad+=1; continue
    w=sh('curl','-sS','-o','/dev/null','-w','%{http_code}','-X','PUT','-T',f,u).stdout; print(f,'put',w,flush=True); bad+=w not in('200','201')
raise SystemExit(bad)
