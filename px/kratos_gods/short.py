# the Short from its raw shots: python3 short.py out.mp4 [stills f,f..|shots]
import sys,json,subprocess,os; from vid import *; from concurrent.futures import ThreadPoolExecutor
W,H=1080,1920; TL=json.load(open('tl_short.json')); T=TL['T']; SH=TL['shots']; RAW=os.environ.get('RAW','raws'); G=(255,206,40)
WD=[]; 
for p in TL['P']:
    for u,a,b in p['words']: WD.append([a-.03,b,u.strip('.,?!:')])
FA,FB=SH[-1][0]+.06,T-.40; WD=[w for w in WD if w[0]<FA]   # follow line instead of the last question's captions, gone before the loop point
i=[k for k,w in enumerate(WD) if w[2].lower()=='god'][0]; WD[i:i+3]=[[WD[i][0],WD[i+2][1],'GOD OF WAR']]
for i,w in enumerate(WD): nx=WD[i+1][0] if i+1<len(WD) else 1e9; w[1]=min(nx,w[1]+.28); 
WD[-1][1]=min(WD[-1][1],FA)
@functools.lru_cache(4)
def line(t,size):
    f=FN('Anton-Regular',size); L=t.split('|'); w=int(max(f.getlength(s) for s in L)+size*1.1); lh=int(size*1.28); h=lh*len(L)+int(size*.5); im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),14,fill=(9,12,20,205)); d.rectangle((0,12,8,h-13),fill=G+(255,))
    for i,s in enumerate(L): d.text((w/2+4,size*.25+lh*(i+.5)),s,font=f,fill='white',anchor='mm')
    return np.asarray(im)
FOL='WHO DID HE LEAVE ALIVE?|FULL STORY ON PLAYNOX'
def deco(x,t,q,first):
    if q<.10 and not first: x=zoom(x,1+.035*(1-q/.10)**2)
    y=grade(x,1.05,.045,1.04,0)
    for a,b,u in WD:
        if a<=t<b: over(y,cap1(u,W),W*.46,H*.365,1,1+.10*max(0,1-(t-a)/.07)); break
    if FA<=t<FB: over(y,line(FOL,74),W*.46,H*.365,min(1,(t-FA)/.15,(FB-t)/.2))
    return y
def rd(n,k0=0):
    P=subprocess.Popen(['ffmpeg','-v','error','-ss',f'{k0/30:.4f}','-i',f'{RAW}/{n}.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    while 1:
        b=P.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,'u1').reshape(H,W,3)
def frames():
    for i,(a,b,n) in enumerate(SH):
        fa,fb=round(a*30),round(b*30); g=rd(n); last=None
        for k in range(fa,fb): x=next(g,last); assert x is not None,n; last=x; yield x,k/30,(k-fa)/30,i==0
if __name__=='__main__':
    if len(sys.argv)>2:
        R=[]
        for f in ([int(v) for v in sys.argv[2].split(',')] if sys.argv[2]!='shots' else [round((a+b)/2*30) for a,b,n in SH]):
            i,(a,b,n)=[(i,s) for i,s in enumerate(SH) if s[0]<=f/30+1e-6][-1]; R.append(cv2.resize(deco(next(rd(n,f-round(a*30))).copy(),f/30,f/30-a,i==0),(324,576),interpolation=cv2.INTER_AREA))
        c=7; R+=[R[0]*0]*(-len(R)%c); Image.fromarray(np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)])).save(sys.argv[1],quality=88); sys.exit()
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE); c=0
    for f in frames(): P.stdin.write(deco(*f).tobytes()); c+=1
    P.stdin.close(); P.wait(); print('frames',c)
