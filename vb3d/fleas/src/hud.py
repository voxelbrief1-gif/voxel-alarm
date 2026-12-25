import sys,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
# HUD: one text block, "SILKSONG FLEA HUNT" + n/12. global frames 0..494, loops
FD=os.environ.get('FD','/home/user/fonts'); N=495; CNT=[(122,4),(197,10),(277,12)]; SN=490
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
    S=2; W,H=600*S,200*S; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); done=cnt(f)==12 and f<SN; red=f>=SN or f<10
    d.rounded_rectangle((0,14*S,536*S,184*S),16*S,fill=(10,14,24,184)); bar=(70,230,130,255) if done else ((255,86,70,255) if red else (60,214,255,255)); d.rounded_rectangle((0,14*S,10*S,184*S),5*S,fill=bar)
    k=last(f); pop=1+.34*math.exp(-k/2.6)*math.cos(k*.9) if k<12 else 1
    i=fl.resize((int(fl.width*S*1.05),int(fl.height*S*1.05)),3); im.alpha_composite(i,(26*S,38*S))
    d.text((164*S,30*S),'SILKSONG FLEA HUNT',font=F7(43*S),fill=(255,255,255,255))
    a=str(cnt(f)); c=(120,255,170,255) if done else ((255,120,104,255) if red else (255,255,255,255)); w=d.textlength('12',font=F7(88*S))
    d.text((164*S+w/2,130*S),a,font=F7(int(88*S*pop)),fill=c,anchor='mm'); d.text((164*S+w+14*S,130*S),'/ 12',font=F7(88*S),fill=(196,206,222,255),anchor='lm')
    im=im.resize((W//S,H//S),Image.LANCZOS); dx=0
    if red: g=(f-SN)%N; dx=int(9*math.sin(g*2.4)*math.exp(-g/4))
    O=Image.new('RGBA',(1080,1920),(0,0,0,0)); O.alpha_composite(im,(72+dx,170)); return O
if __name__=='__main__':
    os.makedirs('o/hud',exist_ok=True); prev={}
    for f in range(N):
        key=(cnt(f),min(last(f),12),f>=SN or f<10,(f-SN)%N if (f>=SN or f<10) else 0)
        if key not in prev: prev[key]=hud(f)
        prev[key].save(f'o/hud/{f:04d}.png',compress_level=1)
