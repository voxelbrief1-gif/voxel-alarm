# joinup.py FOLDER NAME: joins FOLDER/final.mp4.NN and saves it whole as NAME in the job folder; prints its sha256
import subprocess,sys,os,glob,hashlib
J='PX_build/%s/'%os.environ['JOB']; subprocess.run(['rclone','copy','gdsafe:'+J+sys.argv[1],'p','--include','final.mp4.*','-q'],check=True)
b=b''.join(open(p,'rb').read() for p in sorted(glob.glob('p/final.mp4.*'))); open(sys.argv[2],'wb').write(b); subprocess.run(['rclone','copyto',sys.argv[2],'gd:'+J+sys.argv[2],'-q'],check=True); print('ID',hashlib.sha256(b).hexdigest(),len(b))
