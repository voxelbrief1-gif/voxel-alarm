import cv2,glob,sys,os,numpy as np
D,o=sys.argv[1:3]; seen=set(open(o+'_seen.txt').read().split()) if os.path.exists(o+'_seen.txt') else set()
F=[f for f in sorted(glob.glob(D+'/*.mp4')) if 'tmp_' not in f and os.path.basename(f)[:-4] not in seen]
V=D!='raw'; tw,th=(190,338) if V else (330,186); per=8 if V else 20; col=2
for p in range(0,len(F),per):
    rows=per//col; G=np.zeros((rows*(th+14),col*(3*tw+6),3),np.uint8)
    for j,f in enumerate(F[p:p+per]):
        c=cv2.VideoCapture(f); n=int(c.get(7)); y,x=(j//col)*(th+14),(j%col)*(3*tw+6); cv2.putText(G,os.path.basename(f)[:-4]+f' {n}f',(x+2,y+11),0,.42,(255,255,255),1)
        for q,k in enumerate((1,n//2,n-3)):
            c.set(1,k); ok,im=c.read()
            if ok: G[y+14:y+14+th,x+q*tw:x+q*tw+tw]=cv2.resize(im,(tw,th),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{o}_{len(seen)+p}.jpg',G,[1,84]); print(f'{o}_{len(seen)+p}.jpg')
open(o+'_seen.txt','a').write(' '.join(os.path.basename(f)[:-4] for f in F)+' ')
