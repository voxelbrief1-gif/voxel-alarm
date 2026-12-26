"""series tab under the pill, opens into the follow promise. tab(frame, no, line1, line2, in, out, accent) -> RGBA 760x210, paste at pill x, pill bottom+8"""
import os
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.abspath(__file__)); F=lambda s: ImageFont.truetype(R+'/bc8.ttf',int(s)); S=3
def ease(x): x=min(1,max(0,x)); return 1-(1-x)**3
def tab(f,no,a,b,t0,t1,ac,bg):
    W,H=760*S,210*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); t=f'GAME KITCHEN #{no}'; ft=F(34*S); w0=d.textlength(t,font=ft)+68*S
    k=ease((f-t0)/6)*(1-ease((f-t1)/4)); w=w0+(W-w0)*k; h=(50+144*k)*S
    d.rounded_rectangle((0,0,w-1,h-1),14*S,fill=bg); d.rounded_rectangle((0,0,11*S,h-1),6*S,fill=ac); d.text((40*S,26*S),t,font=ft,fill=(214,210,220,255),anchor='lm')
    if k>.6:
        al=int(255*(k-.6)/.4); L=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(L); q.text((40*S,86*S),a,font=F(72*S),fill=(255,255,255,al),anchor='lm'); q.text((40*S,154*S),b,font=F(72*S),fill=ac[:3]+(al,),anchor='lm'); im.alpha_composite(L)
    return im.resize((760,210),Image.LANCZOS)
