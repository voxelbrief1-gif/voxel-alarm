"""cov2.py er|fo scale spp out.png : cover pictures (own scene, not a frame of the film)"""
import sys
W=sys.argv[1]
if W=='er':
    from er import *
    s=reset(1080,1920,int(sys.argv[3]),float(sys.argv[2])); base(1.05); LIT((0,0,.02),1.15); T=Toaster(); T.e.location=(0,.045,0); T.place(0,glow=2.2,look=(-.1,-1.0),brow=1.2,eye=1.2,mouth=1.3); T.place(1,glow=2.2,look=(-.1,-1.0),brow=1.2,eye=1.2,mouth=1.3); K=Knight(); K.place(0,(.0,-.165,0),.14,pitch=-.04,L_=(-1.0,0,.50),back=.8,side=.5,legs=(-.40,.35),head=(-.16,0,-.08),**arm(-150,-14)); sparks(26,-4,(.02,-.10,.10),(.2,.8),(.2,1.2),seed=3,life=16)
    c=camera((.02,-.475,.062),(0,0,.126),37,8,.3); c.data.dof.focus_distance=.30; s.frame_set(0)
    for k in(-1,1): o=toast(); o.location=(k*.066,-.060,.036+.008*(k>0)); o.rotation_euler=(.25,.50*k,.35*k); o.scale=(.80,)*3
else:
    from fo import *
    s=reset(1080,1920,int(sys.argv[3]),float(sys.argv[2])); world_(1.15); day((0,-.05,0),.85); F,sg,(te,lo)=tower(12,(.0,.20),3); tlights(12,(0,.20)); A_=Egg(); d=dict(R_=(-2.7,0,-.75),L_=(-2.7,0,.75),wide=.85,brow=1,mouth=(1.35,1.5),legs=(-.3,.3),look=(0,.05)); A_.place(0,(0,-.225,0),.06,roll=-.06,**d); A_.vis(A_.ck,0,True); sg.location.z=.150; sg.scale=(1.30,)*3
    for i in range(7): q=random.Random(i+4); w=cracker(); w.location=((-1,1)[i%2]*q.uniform(.052,.070),q.uniform(-.17,-.10),.040+.030*(i//2)); w.rotation_euler=(q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)); w.scale=(.34,)*3
    c=camera((0,-.455,.046),(0,0,.133),32,8,.24); c.data.dof.focus_distance=.235; s.frame_set(0)
s.render.use_motion_blur=False; render(os.path.abspath(sys.argv[4]))
