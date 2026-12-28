# copy small results a full Drive sent to the pool over to vb2drive, where the Drive connector sees them. args: source folders under gdsafe:
import subprocess,sys
for a in sys.argv[1:]:
    p,_,inc=a.partition('|'); r=subprocess.run(['rclone','copy',f'gdsafe:{p}',f'vb2drive:BUILDS/_gd/{p}','--max-size','9.9M','--include',inc or '*','-v'],capture_output=True,text=True); print(p.split('/')[0],r.returncode,r.stderr.count('Copied'),flush=True)
