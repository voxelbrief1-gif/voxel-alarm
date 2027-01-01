# loud fans v3 (Jan 1 2027): the WHOLE desk in frame (monitor, keyboard, mouse, PC) so the viewer knows at once it's a gaming PC;
# Task Manager on the monitor; pull back (no cut) to the same wide frame = loop. python v3.py sheet|still|farm|test like fans.py
import sys,os,math,json,random
import fans as F; from fans import *
import help3
S.clear()
def extras(R):
    "desk mat under keyboard + mouse, cables behind, a second poster, a headset: makes the desk read as a real setup"
    e=R['root']
    mat=grain(new('deskmat',(.045,.045,.05),.82),.25,260,.0)
    par(bevel(box('dmat',(15.5,6.2,.08),(.2,15.3,.04),mat,0),.05,2),e)
    st=new('stitch',(.02,.02,.022),.6); par(box('dms',(15.6,6.3,.02),(.2,15.3,.005),st,0),e)
    cab=new('cable',(.015,.015,.017),.45)
    help3.tube([(-8.2,6.2,1.0),(-6.5,4.5,.25),(-4.0,3.2,.25),(-2.2,1.2,3.0)],.12,cab,e)       # monitor cable into the back of the PC
    help3.tube([(-8.6,6.0,.9),(-9.5,3.5,.2),(-10.5,1.0,-2.0)],.11,cab,e)                      # monitor power down the back of the desk
    help3.tube([(1.5,14.0,.2),(0.5,11.5,.2),(-.5,9.8,.6),(-1.0,8.0,2.0)],.07,cab,e)           # keyboard cable
    hs=new('hset',(.03,.03,.034),.35); ring=help3.torus(1.5,.16,hs,(-13.8,11.5,1.9),(0,pi/2,.3),parent=e)
    [par(cyl('cup',.75,.45,(-13.8,11.5+s*1.5,1.0),new('cupm',(.02,.02,.022),.6),'Y',32,None,.08),e) for s in (-1,1)]
def room3():
    R=room_pc(); extras(R); return R
def bz(u,A,B,C,f=6):
    "camera along a smooth curve A->C bending towards B (tower coords): no cut, no pass through the PC"
    e=.6*ez(u)+.4*u; q=lambda a,b,c:tuple((1-e)**2*x+2*e*(1-e)*y+e*e*z for x,y,z in zip(a,b,c))
    p=q(A[0],B[0],C[0]); t=q(A[1],B[1],C[1]); ln=(1-e)**2*A[2]+2*e*(1-e)*B[2]+e*e*C[2]
    return cam(L(p),L(t),ln,L(t),f)
WP=((8,22,17.5),(-6,6.5,8.5),31)
CU=((3.0,13.6,5.4),(.2,8.4,4.3),44)        # frame 0 = loop point: the two front fans, close
W0=((11,27,13),(-3,8,6),29)          # frame 0: whole setup, fans revving
W1=((10,25.2,12.4),(-3,8,6),30.5)    # slow push in while the engine revs
MON0=((4.0,16.5,12.2),(-8.5,5.5,9.6),36); MON1=((3.2,15.6,12.0),(-8.5,5.5,9.6),39); MON2=((3.0,15.3,11.95),(-8.5,5.5,9.6),40)
@shot
def A():
    "frame 0 = loop point: close on the fans, the roar hits, blades whip red; by 1.5 s the camera has pulled out to the WHOLE desk (monitor, keyboard, mouse, mug)"
    R=room3()
    def pose(t,d):
        R['show'](screen('desk',t)); engine(R,t,ez(sg(t,0,.35)))
        if t<1.5: bz(t/1.5,CU,((6,19,8.5),(-1.5,8.2,5.2),36),W0,6)
        else: hc(min(1,(t-1.5)/max(.01,d-1.5)),W0,W1,6,(-3,8,6))
    return pose
@shot
def B():
    "monitor: Task Manager opens, sorted by CPU, one app at 98% (fans still loud, behind)"
    R=room3()
    def pose(t,d): R['show'](screen('tm',t)); engine(R,t+3,1); hc(t/d,MON0,MON1,5)
    return pose
@shot
def C():
    "cursor goes to End task and clicks; the row disappears; then ONE continuous pull back to frame 0 while the fans wind down"
    R=room3()
    def pose(t,d):
        a=getattr(pose,'a',min(d*.42,1.6))                  # click time (from the word 'need' in the farm)
        v=sg(t,.1,a*.72); u=1-(1-v)**3; cur=(int(560+(1300-560)*u-60*math.sin(math.pi*u)),int(520+(70-520)*u+25*math.sin(math.pi*v*2)*(1-v)))
        cl=1 if t>a*.8 else 0; gone=1 if t>a*.9 else 0
        R['show'](screen('tm' if t<a+.5 else 'desk',t,cur if t<a+.5 else None,cl,gone))
        k=1-ez(sg(t,a,min(d,a+1.6))); engine(R,t+5,k)
        b=getattr(pose,'b',d-1.6)                           # start of the share line: push from the desk back into the fans
        if t<a: hc(t/a,MON1,MON2,5)
        elif t<b: bz(min(1,(t-a)/max(.01,b-a)),MON2,WP,W0,6)
        else: bz(min(1,(t-b)/max(.01,d-b)),W0,((6,19,8.5),(-1.5,8.2,5.2),36),CU,6)
    return pose
if __name__=='__main__':
    if sys.argv[1]=='test':
        out=sys.argv[2]; w,h,spp=map(int,sys.argv[3:6]); R=room3(); DB.eng(w,h,spp)
        for i,c in enumerate(sys.argv[6:]):
            v=list(map(float,c.split(','))); hc(0,((v[0],v[1],v[2]),(v[3],v[4],v[5]),v[6]),((v[0],v[1],v[2]),(v[3],v[4],v[5]),v[6]),6)
            R['show'](screen('desk',0)); engine(R,1.0,1.0); bpy.context.scene.render.filepath=f'{out}/w{i}.jpg'; bpy.ops.render.render(write_still=True)
        sys.exit()
    if sys.argv[1]=='sheet':
        w,h,spp=map(int,sys.argv[3:6]); last=None
        for q in sys.argv[6:]:
            n,t,d=q.split(',')
            if n!=last: bpy.ops.wm.read_factory_settings(use_empty=True); pose=S[n](); DB.eng(w,h,spp); last=n
            DB.run(n,float(t),float(d),f'{sys.argv[2]}/{n}_{float(t):.2f}.jpg',w,h,spp,pose)
        sys.exit()
    if sys.argv[1]=='still': DB.run(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],*map(int,sys.argv[6:9]))
    else:
        TL=json.load(open('tl_use.json')); MAP=dict(A1='A',B1='B',C1='C',C2='C',C3='C')
        # C1 + C2 play as ONE shot (no cut back to the fans = no flash): merge them
        sh=[list(x) for x in TL['shots']]; out=[]
        for x in sh:
            x[3]=MAP.get(x[3],x[3])
            if out and out[-1][3]==x[3]=='C': out[-1][2]=x[2]
            else: out.append(x)
        TL['shots']=out
        try:
            c0=next(x for x in out if x[3]=='C'); lc=next(v for k,v in TL['lines'].items() if any(w[0].lower().startswith('need') for w in v['words']))
            tn=next(w[1] for w in lc['words'] if w[0].lower().startswith('need')); ts=next(w[1] for v in TL['lines'].values() for w in v['words'] if w[0].lower().startswith('send')); TL['marks']={c0[0]:{'a':round(tn-c0[1]+.15,3),'b':round(ts-c0[1]-.2,3)}}; print('click at',TL['marks'])
        except StopIteration: print('WARN no need mark')
        json.dump(TL,open('tl_farm.json','w')); DB.TLF='tl_farm.json'; DB.farm(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5].split(',') if len(sys.argv)>5 and sys.argv[5]!='all' else None)
