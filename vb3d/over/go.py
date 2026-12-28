# farm entry: fetches part b of the kit, installs what pad3 needs, builds the pad once, renders this shard
import subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
if not os.path.exists('game'):
    subprocess.run(['rclone','copyto','gdsafe:PX_build/%s/kitdrift_b.tgz'%os.environ['JOB'],'b.tgz','-q'],check=True); subprocess.run(['tar','-xzf','b.tgz'],check=True)
subprocess.run([sys.executable,'-m','pip','-q','install','numpy','scipy','scikit-image','shapely','opencv-python-headless'],check=True)
e=dict(os.environ,PAD=H+'/pad3.blend',GAME=H+'/game',CHAR=H+'/charfr')
if not os.path.exists('pad3.blend'): subprocess.run([sys.executable,'pad3.py',H+'/pad3.blend'],check=True)
if not os.path.exists('charfr'): subprocess.run([sys.executable,'mkchar.py','tl_use.json','charfr'],check=True)
r=subprocess.run([sys.executable,'drift.py','farm',*sys.argv[1:]],env=e); sys.exit(r.returncode)
