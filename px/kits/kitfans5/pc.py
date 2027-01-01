# our own gaming PC, seen from the back: case, motherboard ports, graphics card, processor, monitor cable. 1 unit = 5 cm, y grows into the case, +x = glass side
import bpy,math,random,os; from look3 import *; from parts import *; from help3 import *; from mathutils import Vector,Matrix
pi=math.pi; sin,cos=math.sin,math.cos
def glow(name,c,s):
    m=new(name,(0,0,0),.6); b=m.node_tree.nodes['Principled BSDF'].inputs; b['Emission Color'].default_value=(*c,1); b['Emission Strength'].default_value=s; return m
def setglow(m,s,c=None):
    b=m.node_tree.nodes['Principled BSDF'].inputs; b['Emission Strength'].default_value=s
    if c: b['Emission Color'].default_value=(*c,1)
def M():
    W_=smudge(grain(new('case',(.80,.80,.79),.42,.0),.10,160,.02),.36,.55,.8); D=smudge(grain(new('dark',(.030,.031,.034),.45),.15,150,.015),.36,.6,1.2); S_=smudge(new('steel',(.70,.70,.72),.34,1),.32,.40,1.5); P_=new('hole',(.004,.004,.005),.5); G=new('gold',(.85,.55,.18),.28,1); K=smudge(new('card',(.055,.057,.062),.36,.3),.28,.5,1); A_=smudge(new('alu',(.62,.63,.65),.34,1),.30,.40,2); B=new('pcb',(.012,.016,.022),.45,0,.3)
    return dict(W=W_,D=D,S=S_,H=P_,G=G,K=K,A=A_,B=B)
def hexgrid(x0,x1,z0,z1,c,wall,m,y=0,th=.05,circle=None):
    "metal mesh made of hexagon holes"
    V=[];F=[]; R_=c/math.sqrt(3); j=0; z=z0+R_
    while z<z1:
        x=x0+c/2+(c/2 if j%2 else 0)
        while x<x1:
            if circle is None or math.hypot(x-circle[0],z-circle[1])<circle[2]:
                n=len(V)
                for r in(R_*1.02,R_-wall):
                    for yy in(y,y+th): V+=[(x+r*cos(pi/6+k*pi/3),yy,z+r*sin(pi/6+k*pi/3)) for k in range(6)]
                for k in range(6):
                    q=(k+1)%6; o0,o1,i0,i1=n,n+6,n+12,n+18; F+=[(o0+k,o0+q,i0+q,i0+k),(i0+k,i0+q,i1+q,i1+k),(o1+q,o1+k,i1+k,i1+q)]
            x+=c
        z+=R_*1.5; j+=1
    return mesh('hex',V,F,m)
def fanb(R_,m,mr,e,loc,axis='Y',n=9,ring=None):
    "a fan that can turn: returns its spinning empty"
    s=E('SPIN'); s.parent=e; s.location=loc; h=par(cyl('hub',R_*.30,.16,(0,0,0),m,axis,40,None,.02),s)
    V=[];F=[]
    for k in range(n):
        a=2*pi*k/n; N=len(V)
        for j in range(8):
            u=j/7; r=R_*(.28+.66*u); sw=.55*u; 
            for q,(da,dy) in enumerate(((-.17+.02*u,-.07),(.20+.05*u,.07))): V.append((r*cos(a+sw+da*(1.2-.35*u)),dy,r*sin(a+sw+da*(1.2-.35*u))))
        F+=[(N+2*j,N+2*j+1,N+2*j+3,N+2*j+2) for j in range(7)]
    o=mesh('blades',V,F,m,True); sm=o.modifiers.new('s','SOLIDIFY'); sm.thickness=.02
    if axis=='Z': o.rotation_euler=(pi/2,0,0)
    if axis=='X': o.rotation_euler=(0,0,pi/2)
    o.parent=s
    if ring: q=torus(R_*1.02,.035,ring); q.parent=e; q.location=loc; q.rotation_euler={'Y':(pi/2,0,0),'Z':(0,0,0),'X':(0,pi/2,0)}[axis]
    return s
IO=(-1.62,7.98); PO=(-1.55,4.62)        # wrong port (HDMI by the USB ports) and right port (on the card): x,z on the back
def hole(x,z,w,h,m,e,y=-.012,rim=None):
    par(box('hr',(w+.07,.03,h+.07),(x,y+.012,z),rim or m['S'],.012),e); par(box('ho',(w,.02,h),(x,y-.006,z),m['H'],.01),e); par(box('ht',(w*.72,.03,h*.22),(x,y-.010,z),new('tongue',(.10,.10,.11),.5),0),e)
def back(m,e):
    W_,D=m['W'],m['D']; Y=.06
    def pl(x0,x1,z0,z1,mm=W_,y=0,t=.10): return par(box('pl',(x1-x0,t,z1-z0),((x0+x1)/2,y+t/2,(z0+z1)/2),mm,.015),e)
    # solid strips round the openings
    pl(-2.2,-2.02,0,9.2); pl(-2.02,2.2,8.86,9.2); pl(1.95,2.2,0,8.86); pl(-2.02,1.95,5.28,5.44); pl(-2.02,1.95,2.12,2.30); pl(-2.02,1.95,0,.22); pl(-.98,-.80,5.44,8.86)
    pl(-2.02,-1.62,.22,2.12); pl(1.52,1.95,.22,2.12); pl(.72,1.95,2.30,2.52)
    # exhaust fan behind a hexagon grid
    par(hexgrid(-.80,1.95,5.44,8.86,.30,.035,W_,.0,.06),e)
    # motherboard port strip
    pl(-2.02,-.98,5.44,8.86,D,.05,.06); x,z=IO; hole(x,z,.40,.15,m,e,.045); hole(x+.02,z-.36,.40,.15,m,e,.045,m['S'])
    ub=new('usbb',(.02,.10,.62),.4); ur=new('usbr',(.62,.02,.02),.4)
    for i in range(4):
        for k in range(2): X=-1.74+.42*k; Z_=7.18-.27*i; par(box('u',(.34,.03,.16),(X,.05,Z_),m['S'],.012),e); par(box('uh',(.29,.02,.115),(X,.034,Z_),m['H'],.006),e); par(box('ut',(.24,.02,.045),(X,.028,Z_+.022),ub if i<3 else ur,.004),e)
    par(box('l',(.42,.03,.36),(-1.66,.05,6.02),m['S'],.012),e); par(box('lh',(.33,.02,.26),(-1.66,.034,6.02),m['H'],.01),e)
    for i,c in enumerate(((.05,.45,.9),(.1,.6,.15),(.85,.25,.45))): q=par(cyl('a',.085,.05,(-1.20,.045,6.18-.24*i),new('au%d'%i,c,.4),'Y',24,None,.006),e); par(cyl('ah',.045,.02,(-1.20,.018,6.18-.24*i),m['H'],'Y',20,None,0),e)
    # slots: the card takes the top three
    for i in range(7):
        z=5.02-.40*i
        if z<2.4: break
        if i>=3: par(box('sl',(2.62,.05,.34),(-.66,.03,z),m['S'],.01),e); [par(box('sv',(.10,.03,.20),(-1.75+.24*k,.0,z),m['H'],.02),e) for k in range(10)]
    pl(.72,1.95,2.52,5.28)
    for i in range(3): par(cyl('sc',.09,.08,(.98,-.02,4.95-.55*i),m['S'],'Y',20,None,.02),e)
    # power supply
    pl(-1.62,1.52,.22,2.12,D,.03,.05); par(hexgrid(-1.5,.35,.34,2.02,.20,.028,D,-.0,.05),e); par(box('ps',(.62,.05,.44),(.92,.0,1.42),m['H'],.03),e); par(box('pw',(.34,.06,.22),(.92,.0,.72),new('swi',(.03,.03,.03),.4),.03),e)
def cardback(m,e):
    "bracket with a row of ports, lower down on the back"
    par(box('br',(2.62,.05,1.18),(-.66,.02,4.62),m['A'],.015),e)
    for i in range(3): hole(PO[0]+.60*(i+1)-.02,PO[1],.42,.15,m,e,-.02,m['K'])
    hole(PO[0]-.02,PO[1],.40,.15,m,e,-.02,m['K']); [par(box('bv',(.10,.02,.26),(-1.75+.24*k,-.008,4.24),m['H'],.02),e) for k in range(10)]; [par(box('bv',(.10,.02,.16),(-1.75+.24*k,-.008,5.02),m['H'],.02),e) for k in range(10)]
def gpu(m,L=6.5,rgb=None):
    "three-fan card: along +y from 0, fans face down (-z), edge with the light faces +x. origin = back bracket"
    e=E('GPU'); K,D=m['K'],m['D']; x0,x1=-1.78,.92; z0,z1=-.52,.42; xm=(x0+x1)/2; rgb=rgb or glow('rgb',(.0,.45,1),1.2)
    par(box('bp',(x1-x0,L,.07),(xm,L/2+.1,z1+.04),m['A'],.03),e); par(box('fin',(x1-x0-.25,L-.25,.62),(xm,L/2+.1,.03),new('fins',(.38,.39,.41),.35,1),.02),e)
    [par(box('f',(x1-x0-.18,.022,.66),(xm,.35+.13*i,.03),new('fins',(.38,.39,.41),.35,1),0),e) for i in range(int((L-.5)/.13))]
    # shroud frame with three round openings
    sh=box('sh',(x1-x0,L,.26),(xm,L/2+.1,z0+.05),K,0); C=[]
    for i in range(3): c=cyl('cut',.93,1,(xm,1.20+2.12*i,z0),K,'Z',72,None,0); boolean(sh,c); C.append(c)
    sh=apply(sh); [bpy.data.objects.remove(c) for c in C]; bevel(sh,.035,3); par(sh,e)
    par(box('ed',(.10,L-.3,.60),(x1-.02,L/2+.1,.05),K,.03),e); st=par(box('strip',(.04,L-1.4,.09),(x1+.04,L/2+.1,.20),rgb,.02),e); SP=[fanb(.88,D,None,e,(xm,1.20+2.12*i,z0+.02),'Z',11,None) for i in range(3)]
    R_=[par(torus(.95,.022,rgb,(xm,1.20+2.12*i,z0-.075)),e) for i in range(3)]
    t=cv(text3('GAMING CARD',.30,(0,0,0),new('ledt',(.9,.9,.9),.4),.004)); t.rotation_euler=(pi/2,0,pi/2); t.location=(x1+.045,L/2+.1,-.03); par(t,e)
    return e,SP,rgb
def board(m,e):
    par(box('mb',(.08,6.2,6.5),(-1.98,3.4,5.55),m['B'],.01),e); R=random.Random(4)
    par(box('hs',(.55,1.0,2.3),(-1.68,.75,7.35),m['A'],.05),e); par(box('hs2',(.55,2.4,.55),(-1.68,2.6,8.45),m['A'],.05),e)
    for i in range(90): s=R.uniform(.05,.16); par(box('chp',(.06+s*.5,s*R.uniform(1,2),s),(-1.92,R.uniform(.5,6.3),R.uniform(2.6,8.6)),R.choice((m['D'],m['A'],m['G'])),0),e)
def ram(m,e,rgb): return [ (par(box('rm',(1.25,.10,2.5),(-1.30,4.35+.28*i,7.05),m['K'],.02),e),par(box('rl',(.10,.11,2.5),(-.64,4.35+.28*i,7.05),rgb,.03),e)) for i in range(4)]
def cooler(m,e,ring):
    par(box('cl',(2.1,1.1,2.5),(-.62,2.75,7.05),new('fins',(.38,.39,.41),.35,1),.02),e); [par(box('cf',(2.0,1.14,.02),(-.62,2.75,5.95+.13*i),m['A'],0),e) for i in range(18)]; par(box('cr',(2.4,.42,2.5),(-.62,1.95,7.05),m['D'],.06),e); return fanb(1.08,new('fw',(.75,.76,.78),.4),None,e,(-.62,1.72,7.05),'Y',9,ring)
def tower(m=None,inside=True,rgb=(.0,.42,1.0)):
    m=m or M(); e=E('PC'); W_=m['W']; back(m,e); R_={}
    par(box('top',(4.4,9.0,.12),(0,4.5,9.2),W_,.05),e); par(box('bot',(4.4,9.0,.16),(0,4.5,.06),W_,.05),e); par(box('lft',(.10,9.0,9.2),(-2.18,4.5,4.6),W_,.03),e); par(box('frt',(4.4,.25,9.2),(0,8.95,4.6),W_,.06),e); [par(box('ft',(.7,.9,.22),(x,y,-.10),m['D'],.05),e) for x in(-1.5,1.5) for y in(1,8)]
    par(box('shr',(4.2,8.7,.08),(0,4.5,2.24),W_,.02),e); par(box('gb',(.10,9.0,2.3),(2.16,4.5,1.15),W_,.03),e)
    g=new('glass',(.90,.95,.97),.03); b=g.node_tree.nodes['Principled BSDF'].inputs; b['Alpha'].default_value=.035; R_['glass']=par(box('gl',(.06,8.8,6.86),(2.17,4.5,5.72),g,.01),e)
    il=new('inl',(.018,.019,.022),.6); par(box('il1',(.03,8.6,6.7),(-2.11,4.5,5.7),il,0),e); par(box('il2',(4.2,.03,6.7),(0,8.80,5.7),il,0),e); par(box('il3',(4.2,8.6,.03),(0,4.5,9.12),il,0),e); par(box('il4',(4.2,8.6,.03),(0,4.5,2.30),il,0),e); lp=soft((1.6,4.5,8.9),(-.8,3.5,4.5),1.6,150,(.75,.88,1),'il'); lp.parent=e
    c=glow('rgbc',rgb,1.0); f=glow('rgbf',rgb,1.0); R_['cardglow'],R_['fanglow']=c,f
    if inside: board(m,e); ram(m,e,f); R_['cool']=cooler(m,e,f); q,sp,_=gpu(m,6.5,c); q.parent=e; q.location=(0,.05,4.62); R_['gpu'],R_['gfans']=q,sp; [fanb(1.1,new('fw',(.75,.76,.78),.4),None,e,(.2,8.5,3.6+2.6*i-.0),'Y',9,f) for i in range(2)]
    cardback(m,e); R_['ex']=fanb(1.2,new('fw',(.75,.76,.78),.4),None,e,(.58,.62,7.15),'Y',9,f); R_['root']=e; R_['m']=m; return R_
def label(t,size,col,em=.95):
    "bright words on a dark plate; origin in the middle, faces -y"
    e=E('LBL'); x=cv(text3(t,size,(0,0,0),glow('lb'+t,col,em),.02)); w=x.dimensions.x; h=size*1.55; x.rotation_euler=(pi/2,0,0); x.location=(0,-.05,0); par(x,e); par(bevel(box('pt',(w+size*.9,.05,h),(0,0,0),new('plate',(.008,.010,.018),.5),0),.02,2),e); return e
CABLE=(.95,.20,.015)
def plug(m):
    "hdmi plug, tip points to +y (into the PC), origin = face of the port"
    e=E('PLUG'); o=smudge(new('cor',CABLE,.42),.34,.55,3); par(bevel(box('tip',(.36,.26,.12),(0,.06,0),new('tipm',(.75,.75,.78),.25,1),0),.02,2),e); par(bevel(box('bd',(.54,.72,.29),(0,-.42,0),o,0),.07,4),e); par(cyl('ne',.125,.34,(0,-.90,0),o,'Y',32,.10,.02),e); [par(cyl('nr',.135,.035,(0,-.80-.09*i,0),o,'Y',28,None,.01),e) for i in range(3)]; return e
class Cable:
    def __init__(s,n=6,r=.095):
        c=bpy.data.curves.new('cab','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5; c.resolution_u=14; q=c.splines.new('BEZIER'); q.bezier_points.add(n-1); c.materials.append(smudge(new('cor',CABLE,.42),.34,.55,3)); s.c=c; s.o=link(bpy.data.objects.new('cab',c))
    def set(s,P):
        for b,p in zip(s.c.splines[0].bezier_points,P): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'
        s.c.update_tag()
