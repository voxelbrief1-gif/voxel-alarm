import sys,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
# HUD: one text block, "SILKSONG FLEA HUNT" + n/12. global frames 0..494, loops
FD=os.environ.get('FD','/home/user/fonts'); N=465; CNT=[(122,2),(133,3),(197,10),(277,12)]; SN=460
F7=lambda s: ImageFont.truetype(''+FD+'/bc8.ttf',s)
fl=Image.open('art/p_f_big.png').convert('RGBA'); fl.thumbnail((118,118),3)
def cnt(f):
    if f>=SN: return [12,9,6,4,2][f-SN]
    if f<122: return 1
    n=1
    for a,v in CNT:
        if f>=a: p=n; n=min(v,p+1+int((f-a)/2.2))      # counts up quickly, one by one
    return n
def last(f): 
    k=[g for g in range(max(0,f-9),f+1) if cnt(g)!=cnt((g-1)%N)]; return f-k[-1] if k else 99
def hud(f):
    S=2; W,H=720*S,130*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); done=cnt(f)==12 and f<SN; red=f>=SN or f<10
    d.rounded_rectangle((0,12*S,690*S,118*S),14*S,fill=(10,14,24,190)); bar=(70,230,130,255) if done else ((255,86,70,255) if red else (60,214,255,255)); d.rounded_rectangle((0,12*S,9*S,118*S),5*S,fill=bar)
    k=last(f); pop=1+.34*math.exp(-k/2.6)*math.cos(k*.9) if k<12 else 1
    q=94/fl.height; i=fl.resize((int(fl.width*S*q),int(fl.height*S*q)),3); im.alpha_composite(i,(24*S,18*S)); x0=130*S
    d.text((x0,66*S),'SILKSONG FLEA HUNT',font=F7(45*S),fill=(255,255,255,255),anchor='lm'); x1=x0+d.textlength('SILKSONG FLEA HUNT',font=F7(45*S))+26*S
    a=str(cnt(f)); c=(120,255,170,255) if done else ((255,120,104,255) if red else (255,255,255,255)); w=d.textlength('12',font=F7(76*S))
    d.text((x1+w/2,65*S),a,font=F7(int(76*S*pop)),fill=c,anchor='mm'); d.text((x1+w+9*S,65*S),'/12',font=F7(60*S),fill=(196,206,222,255),anchor='lm')
    im=im.resize((W//S,H//S),Image.LANCZOS); dx=0
    if red: g=(f-SN)%N; dx=int(9*math.sin(g*2.4)*math.exp(-g/4))
    O=Image.new('RGBA',(1080,1920),(0,0,0,0)); O.alpha_composite(im,(64+dx,112)); return O
if __name__=='__main__':
    os.makedirs('o/hud',exist_ok=True); prev={}
    for f in range(N):
        key=(cnt(f),min(last(f),12),f>=SN or f<10,(f-SN)%N if (f>=SN or f<10) else 0)
        if key not in prev: prev[key]=hud(f)
        prev[key].save(f'o/hud/{f:04d}.png',compress_level=1)
