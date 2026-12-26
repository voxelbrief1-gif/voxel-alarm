"""Elden Ring Short: pill (boss bar + deaths) and the big line. global frames 0..359"""
import os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from folw import tab
R=os.path.dirname(os.path.abspath(__file__)); N=360; S=3; F7=lambda s: ImageFont.truetype(R+'/bc8.ttf',int(s))
def FC(s): f=ImageFont.truetype(R+'/cinzel.ttf',int(s)); f.set_variation_by_axes([700]); return f
HIT=((52,.70),(59.5,.36),(67,.045)); Z0=150; TICK=236; T0,T1=200,232
def hp(f):
    v=1.
    for h,x in HIT:
        if f>=h: v=x
    if f>=Z0: v=.045+.955*min(1,max(0,(f-Z0-3)/26))**.8
    return v
def lag(f): return max(hp(g) for g in range(max(0,int(f)-9),int(f)+1)) if f<Z0 else hp(f)
def pill(f):
    W,H=760*S,176*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,W-1,H-1),22*S,fill=(12,10,16,200)); d.rounded_rectangle((0,0,11*S,H-1),6*S,fill=(226,168,62,255))
    d.text((44*S,46*S),'ELDEN RING',font=F7(50*S),fill=(255,255,255,255),anchor='lm'); n=100 if f>=TICK else 99; g=f-TICK; p=1+.45*math.exp(-g/3.)*math.cos(g*.7) if g>=0 else 1
    nw=d.textlength('100',font=F7(50*S)); d.text((W-40*S-nw-14*S,46*S),'DEATHS',font=F7(50*S),fill=(200,196,190,255),anchor='rm'); d.text((W-40*S-nw/2,46*S),str(n),font=F7(50*S*p),fill=(255,84,70,255) if g>=0 else (255,255,255,255),anchor='mm')
    x0,y0,x1,y1=44*S,92*S,W-40*S,140*S; d.rectangle((x0-3*S,y0-3*S,x1+3*S,y1+3*S),fill=(150,118,62,255)); d.rectangle((x0,y0,x1,y1),fill=(30,16,16,255)); L=x1-x0; d.rectangle((x0,y0,x0+L*lag(f),y1),fill=(240,196,70,255)); v=hp(f); z=Z0<=f<Z0+32; d.rectangle((x0,y0,x0+max(L*v,1),y1),fill=(120,190,255,255) if z and int(f)%4<2 else (196,26,30,255)); d.rectangle((x0,y0,x0+max(L*v,1),y0+9*S),fill=(255,255,255,46))
    d.text((W/2,(y0+y1)/2+1*S),'BOSS: THE TOASTER',font=F7(38*S),fill=(255,255,255,255),anchor='mm',stroke_width=3*S,stroke_fill=(20,8,10,255)); return im.resize((W//S,H//S),Image.LANCZOS)
def big(f):
    """dark band + red capitals"""
    a=min(1,max(0,(f-T0)/8))*min(1,max(0,(T1-f)/4)); O=Image.new('RGBA',(1080,1920),(0,0,0,0))
    if a<=0: return O
    y,h=300,120; b=Image.new('L',(1,1920),0); [b.putpixel((0,k),int(205*a*max(0,1-(abs(k-y)/(h*1.25))**4))) for k in range(y-160,y+160)]; O.paste((4,2,4,255),(0,0),b.resize((1080,1920)))
    k=1+.05*(f-T0)/32; L=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(L); t='YOU ARE TOAST'; ft=FC(104*k); d.text((540,y),t,font=ft,fill=(224,36,28,int(255*a)),anchor='mm'); g=L.filter(ImageFilter.GaussianBlur(16)); O.alpha_composite(g); O.alpha_composite(L); return O
def hud(f):
    q=min(1,max(0,(f-T0+3)/3)) if f<T1 else max(0,1-(f-T1)/3); O=big(f)
    if q<1:
        im=pill(f)
        if q>0: im.putalpha(im.getchannel('A').point(lambda v:int(v*(1-q))))
        tb=tab(f,3,'FORTNITE IS NEXT','FOLLOW TO SEE IT',262,350,(226,168,62,255),(12,10,16,200))
        if q>0: tb.putalpha(tb.getchannel('A').point(lambda v:int(v*(1-q))))
        sh=0
        for h in [x for x,_ in HIT]+[TICK]: g=f-h; sh+=int(9*math.sin(g*2.4)*math.exp(-g/4)) if 0<=g<16 else 0
        O.alpha_composite(im,(160+sh,150)); O.alpha_composite(tb,(160+sh,334))
    return O
if __name__=='__main__':
    os.makedirs('o/hud',exist_ok=True)
    for f in range(N): hud(f).save(f'o/hud/{f:04d}.png',compress_level=1)
