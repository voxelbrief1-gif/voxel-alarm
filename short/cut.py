# Puts the rendered frames, one-word captions, stamps and call to action together. usage: cut.py frames_dir out.mp4 | board
import sys,os,json,math,subprocess,glob; import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30; from anchors import D as DAY,at,cl; TL=json.load(open('tl_use.json')); T=TL['T']; NF=int(round(T*FPS)); L=TL['lines']; SH={s[0]:s for s in TL['shots']}
FD=os.environ.get('FONTS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')); FT=lambda n,s:ImageFont.truetype(f'{FD}/{n}'+('' if n.endswith('otf') else '.ttf'),s)
CY=(38,214,255); AM=(255,178,44); SAYS=[[t,at(a),at(b)] for t,a,b in DAY.get("says",[])]   # words a game character says: same box, amber bar
_c={}
def cap(tx):
    "locked caption style: dark see-through box, thin cyan bar on the left, white condensed caps"
    if tx in _c: return _c[tx]
    k=2; sz=128 if len(tx)<=8 else 112; f=FT('Anton-Regular',sz*k); l,t,r,b=f.getbbox(tx); w=(r-l)+92*k; h=int(sz*1.34)*k; im=Image.new('RGBA',(w+40*k,h+40*k),(0,0,0,0)); d=ImageDraw.Draw(im); x0=20*k; y0=20*k
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x0,y0+5*k,x0+w,y0+h+5*k),16*k,fill=(0,0,0,110)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8*k)))
    d.rounded_rectangle((x0,y0,x0+w,y0+h),16*k,fill=(9,12,20,190)); d.rounded_rectangle((x0,y0,x0+11*k,y0+h),5*k,fill=(AM if any(tx==q[0] for q in SAYS) else CY)+(255,)); d.text((x0+w/2+5*k,y0+h/2),tx,font=f,fill=(255,255,255,255),anchor='mm'); im=im.resize((im.width//k,im.height//k),Image.LANCZOS); a=np.asarray(im,'f4'); _c[tx]=(a[...,:3]*a[...,3:]/255,a[...,3:]/255); return _c[tx]
def cross(s=300):
    if 'x' in _c: return _c['x']
    k=3; im=Image.new('RGBA',(s*k,s*k),(0,0,0,0)); d=ImageDraw.Draw(im); m=62*k; 
    for col,wd in(((255,255,255,255),62*k),((226,26,32,255),40*k)):
        for a,b in(((m,m),(s*k-m,s*k-m)),((s*k-m,m),(m,s*k-m))): d.line((a,b),fill=col,width=wd); [d.ellipse((p[0]-wd/2,p[1]-wd/2,p[0]+wd/2,p[1]+wd/2),fill=col) for p in(a,b)]
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.paste((0,0,0,130),(0,4*k),im.split()[3]); sh=sh.filter(ImageFilter.GaussianBlur(7*k)); sh.alpha_composite(im); a=np.asarray(sh.resize((s,s),Image.LANCZOS),'f4'); _c['x']=(a[...,:3]*a[...,3:]/255,a[...,3:]/255); return _c['x']
def cta():
    if 'cta' in _c: return _c['cta']
    k=2; f=FT('Anton-Regular',58*k); tx=CTA; w=int(f.getlength(tx))+96*k; h=104*k; im=Image.new('RGBA',(w+40*k,h+40*k),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((20*k,20*k,20*k+w,20*k+h),52*k,fill=(9,12,20,225),outline=CY+(255,),width=5*k); d.text((20*k+w/2,20*k+h/2),tx,font=f,fill=(255,255,255,255),anchor='mm'); a=np.asarray(im.resize((im.width//k,im.height//k),Image.LANCZOS),'f4'); _c['cta']=(a[...,:3]*a[...,3:]/255,a[...,3:]/255); return _c['cta']
def arrow():
    if 'ar' in _c: return _c['ar']
    k=3; im=Image.new('RGBA',(150*k,150*k),(0,0,0,0)); d=ImageDraw.Draw(im); P=[(57,14),(93,14),(93,74),(128,74),(75,134),(22,74),(57,74)]; P=[(x*k,y*k) for x,y in P]; d.polygon(P,fill=CY+(255,)); d.line(P+[P[0],P[1]],fill=(9,12,20,255),width=6*k,joint='curve'); a=np.asarray(im.resize((150,150),Image.LANCZOS),'f4'); _c['ar']=(a[...,:3]*a[...,3:]/255,a[...,3:]/255); return _c['ar']
CTA=DAY.get('cta',{}).get('text','')
def blit(f,sp,cx,cy,al=1,sc=1,rot=0):
    c,a=sp; h,w=a.shape[:2]
    M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2; x0=max(0,int(cx-w*sc*.75)); x1=min(W,int(cx+w*sc*.75)+1); y0=max(0,int(cy-max(h,w*abs(math.sin(math.radians(rot))))*sc*.9-4)); y1=min(H,int(cy+max(h,w*abs(math.sin(math.radians(rot))))*sc*.9+4))
    if x1<=x0 or y1<=y0: return
    M[0,2]-=x0; M[1,2]-=y0; q=(x1-x0,y1-y0); C=cv2.warpAffine(c,M,q,flags=cv2.INTER_LINEAR); A=cv2.warpAffine(a,M,q,flags=cv2.INTER_LINEAR); A=A[...,None] if A.ndim==2 else A; r=f[y0:y1,x0:x1]; r[:]=r*(1-A*al)+C*al
# ---- captions: one word at a time (two only where a name or number would break)
JOIN=[j.split() for j in DAY.get('join',[])]   # phrases that stay together on screen
def caps():
    out=[]
    for k in L:
        ws=[(w.upper().strip('.,!?:;…"“”'),a,b) for w,a,b in L[k]['words']]; i=0; q=[]
        while i<len(ws):
            n=1
            for j in JOIN:
                if [x[0] for x in ws[i:i+len(j)]]==[y.upper() for y in j]: n=len(j)
            q.append((' '.join(x[0] for x in ws[i:i+n]),ws[i][1],ws[i+n-1][2])); i+=n
        for i,(tx,a,b) in enumerate(q):
            e=q[i+1][1] if i+1<len(q) and q[i+1][1]-b<.30 else b+.14; out.append([tx,a-.02,max(e-.02,a+.12),k])
    return out
CAPS=caps(); STAMPS=[]; CTAT=None; from cards import make
Y,CARDS,CAPS=make(globals())
CAPS=[[t,a,b,shotkey] for t,a,b in SAYS for shotkey in ['l1']]+[[c[0],c[1],min([c[2]]+[a for _,a,b in SAYS if c[1]<a<c[2]]),c[3]] for c in CAPS]
yy,xx=np.mgrid[0:H,0:W].astype('f4'); VG=(1-.20*np.clip(np.hypot((xx-W/2)/(W/1.35),(yy-H/2)/(H/1.55))-.5,0,1))[...,None]
def grade(f):
    f=f.astype('f4')/255; g=f.mean(2,keepdims=True); f=g+(f-g)*1.20; f=np.clip(f,0,1); f=f+.55*(f-.45)*f*(1-f)*1.6; return np.clip(f,0,1)*255*VG
def sharp(f): b=cv2.GaussianBlur(f,(0,0),1.4); return cv2.addWeighted(f,1.28,b,-.28,0)
if DAY.get('cta'): CTAT=(at(DAY['cta']['from']),at(DAY['cta']['to']))
def shotat(t):
    for s in TL['shots']:
        if s[1]-1e-6<=t<s[2]-1e-6: return s
    return TL['shots'][-1]
SRCF=json.load(open('src.json')) if os.path.exists('src.json') else {}   # shot -> [folder, timeline it was rendered with]
_t={}
def srcpath(i,s,D):
    if s[0] not in SRCF: return f'{D}/f{i:04d}.png'
    d,tl=SRCF[s[0]]; o=_t.setdefault(tl,{q[0]:q for q in json.load(open(tl))['shots']})[s[0]]; a,b=round(o[1]*FPS),round(o[2]*FPS); k=min(i-round(s[1]*FPS),b-a-1); return f'{d}/f{a+k:04d}.png'
def frame(i,D):
    t=i/FPS; s=shotat(t); src=cv2.imread(srcpath(i,s,D))
    if src is None: src=np.zeros((H,W,3),'u1')
    if src.shape[0]!=H: src=cv2.resize(src,(W,H),interpolation=cv2.INTER_CUBIC)
    f=grade(sharp(src[:,:,::-1]))
    u=t-s[1]; 
    if s[0]!='s1' and u<.10: f=np.clip(f*(1+.18*(1-u/.10)),0,255)
    for st in STAMPS:
        if st[0]<=t<st[1]: u=t-st[0]; blit(f,cross(),st[2],st[3],min(1,(st[1]-t)/.08),st[4]*(1+.8*max(0,1-u/.10)**2),st[5])
    cd=next((q for q in CARDS if q[0]<=t<q[1]),None)
    if cd: u=t-cd[0]; p=min(1,u/.16); e=1-(1-p)**3; blit(f,cd[2],W/2,cd[3]+(1-e)*70,min(1,u/.10)*min(1,(cd[1]-t)/.07),.94+.06*e)
    ct=CTAT
    if ct and ct[0]<=t<ct[1]:
        u=t-ct[0]; e=min(1,u/.18); blit(f,cta(),W*.45,1150+(1-e)**2*60,e*min(1,(ct[1]-t)/.12)); blit(f,arrow(),W*.45,1285+14*math.sin(t*11),min(1,max(0,(u-.15)/.15))*min(1,(ct[1]-t)/.12))
    else:
        for tx,a,b,k in CAPS:
            if a<=t<b: u=t-a; p=min(1,u/.10); blit(f,cap(tx),W/2-20,Y[s[3]],1,.86+.14*(1-(1-p)**3)+.05*math.sin(math.pi*p)); break
    return np.clip(f,0,255).astype('u1')
def board(D,out,step=10,w=216,cols=10):
    I=[]
    for i in range(0,NF,step): q=cv2.resize(frame(i,D)[:,:,::-1],(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(q,f'{i/FPS:.1f}',(4,16),0,.5,(0,255,255),1); I.append(q)
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(out,np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]),[1,85])
def render(D,wav,out,procs=4):
    import multiprocessing as mp; q=[NF*i//procs for i in range(procs+1)]
    def w(k):
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','8','-pix_fmt','yuv444p',f'/tmp/pro_part{k}.mp4'],stdin=subprocess.PIPE); [p.stdin.write(frame(i,D).tobytes()) for i in range(q[k],q[k+1])]; p.stdin.close(); p.wait()
    P=[mp.get_context('fork').Process(target=w,args=(k,)) for k in range(procs)]; [p.start() for p in P]; [p.join() for p in P]; open('/tmp/pro_parts.txt','w').write(''.join(f"file '/tmp/pro_part{k}.mp4'\n" for k in range(procs)))
    # ffmpeg's own AAC sometimes adds a spike of several dB on a hard first beat, and which setting does it is luck: try a few, keep the first quiet one
    aac='/tmp/pro_snd.m4a'; best=None
    for k,o in enumerate((['-b:a','256k'],['-b:a','320k'],['-b:a','224k'],['-b:a','256k','-aac_coder','fast'],['-b:a','256k','-af','volume=-0.15dB'],['-b:a','288k','-af','volume=-0.3dB'],['-b:a','256k','-cutoff','18000'])):
        q='/tmp/pro_snd%d.m4a'%k; subprocess.run(['ffmpeg','-v','error','-y','-i',wav,'-c:a','aac',*o,'-t',f'{NF/FPS:.4f}',q],check=True)
        pk=float(subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',q,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr.split('Peak:')[-1].split()[0]); print('aac',' '.join(o),'peak',pk,flush=True)
        if best is None or pk<best[0]: best=(pk,q)
        if pk<=-1.5: break
    aac=best[1]
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/pro_parts.txt','-i',aac,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','16','-maxrate','20M','-bufsize','30M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-t',f'{NF/FPS:.4f}','-movflags','+faststart',out],check=True)
if __name__=='__main__':
    if sys.argv[1]=='board': board(sys.argv[2],sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 10)
    elif sys.argv[1]=='one': cv2.imwrite(sys.argv[4],frame(int(sys.argv[3]),sys.argv[2])[:,:,::-1])
    else: render(sys.argv[2],sys.argv[3],sys.argv[4])
