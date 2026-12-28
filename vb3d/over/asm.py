# joins all rendered segments into the finished Short on the runner; out/: final in 9 MB pieces, review sheets, gate text
import subprocess,sys,os,glob,json
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); J='gdsafe:PX_build/%s/'%os.environ['JOB']
sh=lambda *a,**k: subprocess.run(a,check=True,**k)
sh(sys.executable,'-m','pip','-q','install','numpy','opencv-python-headless')
SRC=os.environ.get('SEGS') or sys.argv[1]; PRE='preview' in sys.argv; over=[a for a in sys.argv[2:] if a!='preview']        # over = folders whose segments replace frames
os.makedirs('fr',exist_ok=True)
for d in [SRC]+over:
    sh('rclone','copy',J+d,'sg_'+d,'-q')
    for p in sorted(set(x[:-4] for x in glob.glob('sg_%s/*.p0?'%d))):
        with open(p,'wb') as o: [o.write(open(q,'rb').read()) for q in sorted(glob.glob(p+'.p0?'))]
    for s in sorted(glob.glob('sg_%s/seg_*.mp4'%d)):
        st,n=os.path.basename(s)[4:-4].split('_'); sh('ffmpeg','-v','error','-y','-i',s,'-vf','scale=in_range=pc:in_color_matrix=bt709:out_range=pc,format=rgb24','-start_number',str(int(st)),'fr/f%04d.png'); print(d,st,n)
TL=json.load(open('tl_use.json')); NF=round(TL['T']*30); miss=[i for i in range(NF) if not os.path.exists('fr/f%04d.png'%i)]; print('FRAMES',NF,'MISSING',miss)
if miss and not PRE: sys.exit('missing frames')
have=[i for i in range(NF) if i not in set(miss)]
for i in miss: os.symlink('f%04d.png'%min(have,key=lambda k:abs(k-i)),'fr/f%04d.png'%i)      # preview only: nearest rendered frame stands in
sh('ffmpeg','-v','error','-y','-i','mix.flac','mix.wav'); sh(sys.executable,'cut.py','render','fr','mix.wav','final.mp4'); g=subprocess.run([sys.executable,'gate.py','final.mp4'],capture_output=True,text=True); print(g.stdout,g.stderr[-300:]); open('out/gate.txt','w').write(g.stdout)
sh('split','-b','9000000','-d','-a','2','final.mp4','out/final.mp4.')
import cv2,numpy as np
def fr(i): c=cv2.VideoCapture('final.mp4'); c.set(1,i); return c.read()[1]
c=cv2.VideoCapture('final.mp4'); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA))
print('READ',len(F))
P=[]
for s in TL['shots']:
    a,b=round(s[1]*30),round(s[2]*30); 
    for i in (a,(a+b)//2,b-1): q=F[min(i,len(F)-1)].copy(); cv2.putText(q,f'{s[0]} {i}',(8,24),0,.7,(0,255,255),2); P.append(q)
P+= [F[i] for i in (-3,-2,-1,0,1,2)]
for k in range(0,len(P),8): cv2.imwrite('out/sheet_%02d.jpg'%(k//8),np.vstack([np.hstack((P[k:k+8]+[np.zeros_like(P[0])]*8)[j:j+4]) for j in (0,4)]),[1,86])
d=[float(np.abs(F[i].astype(int)-F[i-1]).mean()) for i in range(1,len(F))]; print('JOIN',np.abs(F[0].astype(int)-F[-1]).mean(),'median step',np.median(d)); print('STATIC',[i for i,x in enumerate(d) if x<.02][:60])
