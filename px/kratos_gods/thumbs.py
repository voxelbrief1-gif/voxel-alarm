# thumbnails (1280x720), part covers (1920x1080), Short cover (1080x1920). GOD OF WAR big on each.
from vid import *
GOLD=(255,206,40)
def tx(s,size,fill=(255,255,255),st=(10,10,14),sw=.055,fnt='Anton-Regular',rot=0):
    f=FN(fnt,size); w=int(f.getlength(s)+size*.5); h=int(size*1.55); im=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(im).text((w/2,h/2),s,font=f,fill=fill,anchor='mm',stroke_width=int(size*sw),stroke_fill=st)
    a=im.split()[3].filter(ImageFilter.GaussianBlur(size*.06)); b=Image.new('RGBA',im.size,(0,0,0,0)); b.putalpha(a.point(lambda v:int(v*.75))); o=Image.new('RGBA',im.size,(0,0,0,0)); o.alpha_composite(b,(0,int(size*.05))); o.alpha_composite(im); return np.asarray(o.rotate(rot,Image.BICUBIC,expand=True))
def base(f,W,H,gain=1.,sat=1.18,cx=.5,cy=.5,z=1.0,con=.10): x=cv2.imread(f'th/{f}.png')[:,:,::-1]; s=max(W/x.shape[1],H/x.shape[0])*z; x=cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); h,w=x.shape[:2]; X=int((w-W)*cx); Y=int((h-H)*cy); return grade(x[Y:Y+H,X:X+W],sat,con,gain,.18)
def logo(x,cx,cy,size,rot=0):
    h,w=x.shape[:2]; y,X=np.mgrid[0:h,0:w].astype('f4'); k=np.exp(-((y-cy)/(size*.95))**4-((X-cx)/(size*4.6))**6)*.42; x[:]=(x*(1-k[...,None])).astype('u1'); over(x,tx('GOD OF WAR',size,(255,255,255),(150,16,20),.05,'CinzelBlack',rot),cx,cy)
def save(x,n):
    im=Image.fromarray(x); os.makedirs('final',exist_ok=True); q=94
    while True:
        im.save(f'final/{n}.jpg',quality=q,subsampling=0)
        if os.path.getsize(f'final/{n}.jpg')<1.9e6 or q<70: break
        q-=4
    print(n,'%.0f'%cv2.cvtColor(x,cv2.COLOR_RGB2GRAY).mean())
def part(x,t,n): logo(x,960,150,132); over(x,tx(t,128,GOLD),960,835); over(x,tx(f'PART {n}/3',96,(20,20,24),GOLD,.16),960,985); return x
if __name__=='__main__':
    P='1920x1080'
    x=base('t1_'+P,1280,720,.68); logo(x,640,96,134); over(x,tx('NOW WHAT?',150,GOLD),860,585); save(x,'PX_L_thumb_A')
    x=base('t2_'+P,1280,720,.96); logo(x,470,105,118); over(x,tx('WHY IS SHE ALIVE?',118,GOLD),455,620); save(x,'PX_L_thumb_B')
    x=base('t3_'+P,1280,720,.74); logo(x,640,96,134); over(x,tx('WHAT DID HE DO?',134,GOLD),500,605); save(x,'PX_L_thumb_C')
    save(part(base('t1c_'+P,1920,1080,.80),'WHY IS THE SEA RISING?',1),'PX_P1_cover'); save(part(base('t5_'+P,1920,1080,1.05),'WHAT IS COMING FOR THEM?',2),'PX_P2_cover'); save(part(base('t2b_'+P,1920,1080,1.0),'WHO DID HE SPARE?',3),'PX_P3_cover')
    x=base('sc_1080x1920',1080,1920,.82); logo(x,540,500,134); over(x,tx('ONE GOD DID THIS?',150,GOLD),540,1400); save(x,'PX_S_cover')
