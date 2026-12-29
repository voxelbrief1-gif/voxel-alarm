# captions' height, and the cards: quote (a source's own sentence), comment (a viewer's own words), steps (the picture to save)
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from anchors import D,TL,T,at,cl
K=2; INK=(14,18,30,255); CY=(38,214,255,255)
def base(w,h,r,fill,bar):
    im=Image.new('RGBA',((w+60)*K,h+60*K),(0,0,0,0)); sh=Image.new('RGBA',im.size,(0,0,0,0)); o=30*K; ImageDraw.Draw(sh).rounded_rectangle((o,o+8*K,o+w*K,o+h+8*K),r*K,fill=(0,0,0,150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14*K))); d=ImageDraw.Draw(im); d.rounded_rectangle((o,o,o+w*K,o+h),r*K,fill=fill)
    if bar: d.rounded_rectangle((o,o,o+14*K,o+h),7*K,fill=CY)
    return im,d,o
def done(im): a=np.asarray(im.resize((im.width//K,im.height//K),Image.LANCZOS),'f4'); return a[...,:3]*a[...,3:]/255,a[...,3:]/255
def wrap(q,f,w):
    out=[[]]
    for x in q.split():
        if out[-1] and f.getlength(' '.join(out[-1]+[x]))>w: out.append([])
        out[-1].append(x)
    return out
def para(d,lines,f,x0,y,lh,mark,hh):
    fl=[cl(w) for l in lines for w in l]; m=[cl(w) for w in mark.split()] if mark else []; st=next((i for i in range(len(fl)) if m and fl[i:i+len(m)]==m),-99); sp=f.getlength(' '); i=0
    if m and st<0: raise SystemExit('STOP: marked words not in the card: '+mark)
    for l in lines:
        x=x0
        for j,w in enumerate(l):
            wl=f.getlength(w)
            if st<=i<st+len(m): d.rectangle((x-5*K,y+4*K,x+wl+(sp if i<st+len(m)-1 and j<len(l)-1 else 5*K),y+hh*K),fill=(255,214,64,255))
            d.text((x,y),w,font=f,fill=INK); x+=wl+sp; i+=1
        y+=lh
    return y
def fit(FT,name,size,tx,w):
    f=FT(name,size*K)
    while f.getlength(tx)>w*K: size-=2; f=FT(name,size*K)
    return f
def M(FT,s,v): f=FT('Montserrat',s*K); f.set_variation_by_axes([v]); return f
def quote(c,FT):
    w=900; f=M(FT,50,700); L=wrap(c['text'],f,(w-98)*K); im,d,o=base(w,(44+66*len(L)+22+50+34)*K,26,(248,249,252,255),1); y=para(d,L,f,o+50*K,o+36*K,66*K,c.get('mark'),58); d.text((o+50*K,y+16*K),c['src'],font=fit(FT,'Anton-Regular',42,c['src'],w-90),fill=(30,84,190,255)); return done(im)
def comment(c,FT):
    w=860; f=M(FT,44,600); L=wrap(c['text'],f,(w-80)*K); im,d,o=base(w,(40+70+58*len(L)+28)*K,34,(250,250,252,255),0); p=40*K; y=o+30*K; h=c['who']
    d.ellipse((o+p,y,o+p+52*K,y+52*K),fill=(92,60,190,255)); d.text((o+p+26*K,y+26*K),h.lstrip('@')[0].upper(),font=M(FT,34,800),fill=(255,255,255,255),anchor='mm'); d.text((o+p+70*K,y+26*K),h,font=M(FT,36,700),fill=INK,anchor='lm'); d.text((o+w*K-p,y+26*K),c.get('where','COMMENT'),font=FT('Anton-Regular',28*K),fill=(120,126,140,255),anchor='rm'); para(d,L,f,o+p,y+70*K,58*K,c.get('mark'),52); return done(im)
def steps(c,FT):
    w=940; n=len(c['steps']); im,d,o=base(w,(176+128*n)*K,30,(9,12,20,236),1); s=c.get('side','SAVE THIS'); fs=FT('Anton-Regular',60*K); d.text((o+(w-44)*K,o+68*K),s,font=fs,fill=(255,255,255,255),anchor='rm'); d.text((o+54*K,o+68*K),c['title'],font=fit(FT,'Anton-Regular',60,c['title'],w-140-fs.getlength(s)/K),fill=CY,anchor='lm'); d.line((o+50*K,o+126*K,o+(w-46)*K,o+126*K),fill=(255,255,255,70),width=3*K); sz=min(fit(FT,'Anton-Regular',56,t,w-206).size for t in c['steps'])
    for i,t in enumerate(c['steps']): y=o+(202+128*i)*K; d.ellipse((o+50*K,y-42*K,o+134*K,y+42*K),fill=CY); d.text((o+92*K,y),str(i+1),font=FT('Anton-Regular',58*K),fill=(9,12,20,255),anchor='mm'); d.text((o+164*K,y),t,font=FT('Anton-Regular',sz),fill=(255,255,255,255),anchor='lm')
    return done(im)
def note(c,FT):
    "one small line in the caption's own look (box, cyan bar); the captions rest while it is there"
    f=fit(FT,'Anton-Regular',c.get('size',62),c['text'].upper(),760); t=c['text'].upper(); w=int(f.getlength(t)/K)+84; im,d,o=base(w,118*K,18,(9,12,20,205),1); d.text((o+(w/2+6)*K,o+59*K),t,font=f,fill=(255,255,255,255),anchor='mm'); return done(im)
def make(G):
    FT,CAPS=G['FT'],G['CAPS']; y=D.get('caption_y',{'*':1470}); Y={s[3]:y.get(s[3],y['*']) for s in TL['shots']}
    C=[(at(c['from']),at(c['to']),{'quote':quote,'comment':comment,'steps':steps,'note':note}[c['kind']](c,FT),c.get('y',1440)) for c in D.get('cards',[])]
    for a,b,p,cy in C:
        h,w=p[0].shape[:2]
        if cy-h/2<150 or cy+h/2>1830: print(f'WARN card at {a:.2f} s leaves the safe area ({cy-h/2:.0f} to {cy+h/2:.0f})')
    CAPS=[c for c in CAPS if not any(a-.12<=c[1]<b for a,b,_,_ in C)]
    for c in CAPS:
        c[2]=min([c[2],T]+[a for a,_,_,_ in C if c[1]<a<c[2]]+[s[2] for s in TL['shots'] if s[1]-.05<=c[1]<s[2]-.05][:1])
    return Y,C,CAPS
