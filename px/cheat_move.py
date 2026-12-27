# px_cheat_1227: takes this job's own heavy pieces off the full Drive (moves them to a Drive with room, nothing is lost), then lists the finished shots
import subprocess
A='gd:PX_build/px_cheat_1227'; B='vbpool:BUILDS/PX_build/px_cheat_1227'
r=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True)
for d in ('out_kitl1','out_kitl2'):
    q=r(f'rclone move {A}/{d} {B}/{d} --transfers 8 --stats 0'); print(d,q.returncode,q.stderr[-300:],flush=True)
    l=r(f'rclone lsf {B}/{d}').stdout.split(); print('LIST',d,len(l),' '.join(x[:-4] for x in l),flush=True)
print(r(f'rclone lsf {A} --dirs-only').stdout.replace('\n',' ')); print(r('bash ../drive2/free.sh').stdout[-400:])
