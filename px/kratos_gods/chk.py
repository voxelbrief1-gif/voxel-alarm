# finished-file check: python3 chk.py file.mp4 tl.json out_prefix [offset_s] ; frames of every shot start/mid/end, black/frozen, loudness, last frames
import sys,json,subprocess,re,cv2,numpy as np
f,tl,o=sys.argv[1:4]; off=float(sys.argv[4]) if len(sys.argv)>4 else 0; T=json.load(open(tl))
S=T.get('shots')
if not S:
    import tl as M; S=M.shots(T)
c=cv2.VideoCapture(f); fps=c.get(5); n=int(c.get(7)); W,H=int(c.get(3)),int(c.get(4)); dur=n/fps
want={}
for a,b,i in S:
    a-=off;b-=off
    if b<=0.05 or a>=dur-.05: continue
    a=max(a,0);b=min(b,dur)
    for k,t in enumerate((a+.06,(a+b)/2,b-.08)): want.setdefault(min(n-1,max(0,int(t*fps))),[]).append((i,k))
tw=300 if W>H else 190; th=int(tw*H/W); cells={}; pv=None; dark=[]; froz=[]; run=0; k=0; lum=[]
while True:
    ok,x=c.read()
    if not ok: break
    s=cv2.resize(x,(96,96*H//W)).astype(np.float32); m=s.mean(); lum.append(m)
    if m<9: dark.append(k)
    if pv is not None and np.abs(s-pv).mean()<.10: run+=1
    else:
        if run>=int(fps*.4): froz.append((round((k-run)/fps,2),round(run/fps,2)))
        run=0
    pv=s
    if k in want:
        t=cv2.resize(x,(tw,th),interpolation=cv2.INTER_AREA)
        for i,q in want[k]: cells[(i,q)]=t.copy()
    k+=1
if run>=int(fps*.4): froz.append((round((k-run)/fps,2),round(run/fps,2)))
print(f, W,H,'fps %.2f'%fps,'frames',k,'dur %.2f'%(k/fps),'dark',len(dark),[round(d/fps,2) for d in dark[:6]],'frozen',froz)
ids=[i for a,b,i in S if (i,0) in cells]; per=(5 if W>H else 4)*(1 if W>H else 2); rows=8 if W>H else 5; col=2 if W>H else 3
pg=rows*col
for p in range(0,len(ids),pg):
    G=np.zeros((rows*(th+16),col*(3*tw+8),3),np.uint8)
    for j,i in enumerate(ids[p:p+pg]):
        y,x0=(j//col)*(th+16),(j%col)*(3*tw+8)
        cv2.putText(G,i,(x0+2,y+12),0,.42,(255,255,255),1)
        for q in range(3):
            if (i,q) in cells: G[y+16:y+16+th,x0+q*tw:x0+q*tw+tw]=cells[(i,q)]
    cv2.imwrite(f'{o}_{p//pg}.jpg',G,[1,82])
print('sheets',-(-len(ids)//pg),'shots',len(ids))
r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','ebur128=peak=true','-vn','-f','null','-'],capture_output=True,text=True).stderr
print(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1:],re.findall(r'Peak:\s+(-?[\d.]+) dBFS',r)[-1:])
r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-45dB:d=0.8','-vn','-f','null','-'],capture_output=True,text=True).stderr
print('silence',re.findall(r'silence_start: ([\d.]+)|silence_duration: ([\d.]+)',r))
import os; print('MB %.1f'%(os.path.getsize(f)/1e6))
