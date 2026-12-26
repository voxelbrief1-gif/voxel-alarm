# the long's sound: laud.py tl_long.json vo_long.wav mix.wav   every effect hangs on a shot
import sys,json; from gsnd import *; from tl import shots
TL=json.load(open(sys.argv[1])); T=TL['T']; V,_=sf.read(sys.argv[2]); S_=shots(TL); A={n:(a,b) for a,b,n in S_}; m=Mix(T); P=m.put; at=lambda n:A[n][0]; du=lambda n:A[n][1]-A[n][0]
def w(p,k,n=0): return [x[1] for q in TL['P'] if q['id']==p for x in q['words'] if x[0].lower().strip('.,?!:').startswith(k)][n]
DAYS=set('p01b p02a p02b p02d p02e p03d p03e p05d p05e p06a p07b p07c p08b p09c p09d p09e p09f p09g p29d'.split()); 
i=0
while i<len(S_):        # beds: day (birds and sea), storm (rain), still hall air
    a,b,n=S_[i]; p=int(n[1:3]); bed=lambda n:'day' if n in DAYS or int(n[1:3])<=8 else 'sea' if 9<=int(n[1:3])<=14 else 'rain' if (n>='p15d' and int(n[1:3])<=23 and int(n[1:3]) not in(20,21,22)) or n in('p25b',) else 'dead' if 20<=int(n[1:3])<=31 else 'wind'
    j=i
    while j+1<len(S_) and bed(S_[j+1][2])==bed(n): j+=1
    d=S_[j][1]-a+.3; k=bed(n); X=dict(day=lambda:birds(d)*.9+sea(d)*.16,sea=lambda:sea(d)*.55+wind(d)*.16,rain=lambda:rainy(d)*.85+wind(d)*.18,dead=lambda:wind(d)*.34,wind=lambda:wind(d)*.55)[k](); P(a-.1,X,.62); i=j+1
last=''
for a,b,n in S_:
    if n[:3]!=last and a>0: P(a-.2,whoosh(.5),.42)
    elif int(a*7)%3==0: P(a-.12,whoosh(.34),.22)
    last=n[:3]
K=dict(p01a=.85,p03c=.7,p05c=.75,p08a=.62,p13c=.6,p15b=.6,p18c=.6,p20e=.75,p27c=.4)      # gods go to pieces
import re; src=open('shots.py').read()
for n,t0 in K.items():
    x=re.search(r"def %s\(.*?(?=\ndef |\Z)"%n,src,re.S)[0]; g=re.search(r"kill\([^,]+,q,([\d.]+)",x); t0=float(g[1]) if g else t0; P(at(n),links(t0,7),.55); P(at(n)+t0,shatter(),1.0); P(at(n)+t0,sub(),.5)
P(at('p01b')-.2,roar(du('p01b')+.5),.75); P(at('p02f'),links(1.0),.5); P(at('p02e')+.2,sub(),.7); P(at('p03b')+du('p03b')*.42,wind(1.6),.9); P(at('p04b'),links(.9),.45); P(at('p04c'),bell(62),.7); P(at('p05b'),links(1.2),.45); P(at('p06b'),rumble(du('p06b'),32),.45); P(at('p06b')+.2,lg(1.),.35); P(at('p06c'),links(.8),.35); P(at('p07a'),sub(),.5); P(at('p07c')+.3,clang(),.25)
P(at('p09a')-.3,roar(3.6),1.0); P(at('p09b')-.2,roar(du('p09b')+.8),1.1); P(at('p09a')-.3,thunder(2.6),.5); [P(at(n),roar(du(n)+.2),.38) for n in('p09d','p09e','p09f','p09g')]; P(at('p09h'),sub(),.6); P(at('p10b')+.3,tick(8),.7); P(at('p10b')+.5,tick(12),.6); P(at('p10b')+.95,tick(9),.6); P(at('p11b'),wind(du('p11b')),.6); P(at('p12b'),sub(),.5)
P(at('p13b')+.4,creak(1.6),.6); P(at('p13d'),creak(1.),.7); P(at('p13d')+.2,soul(du('p13d')+.8),1.2); P(at('p14a'),soul(du('p14a')),1.0); P(at('p15a'),bell(74),.6); P(at('p15c'),thunder(),.55); P(at('p15d')+.30,thunder(),.9); P(at('p15e')+.6,thunder(2.2),.45); P(at('p16a')+.1,switch(),.9); P(at('p16a')+.12,bell(81),.4); P(at('p16d'),switch(),.6); P(at('p17a'),thunder(2.4),.4); P(at('p17c'),flies(du('p17c')),.7); P(w('p17','hear'),sub(),.5)
P(at('p18a'),flies(du('p18a')+.2,1.6),1.2); P(at('p18b'),whoosh(.7),1.0); P(at('p18b')+.4,whoosh(.5),.6); P(at('p18c')+.7,flies(du('p18c')+du('p18d')+du('p18e')-.6,1.4),1.0)
for s,f in(('a',lambda:roar(1.2)),('b',lambda:soul(1.2)*1.4),('c',switch),('d',lambda:flies(1.1,1.6))): P(at('p19'+s),f(),.8); P(at('p19'+s),boom(.6),.55)
P(at('p20c')+.45*du('p20c'),wither(du('p20c')*.55),.6); P(at('p20d'),chime((78,83)),.35); [P(at(n),wither(du(n)+.2),1.0) for n in('p22a','p22b','p22c','p22d')]; P(at('p22a')-.7,swell(.7),.4); P(at('p22d'),sub(),.7); P(at('p23c'),bell(69),.5); P(at('p24a'),sub(),.5); P(at('p25c')+.2,sub(),.4); P(at('p25d'),clang(),.35); P(at('p26c'),links(.8),.45); P(at('p26d'),clang(),.4); P(at('p26d')+.3,clang(),.25)
P(at('p27a'),thunder(),.8); P(at('p27a')+1.65,thunder(2.),.5); P(at('p27b')+.2,sub(),.5); P(at('p27d'),shatter(2.6),1.1); P(at('p27d'),thunder(3.),.8); P(at('p28d'),shatter(1.8),.4); P(at('p28f'),roar(du('p28f')+.4),.4); P(at('p29b')+.3,creak(1.5),.6); P(at('p29b')+du('p29b')*.45,soul(2.4),.9); P(at('p29c'),flt(nz(int(du('p29c')*SR)),120,500)*env(int(du('p29c')*SR),.3,.4)*.5,.9); P(at('p30a'),roar(1.5),.5); P(at('p30b'),flies(.9,1.6),.9); P(at('p30c'),wither(1.),.8); P(at('p30d'),bell(62),.8); P(at('p30d'),sub(),.6)
P(at('p31a'),chime(),.8); P(at('p31b'),chime((69,74)),.35); P(at('p31d'),chime((74,81,86,90)),.8); P(at('p31d'),whoosh(1.2),.6); P(at('p31e'),chime((78,81,85)),.45); P(at('p31f')+.1,links(.5,5),.8); P(at('p32a'),sea(du('p32a')),.7); kn=at('p32c')+.75*du('p32c'); [P(kn+.32*k,knock()[:int(.17*SR)],1.1) for k in range(3)]; P(at('p33a'),links(1.),.6); P(at('p33a')+.6*du('p33a'),boom(.7),.35); P(at('p33c'),wind(du('p33c')),1.2); P(at('p33e'),sub(),.5)
P(at('p34a'),soul(3.),.5); P(at('p34b'),bell(69),.6); P(at('p34c'),swell(1.2),.35); P(at('p35a'),sub(),.35); P(at('p36a'),sub(),.6); P(at('p36c'),bell(62),.5); P(at('p36d'),sub(),.8); P(w('p36','name'),boom(1.),.45); P(T-1.6,swell(1.5),.35)
f=lambda n:at(n)
score(m,[(0,f('p02a')-.1,1),(f('p02a')-.1,f('p03a'),3),(f('p03a'),f('p06a'),3),(f('p06a'),f('p08a'),4),(f('p08a'),f('p09a')-.3,0),(f('p09a')-.3,f('p10a'),4),(f('p10a'),f('p12a'),2),(f('p12a'),f('p13a'),1),(f('p13a'),f('p16a'),3),(f('p16a'),f('p17a'),2),(f('p17a'),f('p18a')-.4,1),(f('p18a'),f('p20a'),4),(f('p20a'),f('p21a')-.6,2),(f('p21a')-.6,f('p22a'),0),(f('p22a'),f('p23a'),2),(f('p23a'),f('p24a'),1),(f('p24a'),f('p27a'),3),(f('p27a'),f('p28a'),4),(f('p28a'),f('p29a')-.4,1),(f('p29a')-.4,f('p31a')-.3,3),(f('p31a')-.3,f('p32a'),2),(f('p32a'),f('p34a')-.3,2),(f('p34a')-.3,f('p36a'),3),(f('p36a'),T,1)],78)
finish(m,V,sys.argv[3],mdb=-26.5,xg=.55)
