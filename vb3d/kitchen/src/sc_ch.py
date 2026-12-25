from stage import *
# S1 chase, 60 frames, straight at the lens
N=60; V=.030    # m per frame
def P(f,lag=0,ph=0,am=.055,x0=0): y=1.02-V*f+lag; return (x0+am*S(y*7.2+.9+ph),y)
def build(k=0):
    stage(); backdrop(1.75)
    if k: turned(lambda:backdrop(1.0),math.pi/2,(0,-.05,0))
    r=random.Random(4)
    for y in (1.0,.2,-.6,-1.3): lights((0,y,0),.8)
    h=Car('red'); drive(h,-1,N+1,lambda f:P(f),drift=1.0,extra=lambda f:{'pitch':-.02}); [h.em(f,8,3) for f in(-1,N+1)]
    for i,(lag,ph,am,x0) in enumerate(((.155,-.35,.045,-.045),(.185,.25,.05,.050),(.31,-.1,.05,.022),(.40,.5,.05,.085))):
        c=Car('cop',i); drive(c,-1,N+1,lambda f,a=(lag,ph,am,x0):P(f,*a),drift=.7,off=i*2); [c.em(f,7,2,1.0) for f in range(-1,N+2)]
    # kitchen things that rush past, both sides of the lane
    for i in range(15):
        y=.86-i*.165; s_=1 if i%2 else -1; x=s_*(.150+r.uniform(0,.035)); kk=i%5
        if k and s_>0: continue
        if kk==0: donut((x*1.08,y,.013),.034,i)
        elif kk==1: egg((x,y,.0185),(1.5,r.uniform(-1,1),r.uniform(0,3)))
        elif kk==2: model('food_kiwi_01',(x,y,0),r.uniform(0,6),.8)
        elif kk==3: egg((x,y,.0185),(1.45,.2,r.uniform(0,3)),(.80,.66,.52))
        else: model('lemon',(x,y,0),r.uniform(0,6),.9)
    # sugar cubes: a line across the lane, the red car goes through it
    for j,yy in enumerate((.60,-.02,-.55)):
        for i in range(9):
            x=-.10+i*.025; o=cube((x,yy)); fh=(1.02-yy-.05)/V+r.uniform(-.4,.4); fly(o,fh,(x,yy,.007),(r.uniform(-.7,.7)+x*4,-r.uniform(.5,1.5),r.uniform(.5,1.3)),(r.uniform(-20,20),r.uniform(-20,20),9),r=.007,hide0=False,fb=N+1)
    def front(f): hx,hy=P(f); u=f/N; return (hx*.35-.055+.11*u,hy-.285-.02*S(u*3.1),.125-.025*u+.0012*S(f*2.9)),(hx*.62,hy+.10,.052),(hx,hy,.02)
    def low(f):   # wheel height, beside the pack, the red car leads
        hx,hy=P(f); u=(f-28)/32; return (hx*.5+.285-.04*u,hy-.235+.07*u,.050+.0015*S(f*3.1)),(hx*.6-.020,hy+.035,.082),(hx,hy,.02)
    shoot(low if k else front,-1,N,34 if k else 38,6 if k else 7)
