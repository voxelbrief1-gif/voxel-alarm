from anim import *
F0,F1,N=0,239,240; B=235; TAP=60; STAR=(1,0)
def path_(f,ks):
    if f<=ks[0][0]: return ks[0][1]
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if f<=b: return u+(v-u)*sm((f-a)/(b-a))
    return ks[-1][1]
scared_=lambda f: sm((f-196)/14)
def build(part=None):
    global TAP
    TAP=1000 if part=='A' else 60
    counter(); tr=tray(); a,b=night(); a.data.energy=24; b.data.energy=14; bulbs(z=.40,n=10)
    e,o=model('tea_set_01',(0,0,0),0,1,['cup_small_01']); e.rotation_euler[0]=E_; e.scale=(1.25,1.25,.80); lo,hi=bbox(o); e.location=(-(lo.x+hi.x)/2,.128-(lo.y+hi.y)/2,-lo.z); e.rotation_euler[2]=E_; C.view_layer.update(); vs=[q.matrix_world@w.co for q in o for w in q.data.vertices]; zt=max(v.z for v in vs); zb=min(v.z for v in vs); tp=[v for v in vs if v.z>zt-.003]; e.location=e.location+Vector((.004-sum(v.x for v in tp)/len(tp),.137-sum(v.y for v in tp)/len(tp),-zb)); top=zt-zb-.001
    model('vintage_electric_kettle',(-.20,.36,0),.7,.8); model('brass_pot_01',(.21,.36,0),.4,.8); egg((-.098,-.118,.0185),(1.45,.25,.5)); egg((.100,-.125,.0185),(1.5,-.2,-.9)); egg((.139,-.088,.0185),(1.5,.1,.7),(.80,.66,.52))
    rnd=random.Random(3); FS=[]; seq=['big','sing','roll','big','roll','sing']; sx,sy=cell(*STAR); order=[]
    for j in range(NY):
        for i in range(NX):
            k=seq[(i*2+j*3+rnd.randrange(3))%6]; star=(i,j)==STAR; fl=Flea(['sing','yawn','big','roll'] if star else ([k,'big'] if k!='big' else ['big','sing']),1.15 if star else rnd.uniform(.94,1.08),i*10+j); fl.base=k; fl.alt=[q for q in fl.k if q!=k][0] if not star else None
            fl.flip=1 if (star or rnd.random()<.5) else -1; fl.star=star; fl.c=cell(i,j); fl.amp=rnd.uniform(.8,1.2); x,y=fl.c; d=Vector((x-.02+rnd.uniform(-.03,.03),(y+.03)*1.1+rnd.uniform(-.04,.04))).normalized(); sp=rnd.uniform(.6,1.0)
            fl.v=Vector((d.x*sp*1.05,d.y*sp*1.1,rnd.uniform(1.25,2.5))); fl.w=rnd.choice([-1,1])*rnd.uniform(140,420); fl.d=int(1.5*Vector((x-sx,y-sy)).length/.09); fl.i,fl.j=i,j; FS.append(fl); order.append(fl)
    for (i,j),v in {(0,0):(-.42,-1.6,1.7),(2,0):(.62,-1.75,1.8),(3,1):(.40,-1.5,1.9),(1,1):(-.40,-1.9,2.3)}.items(): FS[j*NX+i].v=Vector(v); FS[j*NX+i].w*=.4
    rest=[q for q in FS if not q.star]; rest.sort(key=lambda q:(q.i*1.0+(NY-1-q.j)*.8+q.r.uniform(0,1.6))); 
    for n,q in enumerate(rest): q.land=71.25+n*3.75+(900 if part=='A' else 0); q.fall=q.r.uniform(13,17)   # they rain back left to right
    z0=.0065; ALL=max(q.land for q in rest)
    for fl in FS:
        x,y=fl.c; dist=Vector((x-sx,y-sy)).length
        for f in range(-1,N+1):
            fb=f-B if f>=B-1 else f+N-B   # frames since the sneeze
            if fl.star:
                if fb>=0 and fb<70:
                    t=fb/30; q=-.45*math.exp(-9*t)*math.cos(t*22); ro=16*math.exp(-6*t)*math.cos(t*14); 
                    ro+=12*(sm((f-22)/5)-2*sm((f-33)/6)+sm((f-46)/5)) if f<B-1 else 0; ew=-1.2*sm((f-24)/6)*(1-sm((f-60)/6)) if f<B-1 else 0
                    ta=(f-TAP)/30; q+=.22*spring(ta,3.4,4) if (f<B-1 and ta>0) else 0
                    fl.pose(f,(x,y-.002,z0),rot=ro,q=q,ear=2.2*spring(t,3,4),earw=ew,kind='yawn' if fb<7 else 'roll',sc=1+.26*math.exp(-14*t))
                elif f<150: b=f/15; bob=abs(S(E_*b)); u=sm((f-ALL+4)/10); near=sum(.10*spring((f-q.land)/30,5,9) for q in rest if abs(q.i-fl.i)+abs(q.j-fl.j)==1); fl.pose(f,(x,y-.002,z0+.005*bob*u),rot=8*S(E_*b)*u,q=(.07*bob-.02)*u+near,ear=.8*S(E_*(b-.25))*u,kind='sing')
                else:
                    u=0
                    for p0,p1,am in ((156,170,.30),(174,190,.60),(196,B,1.0)): u=max(u,am*sm((f-p0)/(p1-p0-4))*(1-(sm((f-p1+3)/5) if p1<B else 0)*.80))
                    hold=sm((f-222)/6); tw=(.02+.02*hold)*S(f*2.6)*u; fl.pose(f,(x,y-.002,z0),rot=-16*u,q=.25*u+tw,ear=-1.3*u,puff=1.7*u,lean=-.5*u,leg=S(f*1.7)*u,kind='roll' if f<172 else 'yawn',sc=1+.26*u)
                continue
            if fb>=fl.d and (f>=B-1 or f<fl.land-fl.fall):
                t=(fb-fl.d)/30; k_=4.2; m=(1-math.exp(-k_*t))/k_; p=Vector((x,y,z0))+fl.v*m+Vector((0,0,-1.5*max(0,t-.10)**2)); fl.pose(f,p,rot=fl.w*(m*1.5+t*.35),q=.34*math.exp(-5*t),ear=-1.1*S(t*17)*math.exp(-1.5*t),earw=-1.5*math.exp(-3*t)+.8*S(t*21),leg=S(f*1.9),kind=fl.alt if fl.base=='sing' and fl.alt else fl.base)
                if fl.last and (p.z<-.12 or p.y<-.82) and f<B-1: fl.show(f,False); fl.gone=1
                continue
            if f<fl.land and f<B-1:
                if getattr(fl,'gone',0): fl.show(f,True); fl.gone=0
                t=(fl.land-f)/fl.fall; ang=(fl.w/420)*170*t; fl.pose(f,(x+.02*t*fl.flip,y,z0+.60*t*t+.02*t),rot=ang,q=.20*min(1,t*3),earw=-1.7*min(1,t*3),leg=S(f*1.6+fl.ph*6),kind=fl.base); continue
            tl=(f-fl.land)/30; sq=.38*(-math.exp(-7*tl)*math.cos(tl*19)) if tl<1 else 0; ew=1.6*math.exp(-3.5*tl)*S(tl*20) if tl<1.3 else 0
            b=f/15; u=sm((f-ALL+4)/10)*(1-sm((f-150)/6)); bob=abs(S(E_*b)); sw=S(E_*b); s_=sm((f-196)/18); a1=max(sm((f-176)/8)*(1-sm((f-188)/6))*.45,s_); prox=max(0,1-dist/.19); side=1 if x>sx else -1
            near=.05*spring((f-150)/30,3,6)+sum(.07*spring((f-q.land)/30,5,9) for q in rest if q is not fl and abs(q.i-fl.i)+abs(q.j-fl.j)==1 and f>q.land)
            calm=1-u; rot=9*sw*fl.amp*u+14*a1*side*(.25+prox)+1.1*S(2*E_*f/40+fl.ph*9)*calm; q=(.075*bob-.02)*u*fl.amp+sq+near-.09*a1+.012*S(2*E_*f/30+fl.ph*7)*calm+(.018*S(f*2.2+fl.ph*5)*sm((f-215)/8))
            sing=fl.alt if (u>.5 and int(b+fl.ph*2)%2) else fl.base; kd='roll' if (a1>.35 and 'roll' in fl.k) else (sing if u>.5 else fl.base)
            fl.pose(f,(x,y,z0+.006*bob*fl.amp*u),rot=rot,q=q,ear=.8*S(E_*(b-.25))*u+.5*a1*side,earw=ew+1.5*a1,kind=kd)
    for f in range(-1,N+1):
        fb=f-B if f>=B-1 else f+N-B; t=fb/30; k=spring(t,5,7); ta=(f-TAP)/30; j=.25*spring(ta,6,10) if 0<ta<2 else 0
        key(tr,f,(0,.012*k,max(0,.012*abs(k)+.004*abs(j))),(math.radians(-5*k-1.2*j),0,math.radians(2.5*k)))
    h=Hornet(1.95)
    for f in range(-1,N+1):
        fb=f-B if f>=B-1 else f+N-B; t=fb/30; b=f/15; bob=.03*S(2*E_*b)*sm((f-112)/10)*(1-sm((f-150)/8)); nz=0; nd=(205,455,80)
        base=(.004,.133,top)
        if f>=B-1 or f<44:
            if t<0: t=0
            bl=math.exp(-3.0*t); wob=S(t*30); diz=9*S(t*22)*sm((f-14)/5)*(1-sm((f-34)/8)) if f<B-1 else 0
            hornet_idle(h,f,sway=2.6*bl+.35*wob*bl,horn=1.7*bl+.5*wob*bl,head=20*bl+7*wob*bl+diz,flare=.9*bl,bob=.10*spring(t,3,4),lean=13*bl,flex=wob*bl); rx=.022*(1-bl)*(1-(sm((f-30)/12) if f<B-1 else 0)); key(h.root,f,(base[0]+rx,.133+.01*(1-bl)*(1-(sm((f-30)/12) if f<B-1 else 0)),top),(0,0,0))
        else:
            ta=(f-TAP)/30; lift=sm((f-50)/8)*(1 if f<TAP-2 else max(0,1-(f-TAP+2)/2.)); nz=150*lift; nd=(205,455,80+34*lift-(9*math.exp(-7*ta)*math.cos(ta*30) if ta>0 else 0)+7*scared_(f)); hopz=.016*lift
            scared=sm((f-196)/14); peek=sm((f-160)/8)*(1-sm((f-190)/8))
            hornet_idle(h,f,sway=.25*S(E_*b)*sm((f-112)/10)*(1-sm((f-150)/8))-.8*lift+(1.2*spring(ta,3,4) if ta>0 else 0)+.5*scared,horn=(-.9*spring(ta,4,5) if ta>0 else 0)-.25*lift+.35*scared,head=6*S(E_*b)*sm((f-112)/10)*(1-sm((f-150)/8))-8*lift+(9*math.exp(-6*ta) if ta>0 else 0)-6*peek+11*scared+1.2*S(f*2.3)*sm((f-218)/6),lean=-4*lift+6*scared,bob=bob+.10*lift+(-.16*math.exp(-9*ta)*math.cos(ta*24) if ta>0 else 0)-.06*scared,flare=.7*math.exp(-6*ta)*(ta>0) if ta>0 else 0)
            key(h.root,f,(base[0]+.006*scared,.133,top+hopz),(0,0,0))
        h.needle(nd[0],nd[1]+nz,nd[2]); h.nd.keyframe_insert('location',frame=f); h.nd.keyframe_insert('rotation_euler',frame=f)
    if part=='A':   # looks left, looks right, sighs.. then crouch and jump out to hunt
        G=59
        for f in range(16,N+1):
            if f<44:
                lk=path_(f,((16,0),(20,1),(25,1),(29,-1),(34,-1),(38,0))); sg=sm((f-36)/4)*(1-sm((f-43)/6)); u0=sm((f-15)/5)
                hornet_idle(h,f,sway=.25*lk*u0+.2,horn=-.35*lk*u0,head=-15*lk*u0+9*sg,lean=-3.5*lk*u0+3*sg,bob=-.13*sg+.03*abs(lk),flare=.15*sg); key(h.root,f,(base[0]+.022*(1-u0)*0+.004*lk,.133,top),(0,0,0)); continue
            sg=1-sm((f-43)/6); u=sm((f-49)/8); v=(f-G)/30; up=max(0,v); jx=-.55*up; jz=1.15*up-.35*up*up; cr=-.38*u-.13*sg if f<G else .46*math.exp(-4*v)
            hornet_idle(h,f,sway=(.2-.6*u) if f<G else 2.6,horn=.40*u if f<G else 1.5,head=(9*sg-9*u) if f<G else 10,lean=(3*sg+10*u) if f<G else -22,bob=cr,flare=.25*u if f<G else .7)
            key(h.root,f,(base[0]+jx,.133,top+jz),(0,0,0)); h.needle(205,455-60*u if f<G else 455,80-10*u if f<G else 62); h.nd.keyframe_insert('location',frame=f); h.nd.keyframe_insert('rotation_euler',frame=f)
    if part=='B':   # back from the hunt: drops onto the cup, needle first
        for f in range(56,72):
            v=(f-60)/30; k_=-.40*math.exp(-9*max(0,v))*math.cos(max(0,v)*26) if f>=60 else .30
            hornet_idle(h,f,sway=(-2.2 if f<60 else 1.6*spring(v,3,4)),horn=(-1.0 if f<60 else 1.1*spring(v,4,5)),head=(-10 if f<60 else 12*math.exp(-6*v)),lean=0,bob=k_,flare=1.0*math.exp(-7*max(0,v)))
            key(h.root,f,(base[0],.133,top+(max(0,60-f)*.065 if f<60 else 0)),(0,0,0)); h.needle(205,455+(120 if f<60 else 0),80+(22 if f<60 else -9*math.exp(-7*v)*math.cos(v*30))); h.nd.keyframe_insert('location',frame=f); h.nd.keyframe_insert('rotation_euler',frame=f)
    c=camera((0,-.55,.30),(0,.02,.07),50,6.3,.62); cd=c.data
    for f in range(-1,N+1):
        fb=f-B if f>=B-1 else f+N-B; t=fb/30; p=ease(0,1,f,146,B) if f<B else 1-sm(fb/16); p=p if f>=100 else max(0,1-sm(fb/16)); m=.85*sm((f-13)/28)*(1 if part=='A' else 1-sm((f-56)/16)) if f<B-1 else 0
        k=max(p,m); sh=.0035*math.exp(-6*t)*S(t*60) if t<1.5 else 0
        sw_=S(E_*f/60); sw_=lerp(sw_,1,sm((f-92)/28)) if (part=='B' and f<120) else sw_; L=Vector((.006*sw_+sx*.35*k+sh,-.60+.125*k,.315-.055*k+sh)); T=Vector((sx*.45*k,.03-.03*k,  .087-.020*k)); key(c,f,L,(T-L).to_track_quat('-Z','Y').to_euler())
        cd.dof.focus_distance=(Vector((sx,sy+.03,.03))-L).length; cd.dof.keyframe_insert('focus_distance',frame=f)
    # flour specks thrown by the sneeze
    m_=D.materials.new('speck'); m_.use_nodes=True; m_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.9,.86,.78,1); r=random.Random(8)
    for i in range(46):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r.uniform(.0005,.0016),subdivisions=2); o=C.object; o.data.materials.append(m_); a_=r.uniform(0,6.283); sp=r.uniform(.25,1.3); v=Vector((math.cos(a_)*sp*.7,-abs(math.sin(a_))*sp*.8-.1,r.uniform(.2,1.2)))
        for f in list(range(-1,45))+list(range(B-1,N+1)):
            fb=f-B if f>=B-1 else f+N-B
            if fb<0: hide(o,f,True); continue
            t=fb/30; mm=(1-math.exp(-5*t))/5; z=.045+v.z*mm-.9*t*t; hide(o,f,z<.002 or fb>44); key(o,f,(sx+v.x*mm,sy-.012+v.y*mm,max(z,.0)))
