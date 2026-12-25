from mus import *
# 12 s, 120 bpm, 15 frames a beat. mock-epic boss music in D minor that keeps getting interrupted
OST=[38,38,41,38,45,38,43,41]; CHD=[(50,57,62,65),(46,53,58,62),(43,50,58,62),(45,52,57,61)]
def boss(f0,f1,g=1,ch=True):
    e=math.ceil(f0/3.75)
    while e*3.75<f1-.01:
        f=e*3.75; s=e%16; bar=(e//16)%4; root=[0,-4,-7,-5][bar]
        A('mu',strs(OST[s%8]+12+(root if root>-6 else root+12),.15),f,.62*g,-.25); A('mu',strs(OST[s%8]+(root if root>-6 else root+12),.15,1200),f,.60*g,.2)
        if s in(0,6,8,14): A('mu',taiko(58 if s%8==0 else 74),f,(.95 if s%8==0 else .6)*g)
        if s in(4,12): A('mu',taiko(96,.35),f,.55*g,.3); A('mu',snare(),f,.18*g)
        if ch and s==0: A('mu',choir([n+0 for n in CHD[bar]],1.75),f,.62*g); A('mu',pad(CHD[bar],1.9,1300,.05,.2),f,.40*g)
        if s%2: A('mu',hat(.03),f,.07*g,.4)
        e+=1
boss(0,79)
for f,n,d in ((0,74,.42),(11.25,77,.16),(15,76,.42),(26.25,74,.16),(30,81,.70),(60,77,.24),(67,76,.24)): A('mu',strs(n,d,3400,3),f,.60,.2); A('mu',strs(n-12,d,2400,3),f,.45,-.2)
# a: toast rain
def clack(f,g=1): A('fx',clank(300,.16,20),f,.55*g); A('fx',thud(150,.12),f,.55*g); A('fx',ding(1500,.35),f,.22*g)
def thunk(f,p): A('fx',thud(105,.22),f,1.0,p); A('fx',crunch(.14),f,.55,p); A('fx',boing(210,.28),f+.6,.16,p)
clack(353-360+360,.5); clack(4); clack(14); clack(20)
for f,p in((5,-.5),(14,-.25),(23,.15)): A('fx',whoosh(.16,500,4500),f-4.5,.40,p); thunk(f,p)
for i in range(6): A('fx',tread(),i*4.75+1,.30,-.3+.1*i)
A('fx',whoosh(.34,350,5000),23,.55,.4); A('fx',whoosh(.30,300,2600),27,.35,.2)
for i in range(6): A('fx',clank(r.uniform(520,1100),.10,30),28+i*1.9,.30,.2)
A('fx',tread(1.4),39,.55,.25)
# b: three hits, higher each time
for i,h in enumerate((52,59.5,67)):
    A('fx',whoosh(.10,900,7000,True),h-3,.55); A('fx',clank(620+130*i,.7,7),h,.95,-.1); A('fx',thud(110+15*i,.18),h,.9); A('fx',filt(noise(.3),5000,14000)*np.exp(-tt(.3)*16),h,.30,.3); A('fx',voice([(0,300+40*i),(.4,210),(1,150)],.20,'o',.10),h+1,.16,-.4)
    for q in range(5): A('fx',tick(r.uniform(3000,6000)),h+r.uniform(1,8),.10,r.uniform(-.8,.8))
A('fx',tread(1.2),75,.4); A('fx',tread(1),77.5,.3)
# c: hero pose
A('mu',pad((50,57,62,69),.95,2200,.35,.05),80,.65); A('mu',choir((62,69,74),.75,1,.25,.05),82,.40)
A('fx',squeak(900,1250,.14),82,.35); A('fx',shing(),86,.75,.2); A('fx',squeak(700,480,.16),92,.30); A('fx',riser(.62),80,.22); A('fx',thud(120,.15),98.5,.7); A('fx',whoosh(.34,300,4200),98.5,.70)
# d: slow motion: everything stretches
A('mu',choir((50,57,62,65,69),.92,1,.10,.03),104.5,.85); A('mu',pad((38,50,57,62),.92,1500,.08,.03),104.5,.7); A('mu',taiko(50,1.0),105,1.0)
t=tt(.75); A('fx',filt(noise(.76)[:len(t)],200,900)*np.sin(np.pi*t/.75)*(1+.6*np.sin(2*np.pi*9*t)),105,.55); 
for f in (112,120): A('fx',thud(56,.30),f,.75); A('fx',thud(50,.30),f+3.2,.5)
A('fx',whoosh(.20,400,6000),123,.7)
A('fx',ding(2300,.9),129,.55); A('fx',clank(1250,.6,8),129,.55)           # tink
# e: silence, squeaky helmet, two notes of doubt
A('fx',filt(noise(.62),90,260)*env(tt(.62),.62,.05,.05),131,.10); A('fx',squeak(1050,1500,.15),136.6,.55); A('fx',tick(1800),141.4,.22); A('fx',tick(1800),143.6,.22); A('fx',squeak(1450,1000,.12),144.6,.40); A('mu',pizz(50,.4),141,.55); A('mu',pizz(49,.5),145,.55)
# f: zap
D_=1.08; t=tt(D_); buzz=np.tanh(2.5*saw(100*(1+.02*np.sin(2*np.pi*13*t)),t,30))*(.55+.45*np.sign(np.sin(2*np.pi*27*t)))+.8*filt((rnd.random(len(t))>.94)*rnd.standard_normal(len(t))*4,900,9000)
A('fx',filt(buzz,180,8000)*env(t,D_,.004,.04),150,.50); A('fx',thud(70,.35),150,1.0); A('fx',filt(noise(.12),2000,14000)*np.exp(-tt(.12)*30),150,.8)
t=tt(.98); vf=330*(1+.12*np.sin(2*np.pi*17*t))*(1+.18*t); A('fx',voice([(q/12,330*(1.25 if q%2 else .92)*(1+.03*q)) for q in range(13)],.98,'a',.06,.06),151,.36,-.1)
for i in range(16): A('fx',clank(r.uniform(700,1500),.05,50),150.5+i*2,.22,r.uniform(-.5,.5))
A('fx',slide(120,60,.22),181,.30)
# g: ding, up, down, flat hat
A('fx',clank(300,.2,16),186,.8); A('fx',ding(1760,1.5),186,.85); A('fx',boing(150,.5),186,.45); A('fx',whistle(420,1500,.30,.02),187,.26); A('fx',whistle(1500,360,.36,.03),196.5,.26); A('fx',tread(2),207,.75); A('fx',thud(120,.2),207,.8)
A('mu',taiko(41,1.6),200,1.15); A('mu',choir((38,45,50,53),1.15,1,.05,.55),200,.85); A('mu',pad((26,38,45),1.2,500,.03,.5),200,1.0)      # the big line
A('fx',tick(2100),212,.32); A('fx',tick(2100),216,.32); A('fx',whoosh(.14,400,2600),215,.35); A('fx',thud(150,.14),219,.95); A('fx',crunch(.16),219,.50); A('fx',boing(230,.35),219.5,.26); A('fx',clank(900,.35,10),215,.30,.5)
A('mu',pizz(45,.5),222,.42); A('mu',pizz(44,.6),226,.42)
# i: tea light
A('fx',filt(noise(.7),180,1500)*env(tt(.7),.7,.12,.45),231,.85); A('fx',thud(60,.4),235,.55)
for i,n in enumerate((62,69,74,77,81,86)): A('mu',bell(n,1.4)*.8+pizz(n,1.4),234+i*1.5,.24,-.5+.2*i)
A('mu',pad((50,57,62,66),1.7,1700,.15,.6),236,.75); A('mu',choir((62,66,69),1.2,1,.2,.5),237,.26); A('fx',coin(86)[:int(.3*SR)],236,.18,.4)
A('fx',tread(1.2),241,.4)
for i in range(7): A('fx',ding(r.uniform(2400,4300),.5),258+r.uniform(0,9),.06,r.uniform(-.9,.9))
for f,n in((258,50),(262,53),(266,57),(270,56),(274,53),(278,50),(281.5,49)): A('mu',pizz(n,.4),f,.60,-.1); A('mu',pizz(n+12,.35),f,.25,.2)
A('fx',squeak(1000,1420,.13),249,.40,-.2); A('fx',squeak(1420,980,.15),261,.40,.2); A('fx',squeak(700,1100,.10),272,.35); A('fx',squeak(1100,700,.10),281,.35); A('fx',voice([(0,150),(.5,190),(1,140)],.22,'u',.12),273,.30)
A('fx',shing(.6),285,.45,.2); A('fx',tread(1.4),287,.5); A('fx',riser(.5,140,700),286,.30)
for i in range(4): A('mu',taiko(80+8*i,.3),285+i*3.75,.35+.12*i)
# j: again
boss(300,360); 
for f,n,d in ((300,74,.42),(311.25,77,.16),(315,81,.42),(326.25,79,.16),(330,82,.42),(341.25,81,.16),(345,86,.55)): A('mu',strs(n,d,3400,3),f,.60,.2); A('mu',strs(n-12,d,2400,3),f,.45,-.2)
A('fx',clank(260,.2,18),305,.6)
for i in range(9): A('fx',tread(),300+i*4.75,.30,.3*(-1)**i)
for s,l,p in((313,324,-.4),(324,334,.4)): clack(s,.9); A('fx',whoosh(.16,500,4500),l-4.5,.4,p); thunk(l,p)
A('fx',slide(200,560,.40),331,.10); A('fx',clank(230,.25,15),343,.9); A('fx',ding(1500,.5),343,.4); A('fx',squeak(1300,700,.22),342,.28); A('fx',whoosh(.52,250,5200),343.5,.95); A('fx',whistle(520,1250,.46,.02),344,.13)
A('fx',thud(90,.25),358,1.0); A('fx',crunch(.2),358,.6)
master()
