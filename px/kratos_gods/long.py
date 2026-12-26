# The long and its three parts from the raw shots: python3 long.py tl_long.json out.mp4 [stills f,f,..|shots]   env CAP=1 burns one caption line in, PART=1..3 part tag and last line
import sys,json,subprocess,os; from vid import *; from tl import shots
W,H,FPS=1920,1080,30; TL=json.load(open(os.environ.get('TL','tl_long.json') if __name__!='__main__' else sys.argv[1])); SH=shots(TL); PART=int(os.environ.get('PART','0')); CAP=os.environ.get('CAP')=='1'; RAW=os.environ.get('RAW','raw')
C=TL['chapters']+[TL['T']]; T0,T1=(0,TL['T']) if not PART else (C[PART-1] if PART>1 else 0,C[PART]); T0,T1=round(T0*30)/30,round(T1*30)/30
CC=json.load(open('cues.json')); w=lambda p,k,n=0:[x[1] for q in TL['P'] if q['id']==p for x in q['words'] if x[0].lower().strip('.,?!:').startswith(k)][n]; A={n:(a,b) for a,b,n in SH}
@functools.lru_cache(64)
def lab(t,size=46,bar=(40,214,255),bg=(9,12,20,205)):
    f=FN('Anton-Regular',size); w=int(f.getlength(t)+size*1.1); h=int(size*1.72); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),10,fill=bg); d.rectangle((0,8,6,h-9),fill=bar); d.text((w/2+3,h/2),t,font=f,fill='white',anchor='mm'); return np.asarray(im)
CH={2:'WHAT FOLLOWED THEM UP',3:'THE GODS WHO WERE LEFT'}; NEXT={1:'PART 2: FIVE MORE GODS TO GO',2:'PART 3: ONE GOD STILL HOME',3:'THE FULL STORY STARTS IN PART 1'}; FOLLOW='FOLLOW: SOME GODS WERE NEVER SEEN DYING'
G=(255,206,40)
TAG=[(w('p02','in'),2.6,'GOD OF WAR',56,'tl'),(A['p10a'][0],2.6,'GOD OF WAR III',56,'tl'),(A['p18b'][0]+.2,2.0,'HERMES',50,'tl'),(A['p34a'][0]+.4,5.2,'GOD OF WAR LAUFEY   MAY 20, 2027',60,'bc')]
for s,t in (('a','FLOODED'),('b','HAUNTED'),('c','DARK'),('d','SICK')): a,b=A['p19'+s]; TAG.append((a+.04,b-a-.02,t,110,'c'))
def deco(y,t,n,q):
    for a,d,s,z,pos in TAG:
        if a<=t<a+d:
            al=min(1,(t-a)/.18,(a+d-t)/.22) if pos!='c' else 1; l=lab(s,z); x,yy=dict(tl=(l.shape[1]/2+70,H*.12),bc=(W/2,H*.80),c=(W/2,H*.76))[pos]; over(y,l,x,yy,max(0,al),1 if pos!='c' else 1+.12*max(0,1-(t-a)/.12))
    for c,s in enumerate(TL['chapters']):
        if c>0 and s<=t<s+2.6 and not PART: z=t-s; l=lab(f'{c+1}   {CH[c+1]}',74); over(y,l,W/2,H*(.13 if CAP else .82),min(1,z/.25,(2.6-z)/.3))
    if CAP and not(PART and t>T1-2.0) and not any(a<=t<a+d and p!='tl' for a,d,_,_,p in TAG) and not(not PART and t>T1-1.9):
        for u,v,s in CC:
            if u<=t<v: over(y,lab(s,50),W/2,H*CY.get(n,.895)); break
    if PART:
        z=t-T0
        if z<2.4: l=lab(f'GOD OF WAR   PART {PART}/3',50); over(y,l,W-l.shape[1]/2-60,H*.10,min(1,(2.4-z)/.3))
        z=T1-t
        if z<2.0: al=min(1,(2.0-z)/.2); y=(y*(1-.45*al)).astype('u1'); over(y,lab(NEXT[PART],84,bar=G),W/2,H*.5,al)
    elif T1-t<2.6: al=min(1,(2.6-(T1-t))/.25); over(y,lab(FOLLOW,66,bar=G),W/2,H*.115,al)
    return y
def rd(n,k0=0):
    P=subprocess.Popen(['ffmpeg','-v','quiet','-threads','2','-ss',f'{k0/30:.4f}','-i',f'{RAW}/{n}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=W*H*3)
    try:
        while 1:
            b=P.stdout.read(W*H*3)
            if len(b)<W*H*3: break
            yield np.frombuffer(b,'u1').reshape(H,W,3)
    finally: P.stdout.close(); P.kill(); P.wait()
def frames():
    k=round(T0*30); E=round(T1*30)
    for a,b,n in SH:
        fa,fb=round(a*30),round(b*30)
        if fb<=k or fa>=E: continue
        g=rd(n,k-fa); last=None
        while k<min(fb,E):
            x=next(g,None)
            if x is None:
                if last is None: raise SystemExit(f'{n}: no picture'); 
                MISS[n]=MISS.get(n,0)+1; x=last
            last=x; q=(k-fa)/30; yield k/30,n,q,x; k+=1
        g.close()
MISS={}
CY=dict.fromkeys('p28b p02f p03c p04a p04b p08a p18c p20e p22e p25c p25d p26c p26d p29a p33e'.split(),.085)
import numba as nb
@nb.njit(nogil=True,fastmath=True,cache=True)
def _fg(x,L,sat,gain,cv,o):
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            r=L[x[i,j,0]]*gain; g=L[x[i,j,1]]*gain; b=L[x[i,j,2]]*gain; l=r*.299+g*.587+b*.114
            for k,v in ((0,r),(1,g),(2,b)):
                z=l+(v-l)*sat; z=0. if z<0 else (255. if z>255 else z); o[i,j,k]=cv[int(z*16+.5)]
_z=np.arange(4082)/16/255.; _z=np.clip(_z,0,1); CV=np.clip((_z+(_z*_z*(3-2*_z)-_z)*.045*3)*255,0,255).astype('u1')
ID=np.arange(256).astype('f4')
def fgrade(x,L): o=np.empty_like(x); _fg(x,ID if L is None else L.astype('f4'),1.04,1.03,CV,o); return o
@functools.lru_cache(200)
def lift(n):
    c=cv2.VideoCapture(f'{RAW}/{n}.mp4'); k=int(c.get(7)); M=[]
    for p in (.1,.5,.8):
        c.set(1,int(k*p)); ok,x=c.read(); M.append(cv2.cvtColor(x,6).mean() if ok else 99)
    g=min(1,max(.78,(max(M)/92)**.42)); return None if g>.97 else (255*(np.arange(256)/255.)**g).round().astype('u1')
def fin(t,n,q,x):
    if q<.12 and q*30!=round(t*30): x=zoom(x,1+.03*(1-q/.12)**2)
    return deco(fgrade(np.ascontiguousarray(x),lift(n)),t,n,q)
if __name__=='__main__':
    if len(sys.argv)>3:
        F=[int(v) for v in sys.argv[3].split(',')] if sys.argv[3]!='shots' else [round((a+b)/2*30) for a,b,n in SH if T0<=a<T1 and os.path.exists(f'{RAW}/{n}.mp4')]; R=[]
        for f in F: t=f/30; a,b,n=[s for s in SH if s[0]<=t+1e-6][-1]; x=next(rd(n,f-round(a*30)),None); R.append(cv2.resize(fin(t,n,9,x.copy()),(480,270),interpolation=cv2.INTER_AREA) if x is not None else np.zeros((270,480,3),'u1'))
        n=5; R+=[R[0]*0]*(-len(R)%n); Image.fromarray(np.vstack([np.hstack(R[i:i+n]) for i in range(0,len(R),n)])).save(sys.argv[2],quality=88); sys.exit()
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset',os.environ.get('PRE','medium'),'-crf',os.environ.get('CRF','16'),'-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[2]],stdin=subprocess.PIPE); c=0
    from concurrent.futures import ThreadPoolExecutor
    from collections import deque
    with ThreadPoolExecutor(3) as pl:
        Q=deque()
        for f in frames():
            Q.append(pl.submit(fin,*f)); c+=1
            if len(Q)>12: P.stdin.write(Q.popleft().result().tobytes())
        while Q: P.stdin.write(Q.popleft().result().tobytes())
        if os.environ.get('COVER'):
            z=np.asarray(Image.open(os.environ['COVER']).convert('RGB').resize((W,H),Image.LANCZOS))
            for _ in range(2): P.stdin.write(z.tobytes())
    P.stdin.close(); P.wait(); print('frames',c,'held',MISS)
