"""cov2.py er|fo scale spp out.png : cover pictures (own scene, not a frame of the film)"""
import sys
W=sys.argv[1]
if W=='er':
    from er import *
    s=reset(1080,1920,int(sys.argv[3]),float(sys.argv[2])); ef(0); linear(); f=int(sys.argv[5]) if len(sys.argv)>5 else 27
    for i in range(7): q=random.Random(i+2); an=lerp(-.5,E_+.5,i/6); bolt((.028*math.cos(an),-.045,.215+.02*S(an)),(.125*math.cos(an),-.060,.205+.085*S(an)),f,8,.013,i*3+1,.0015)
    D.objects.remove(C.scene.camera); c=camera((.0,-.540,.290),(0,-.04,.262),38,9,.5); C.scene.camera=c; c.data.dof.focus_distance=.50; s.frame_set(f)
else:
    from fo import *
    s=reset(1080,1920,int(sys.argv[3]),float(sys.argv[2])); world_(1.15); day((0,-.05,0),.85); F,sg,(te,lo)=tower(12,(.0,.20),3); [setattr(e,'location',(.0045*i*i*.5,.20,i*PH)) or setattr(e,'rotation_euler',(0,.030*i,.10*((i%3)-1))) for i,(e,_) in enumerate(F)]; [setattr(z,'hide_render',True) for z in [F[0][1][4]]+list(F[0][1][4].children_recursive)+[F[0][1][3]]+list(F[0][1][3].children_recursive)]; tlights(12,(0,.20)); A_=Egg(); d=dict(R_=(-2.7,0,-.75),L_=(-2.7,0,.75),wide=.85,brow=1,mouth=(1.35,1.5),legs=(-.3,.3),look=(0,.05)); A_.place(0,(0,-.225,0),.06,roll=-.06,**d); A_.vis(A_.ck,0,True); sg.location.z=.150; sg.scale=(1.30,)*3
    for i in range(7): q=random.Random(i+4); w=cracker(); w.location=((-1,1)[i%2]*q.uniform(.052,.070),q.uniform(-.17,-.10),.040+.030*(i//2)); w.rotation_euler=(q.uniform(-1,1),q.uniform(-1,1),q.uniform(-1,1)); w.scale=(.34,)*3
    c=camera((0,-.455,.046),(0,0,.133),32,8,.24); c.data.dof.focus_distance=.235; s.frame_set(0)
s.render.use_motion_blur=False; render(os.path.abspath(sys.argv[4]))
