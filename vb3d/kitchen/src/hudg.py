"""HUD for the GTA 6 kitchen Short: one pill, "GTA 6 WANTED LEVEL" + six slots. stars on -> go out one by one -> come back as donuts. global frames 0..359, loops"""
import os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.abspath(__file__)); N=360; F7=lambda s: ImageFont.truetype(R+'/bc8.ttf',s); S=3
OUT=[219+i*6 for i in range(6)]          # star i goes dark (from the right)
DON=[326+i*2.2 for i in range(6)]        # donut i pops in
def star(d,cx,cy,r,fill,out=None,w=0):
    P=[(cx+(r if k%2==0 else r*.46)*math.sin(k*math.pi/5),cy-(r if k%2==0 else r*.46)*math.cos(k*math.pi/5)) for k in range(10)]; d.polygon(P,fill=fill)
    if out: d.line(P+[P[0],P[1]],fill=out,width=w,joint='curve')
def donut(im,cx,cy,r):
    d=ImageDraw.Draw(im); d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(214,140,70,255)); q=r*.90; d.ellipse((cx-q,cy-q,cx+q,cy+q),fill=(255,112,170,255)); h=r*.34; d.ellipse((cx-h*1.25,cy-h*1.25,cx+h*1.25,cy+h*1.25),fill=(214,140,70,255)); d.ellipse((cx-h,cy-h,cx+h,cy+h),fill=(24,16,34,255))
    for k,c in enumerate(((255,225,60),(80,200,255),(255,255,255),(130,235,90),(255,225,60),(190,110,255),(80,200,255))): a=k*.9+.3; x,y=cx+r*.64*math.cos(a),cy+r*.64*math.sin(a); b=a*2.3; l=r*.13; d.line((x-l*math.cos(b),y-l*math.sin(b),x+l*math.cos(b),y+l*math.sin(b)),fill=(*c,255),width=max(2,int(r*.10)))
def state(f,i):
    j=5-i
    if f>=DON[i]: return 'd',f-DON[i]
    if f>=OUT[j]: return 'o',f-OUT[j]
    return 's',99
def hud(f):
    W,H=760*S,176*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); don=f>=DON[0]; off=f>=OUT[-1] and not don
    d.rounded_rectangle((0,0,W-1,H-1),22*S,fill=(12,10,24,196)); blink=(f//4)%2; bar=(255,112,170,255) if don else (120,126,140,255) if off else ((255,60,70,255) if blink else (60,130,255,255)); d.rounded_rectangle((0,0,11*S,H-1),6*S,fill=bar)
    d.text((W/2+6*S,38*S),'GTA 6 WANTED LEVEL',font=F7(44*S),fill=(255,255,255,255),anchor='mm')
    for i in range(6):
        k,t=state(f,i); cx=(106+i*112)*S; cy=114*S
        if k=='s': tw=1+.05*math.sin(f*.8+i); star(d,cx,cy,47*S*tw,(255,255,255,255) if (f+i*2)%16>3 or f<20 else (255,214,90,255))
        elif k=='o': e=max(0,1-t/5); star(d,cx,cy,47*S*(1+.25*e),(70+int(150*e),72+int(150*e),88+int(130*e),110+int(120*e)),(150,155,170,150),2*S)
        else: p=1+.55*math.exp(-t/2.4)*math.cos(t*.8); donut(im,cx,cy,44*S*p); d=ImageDraw.Draw(im)
    im=im.resize((W//S,H//S),Image.LANCZOS); g=f-DON[0]; dx=int(8*math.sin(g*2.4)*math.exp(-g/5)) if 0<=g<18 else 0
    O=Image.new('RGBA',(1080,1920),(0,0,0,0)); O.alpha_composite(im,(160+dx,150)); return O
if __name__=='__main__':
    os.makedirs('o/hud',exist_ok=True)
    for f in range(N): hud(f).save(f'o/hud/{f:04d}.png',compress_level=1)
