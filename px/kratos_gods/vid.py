# building blocks for both videos: moves rebuilt from key frames, frame sequences at 15 fps smoothed to 30, captions, grade
import cv2,json,glob,os,math,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from ibr import *
cv2.setNumThreads(1)
io=lambda t:0 if t<=0 else 1 if t>=1 else t*t*(3-2*t)
eo=lambda t:0 if t<=0 else 1 if t>=1 else 1-(1-t)**3
class Eng:
    def __init__(s,F,W,H,B='.'):
        s.D=f'{B}/keys_{F}'; s.W,s.H=W,H; s.F=F
    @functools.lru_cache(2)
    def K(s,n): N=len(glob.glob(f'{s.D}/{n}_[0-9].json')); assert N,n; return [Key(f'{s.D}/{n}_{i}') for i in range(N)],json.load(open(f'{s.D}/{n}.path'))
    @functools.lru_cache(2)
    def G(s,g): return Geo(f'{s.D}/{g}')
    def mv(s,n,g,u):
        "camera move n at place u in geometry g"
        K,S=s.K(n); return frame(K,path(S,min(1,max(0,u))),s.W,s.H,min(1,max(0,u)),s.G(g))
    @functools.lru_cache(12)
    def im(s,f): x=cv2.imread(f'{s.D}/{f}.png'); assert x is not None,f; x=x[:,:,::-1]; return x if x.shape[1]==s.W else cv2.resize(x,(s.W,s.H),interpolation=cv2.INTER_AREA)
    @functools.lru_cache(6)
    def flow(s,n,i,j):
        g=[cv2.cvtColor(cv2.resize(s.im(f'{n}_a{k:03d}'),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY) for k in(i,j)]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return [cv2.resize(d.calc(g[a],g[b],None),(s.W,s.H))*2 for a,b in((0,1),(1,0))]
    def seq(s,n,t,loop=False,rate=15):
        "place t seconds in a 15 fps sequence; in-between frames follow the motion"
        N=len(glob.glob(f'{s.D}/{n}_a*.png')); p=t*rate
        if loop: p=p%(2*N-2); p=p if p<=N-1 else 2*N-2-p
        p=min(N-1,max(0,p)); i=int(p); f=p-i
        if f<.04 or i>=N-1: return s.im(f'{n}_a{i:03d}')
        if f>.96: return s.im(f'{n}_a{i+1:03d}')
        A,B=s.im(f'{n}_a{i:03d}'),s.im(f'{n}_a{i+1:03d}'); fa,fb=s.flow(n,i,i+1); y,x=np.mgrid[0:s.H,0:s.W].astype('f4')
        a=cv2.remap(A,x-f*fa[...,0],y-f*fa[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype('f4'); b=cv2.remap(B,x-(1-f)*fb[...,0],y-(1-f)*fb[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype('f4')
        if np.percentile(np.abs(a[::4,::4]-b[::4,::4]).max(2),97)>46: return A if f<.5 else B      # too fast for a clean in-between
        return (a*(1-f)+b*f).astype('u1')
def zoom(x,z,cx=.5,cy=.5,rot=0,dx=0,dy=0):
    h,w=x.shape[:2]; M=cv2.getRotationMatrix2D((cx*w,cy*h),rot,z); M[0,2]+=(.5-cx)*w*0+dx; M[1,2]+=dy; return cv2.warpAffine(x,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def mix(a,b,k): return cv2.addWeighted(a,1-k,b,k,0) if 0<k<1 else (b if k>=1 else a)
def grade(x,sat=1.14,con=.10,gain=1.0,vig=.16):
    y=x.astype('f4')/255*gain; l=(y*np.array([.299,.587,.114],'f4')).sum(2,keepdims=True); y=l+(y-l)*sat; y=np.clip(y,0,1); y=y+(y*y*(3-2*y)-y)*con*3
    if vig: h,w=y.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype('f4'); r=((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2; y=y*(1-vig*np.clip(r-.55,0,1.45)/1.45)[...,None]
    return np.clip(y*255,0,255).astype('u1')
FN=lambda n,s:ImageFont.truetype(f'fonts/{n}.ttf',int(s))
@functools.lru_cache(200)
def cap1(w,W):
    "one word: dark see-through box, thin cyan bar on the left, white condensed capitals"
    k=W/1080; w=w.upper(); s=128
    while FN('Anton-Regular',s*k).getlength(w)>720*k: s-=4
    f=FN('Anton-Regular',s*k); tw=f.getlength(w); bw,bh=int(tw+84*k),int(176*k); im=Image.new('RGBA',(bw,bh),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,bw-1,bh-1),int(14*k),fill=(9,12,20,196)); d.rectangle((0,int(12*k),int(9*k),bh-int(12*k)),fill=(40,214,255,255)); d.text((bw/2+4*k,bh/2),w,font=f,fill='white',anchor='mm'); return np.asarray(im)
def over(f,s,cx,cy,al=1.0,sc=1.0):
    if sc!=1: s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
    h,w=s.shape[:2]; x0,y0=int(cx-w/2),int(cy-h/2); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(f.shape[1],x0+w),min(f.shape[0],y0+h)
    if X1<=X0 or Y1<=Y0: return f
    q=s[Y0-y0:Y1-y0,X0-x0:X1-x0].astype('f4'); a=q[...,3:]/255*al; f[Y0:Y1,X0:X1]=(f[Y0:Y1,X0:X1]*(1-a)+q[...,:3]*a).astype('u1'); return f
