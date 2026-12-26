"""Fortnite Short: pill (HP + floors). global frames 0..359"""
import os,math
from PIL import Image,ImageDraw,ImageFont
from fo_t import FL
from folw import tab
R=os.path.dirname(os.path.abspath(__file__)); N=360; S=3; F7=lambda s: ImageFont.truetype(R+'/bc8.ttf',int(s)); IM=5; CR=244; SP=304; RE=351  # from RE the bar fills up again while he flips, so frame 359 = frame 0
def floors(f):
    if f<30: return 0
    if f<CR: return FL(f)
    return max(0,int(99*(1-(f-CR)/22)))
def pill(f):
    W,H=760*S,176*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,W-1,H-1),22*S,fill=(16,10,40,204)); d.rounded_rectangle((0,0,11*S,H-1),6*S,fill=(255,206,40,255))
    rf=min(1,max(0,(f-RE)/6)); out=SP<=f<RE; d.text((44*S,46*S),'FORTNITE',font=F7(50*S),fill=(255,255,255,255),anchor='lm')
    if out:
        g=f-SP; p=1+.5*math.exp(-g/3.)*math.cos(g*.7); d.text((W-40*S-105*S,46*S),'FRIED',font=F7(50*S*min(p,1.35)),fill=(255,90,80,255),anchor='mm')
    else:
        n=floors(f); s=str(n); nw=d.textlength('99',font=F7(50*S)); d.text((W-40*S-nw-14*S,46*S),'FLOORS',font=F7(50*S),fill=(206,200,226,255),anchor='rm'); b=1+(.10 if 30<=f<125 and f%4<2 else 0); d.text((W-40*S-nw/2,46*S),s,font=F7(50*S*b),fill=(255,220,70,255) if 30<=f<CR else (255,255,255,255),anchor='mm')
    x0,y0,x1,y1=44*S,92*S,W-40*S,140*S; d.rectangle((x0-3*S,y0-3*S,x1+3*S,y1+3*S),fill=(232,228,245,255)); d.rectangle((x0,y0,x1,y1),fill=(36,26,66,255)); L=x1-x0; hp=100 if f<IM else int(100*rf) if f>=RE else 1 if not out else 0
    lg=1 if f<IM else .012+.988*max(0,1-(f-IM-3)/9)**1.5; d.rectangle((x0,y0,x0+L*lg,y1),fill=(255,255,255,255)) if IM<=f<IM+12 else None
    if hp: d.rectangle((x0,y0,x0+max(L*hp/100,9*S),y1),fill=(74,214,72,255) if hp>1 else (255,60,60,255) if f%14<9 else (255,190,190,255))
    d.text((W/2,(y0+y1)/2+1*S),f'HP {hp}',font=F7(40*S),fill=(255,255,255,255),anchor='mm',stroke_width=3*S,stroke_fill=(16,10,40,255)); return im.resize((W//S,H//S),Image.LANCZOS)
def hud(f):
    O=Image.new('RGBA',(1080,1920),(0,0,0,0)); sh=0
    for h in (IM,CR,SP): g=f-h; sh+=int(10*math.sin(g*2.4)*math.exp(-g/4)) if 0<=g<16 else 0
    O.alpha_composite(pill(f),(160+sh,150)); O.alpha_composite(tab(f,4,'COMMENT THE NEXT GAME','FOLLOW TO SEE IT',310,353,(255,206,40,255),(16,10,40,204)),(160+sh,334)); return O
if __name__=='__main__':
    os.makedirs('o/hud',exist_ok=True)
    for f in range(N): hud(f).save(f'o/hud/{f:04d}.png',compress_level=1)
