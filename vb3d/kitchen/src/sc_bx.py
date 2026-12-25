from stage import *
from cars import _join
# S3 the donut box, 165 frames: in 0-16, shutter 18, cops 20-38, shaking 40-76, ding 78, out 90-128, stars gone 100-135
N=165; W,DP,H=.205,.20,.118; YF=.06   # front face y
G=lambda:mat('icing',(.93,.20,.40),.22,0,.6,0,None,.25)
def shop():
    pk=mat('card',(.95,.33,.52),.7); wh=mat('cardw',(.93,.88,.84),.75); ink=mat('ink',(.30,.03,.10),.6); th=.003; e=D.objects.new('shop',None); C.collection.objects.link(e); o=[]
    y0,y1=YF,YF+DP; ow,oh=.150,.082
    o+= [box((th,DP,H),(-W/2,(y0+y1)/2,H/2),pk,.0006),box((th,DP,H),(W/2,(y0+y1)/2,H/2),pk,.0006),box((W,th,H),(0,y1,H/2),pk,.0006),box((W+.008,DP+.008,th),(0,(y0+y1)/2,H),pk,.0006)]
    sw=(W-ow)/2; o+=[box((sw,th,H),(-W/2+sw/2,y0,H/2),pk,.0006),box((sw,th,H),(W/2-sw/2,y0,H/2),pk,.0006),box((ow+.002,th,H-oh),(0,y0,oh+(H-oh)/2),pk,.0006)]
    # sign board
    o+=[box((.236,.006,.060),(0,y0-.004,H+.026),wh,.003),box((.244,.005,.068),(0,y0-.0005,H+.026),mat('neon',(1,.12,.45),.4,0,0,9,(1,.10,.42)),.003)]
    c=D.curves.new('t','FONT'); c.body="PAY 'N' GLAZE"; c.size=.0475; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.0012; c.font=D.fonts.load(R+'/bc8.ttf',check_existing=True); t=D.objects.new('t',c); C.collection.objects.link(t); t.data.materials.append(ink); t.location=(0,y0-.0085,H+.0255); t.rotation_euler=(math.pi/2,0,0); o.append(t)
    d=donut((0,y0+.055,H+.098),.058,7,(math.pi/2,0,0)); o.append(d)
    il=area((0,y0+.09,H-.01),(0,y0+.08,0),.10,.5,(1,.75,.5)); o.append(il)
    for q in o: q.parent=e
    # shutter hangs from the top edge of the opening
    hg=D.objects.new('hinge',None); C.collection.objects.link(hg); hg.parent=e; hg.location=(0,y0-.003,oh); fl=box((ow,.0026,oh),(0,0,-oh/2),wh,.0006); fl.parent=hg
    for i in range(3): s_=box((ow*.9,.0012,.008),(0,-.0018,-oh*(.25+.25*i)),pk,.0003); s_.parent=hg
    return e,hg,il
def build(kam=0):
    A_=kam<2; stage(); (turned(lambda:(backdrop(.75),lights((0,-.2,0),.9)),math.pi) if kam==1 else backdrop(1.0)); lights((0,-.05,0),1.0); e,hg,il=shop()
    A_ and (donut((-.156,.085,.013),.036,3),donut((.154,.095,.013),.036,4))
    h=Car('red'); g=Car('red',9); GE,GO,GS=glaze(g,2,190)
    for f in range(-1,N+2):
        # --- in
        if f<22:
            t=min(1,max(0,(f+3)/18)); y=-.62+(YF+.115+.62)*(1-(1-t)**1.6); x=-.10*(1-t)**1.5; dy=(1-t); h.place(f,(x,y,0),math.pi-.35*(1-t)*S(t*3.1+.5),pitch=.10*math.exp(-((f-15)/2.5)**2),dist=-y*3); h.em(f,7,4 if f<10 else 9)
        for q in [h.e]: 
            for x_ in [q]+list(q.children_recursive): x_.hide_render=f>40 or kam==1; x_.keyframe_insert('hide_render',frame=f)
        for x_ in [g.e]+list(g.e.children_recursive): x_.hide_render=f<=40 or kam==1; x_.keyframe_insert('hide_render',frame=f)
        # --- out, slow and proud, stops, looks left and right
        u=sm((f-90)/36); y=YF+.105-u*.245; bob=.05*S(E_*(f-90)/7.5)*(1 if 90<f<128 else 0); st=(f-126)/30
        g.place(f,(0,y,0),.10*S((f-128)/6)*(1-sm((f-150)/8)) if f>128 else 0,q=.035*S(E_*f/7.5)*(f>84)+(land_(st,.12) if st>0 else 0),pitch=(.10*math.exp(-6*st)*math.cos(st*18) if st>0 else 0),dist=-y,roll=.03*S(E_*f/15)*(88<f<126)); g.em(f,6 if f>84 else 0,2)
        # --- box: shutter, shaking, ding
        a=-1.75*(1-back(sm((f-17)/4),1)) if f<60 else -1.75*back(max(0,min(1,(f-82)/8)),1.6); hg.rotation_euler=(a,0,0); hg.keyframe_insert('rotation_euler',frame=f)
        k=0
        for b in (42,49.5,57,64.5,72): k+=(f>=b)*math.exp(-9*(f-b)/30)*math.cos((f-b)*1.15)
        dg=(f>=78)*math.exp(-5*(f-78)/30)*math.cos((f-78)*.9); e.scale=(1+.07*k+.0*dg,1+.05*k,1-.09*k+.07*dg); e.rotation_euler=(0,.055*k*(1 if int(f/7.5)%2 else -1),0); e.location=(0,0,.006*abs(k)); 
        for d_ in('scale','rotation_euler','location'): e.keyframe_insert(d_,frame=f)
        il.data.energy=.6+3.5*max(0,k)+3*(f>=78)*math.exp(-(f-78)/14); il.data.keyframe_insert('energy',frame=f)
    # --- three cops skid into a half circle, noses to the shop
    for i,(tx,ty,yw,sx,f0) in enumerate(((-.063,-.215,math.pi-.20,-.30,20),(.063,-.220,math.pi+.20,.34,24),(0,-.275,math.pi,.0,29)) if kam==1 else ((-.118,-.055,math.pi-.95,-.30,20),(.120,-.070,math.pi+.95,.34,24),(.006,-.275,math.pi+.05,.0,29)) if A_ else ((-.19,-.20,math.pi-.95,-.30,20),(.19,-.22,math.pi+.95,.34,24),(.0,-.75,math.pi,.0,29))):
        c=Car('cop',i); out=(-1.25,1.25,0)[i]; 
        for f in range(-1,N+2):
            t=max(0,min(1,(f-f0+16)/18)); w=(1-t)**2; x=lerp(tx,sx*2.0,w); y=lerp(ty,-1.05,w); yaw=yw+(1.1*(1,-1,1)[i])*sm(w*2.2); nose=.13*math.exp(-6*max(0,f-f0-2)/30)*math.cos(max(0,f-f0-2)*.55)*(f>=f0+2)
            j=sum(.05*math.exp(-9*(f-b)/30)*math.cos((f-b)*1.1) for b in(42,49.5,57,64.5,72) if f>=b)+(f>=78)*.16*math.exp(-6*(f-78)/30)*math.cos((f-78)*.8)
            c.place(f,(x,y,0),yaw,pitch=nose,q=j,dist=-y,steer=0); on=1 if f<116+i*5 else 0; c.em(f,6 if on else 1.2,5 if f0-8<f<f0+12 else 1.5,on)
    if kam==1:
        for x_ in [e]+list(e.children_recursive)+[h.e]+list(h.e.children_recursive)+[g.e]+list(g.e.children_recursive): x_.animation_data and x_.animation_data.action and 0; x_.hide_render=True
    if kam==1:
        for n,b in enumerate((49.5,57,64.5,72)): burst(9,b,(0,-.03,.19),G(),(.25,.75),(.1,.6),(.002,.0055),n+50,(4.1,5.3),2,jit=(.07,.02),fb=N+1)
    # --- icing and sprinkles squirt out of the joints on every shake
    cols=[(1,.78,.05),(.05,.62,.95),(.98,.98,.95),(.35,.85,.25),(.55,.2,.9),(1,.35,.05)]
    for n,b in enumerate((42,49.5,57,64.5,72)):
        for sd in(-1,1): burst(7,b,(sd*W*.46,YF+.02,H*.98),G(),(.15,.55),(.7,1.5),(.0025,.0065),n*7+sd,(math.pi/2+sd*-math.pi/2-.9,math.pi/2-sd*math.pi/2+.9),1.5,jit=(.01,.07),fb=N+1)
        for i in range(6):
            q=random.Random(n*31+i); bpy.ops.mesh.primitive_cylinder_add(radius=.0009,depth=.0062,vertices=10); s_=C.object; s_.data.materials.append(mat('spr%d'%i,cols[i],.3,0,.4)); s_['x']=1; fly(s_,b+q.uniform(0,2),(q.uniform(-.08,.08),YF+q.uniform(0,.12),H),(q.uniform(-.5,.5),q.uniform(-.6,.15),q.uniform(.8,1.6)),(q.uniform(-25,25),q.uniform(-25,25),0),r=.001,fb=N+1)
    kk=lambda f: sum(shake((f-b)/30,.003) for b in(18,42,49.5,57,64.5,72))
    def wide(f): u=sm((f-4)/70); return (.030-.030*u,-.745+.045*u,.275-.01*u+kk(f)),(0,.0,.078),(0,YF-.03,.05)
    def cops(f): u=(f-44)/30; return (.020-.02*u,.185-.02*u,.112+.006*u+kk(f)*.6),(-.002,-.24,.076),(0,-.20,.03)       # from the door: three cops staring at the box
    def out(f): v=sm((f-98)/34); hy=lerp(YF+.105,-.14,sm((f-90)/36)); return (-.040+.045*v,-.575+.045*v,.118+.010*v),(.0,-.03*v,.100-.006*v),(0,hy-.03,.03)
    def proud(f): u=(f-131)/34; return (.085-.045*u,-.376-.012*u,.060+.008*u),(.006,-.02,.082),(.0,-.17,.03)      # low, close: icing, drips, sprinkles
    shoot((wide,cops,out,proud)[kam],-1,N,(38.5,40,40,30.3)[kam],7 if kam<3 else 6)
