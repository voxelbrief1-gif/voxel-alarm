# frees the full Drive: deletes for good ONLY this job's own shot files that were already moved to another Drive and now lie in the trash
import subprocess
r=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True); A='gd:PX_build/px_cheat_1227'; B='vbpool:BUILDS/PX_build/px_cheat_1227'
for d in ('out_kitl1','out_kitl2'):
    t=set(r(f'rclone lsf {A}/{d} --drive-trashed-only --format sp').stdout.split()); k=set(r(f'rclone lsf {B}/{d} --format sp').stdout.split()); same=sorted(x.split(';')[1] for x in t&k); print(d,'in trash',len(t),'same size on the other Drive',len(same))
    open('l.txt','w').write('\n'.join(same)); 
    if same: q=r(f'rclone delete {A}/{d} --drive-trashed-only --drive-use-trash=false --files-from l.txt'); print(q.returncode,q.stderr[-300:])
print(r('bash ../drive2/free.sh').stdout[-400:])
