from anim import *
F0,F1=120,179
def steam(o_z,n=10,seed=2):
    r=random.Random(seed); m=D.materials.new('st'); m.use_nodes=True; T=m.node_tree; N=T.nodes; K=T.links; N.clear(); tc=N.new('ShaderNodeTexCoord'); g=N.new('ShaderNodeTexGradient'); g.gradient_type='SPHERICAL'; mp=N.new('ShaderNodeMapping'); K.new(tc.outputs['Object'],g.inputs[0]); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=4; K.new(tc.outputs['Object'],no.inputs['Vector'])
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; K.new(g.outputs[1],mu.inputs[0]); K.new(no.outputs[0],mu.inputs[1]); oi=N.new('ShaderNodeObjectInfo'); m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; K.new(mu.outputs[0],m2.inputs[0]); K.new(oi.outputs['Alpha'],m2.inputs[1])
    d=N.new('ShaderNodeEmission'); d.inputs[0].default_value=(.9,.85,.85,1); d.inputs[1].default_value=.55; tp=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); K.new(m2.outputs[0],x.inputs[0]); K.new(tp.outputs[0],x.inputs[1]); K.new(d.outputs[0],x.inputs[2]); o=N.new('ShaderNodeOutputMaterial'); K.new(x.outputs[0],o.inputs[0]); L=[]
    for i in range(n): bpy.ops.mesh.primitive_plane_add(size=2,rotation=(E_/2,0,0)); q=C.object; q.data.materials.append(m); q.visible_shadow=False; L.append((q,r.uniform(-1,1),r.uniform(0,1),r.uniform(.8,1.3),r.uniform(0,6)))
    return L
def build():
    counter(); a,b=night(rot=2.2,kpos=(-.40,-.45,.50),rpos=(.5,.45,.5)); a.data.energy=13; b.data.energy=10; bulbs(z=.46,seed=5)
    e,o=model('electric_stove',(0,0,0),0,1,['zzz']) if 0 else (None,None)
    pe,po=model('pot_enamel_01',(0,0,0),0,1); lid=[x for x in po if 'lid' in x.name][0]; base=[x for x in po if 'base' in x.name][0]
    C.view_layer.update(); lm=lid.matrix_world.copy(); lid.parent=None; lid.matrix_world=lm; lo,hi=bbox([base]); bc=(lo+hi)/2; off=Vector((.045,.02,0))-Vector((bc.x,bc.y,lo.z)); pe.location+=off; ll=lm.translation+off; lr=lm.to_euler(); lo,hi=bbox([lid]); lc=(lo+hi)/2-lid.matrix_world.translation; rimz=lo.z; print('pot',rimz,lc)
    model('yellow_onion',(-.165,.10,0),.5,1.1); model('food_kiwi_01',(.155,-.155,0),.2,.8); model('jug_01',(.27,.42,0),2.6,.9); model('wooden_spoon',(-.02,-.20,0),1.35,.8)
    P=150; FS=[]; r=random.Random(5)
    for i in range(9):
        f_=Flea([['big','sing','roll'][i%3]],r.uniform(1.0,1.2),i+30); f_.v=((i-4)/4*.62+r.uniform(-.06,.06),r.uniform(-.35,.10),r.uniform(1.5,2.25)); f_.t0=P+r.choice([0,1,2,3,5]); f_.w=r.uniform(-260,260); FS.append(f_)
    FS[4].v=(-.10,-1.25,1.55); FS[4].t0=P+1
    h=Hornet(1.55); h.needle(205,455,20); HX=-.115; ST=steam(0,12); peek=Flea(['big'],1.15,77)
    for f in range(F0-1,F1+2):
        t=(f-P)/30; hz=0
        # lid: rattles on the beat, flies, lands on her head
        kn=0
        for q,am in ((124,.5),(131,.8),(135,.8),(140,1.1),(143,1.2),(146,1.4)): kn=max(kn,am*S(E_*min(1,(f-q)/3.5)) if q<=f<q+3.5 else 0)
        LAND=170; headtop=.0+ (150+545+800)*5.4e-5*1.55*.94
        if f<P: p=ll+Vector((0,0,.012*kn)); ro=Euler((lr.x+.05*kn,lr.y+.14*kn*(1 if (f//4)%2 else -1),lr.z))
        elif f<LAND: u=(f-P)/(LAND-P); tgt=Vector((HX+.004,-.03,headtop-.040))-Vector((0,0,lc.z)); p=Vector((lerp(ll.x,tgt.x-lc.x,u),lerp(ll.y,tgt.y-lc.y,u),lerp(ll.z,tgt.z,u)+.30*4*u*(1-u))); ro=Euler((lr.x,lr.y-2*E_*u+.0,lr.z))
        else: t2=(f-LAND)/30; sq=.018*spring(t2,4,6); tgt=Vector((HX+.004,-.03,headtop-.040-lc.z)); p=Vector((tgt.x-lc.x,tgt.y-lc.y,tgt.z-.030*(1-math.exp(-9*t2))-sq)); ro=Euler((lr.x,lr.y+.16*(1-math.exp(-8*t2))+.18*spring(t2,2.6,3),lr.z))
        key(lid,f,p,ro)
        key(pe,f,Vector(pe.location),(pe.rotation_euler.x,.03*kn*(1 if (f//4)%2 else -1)+(.05*spring(t,5,7) if t>0 else 0),pe.rotation_euler.z))
        for fl in FS:
            tt=(f-fl.t0)/30
            if tt<0: fl.pose(f,(.045,.02,.10),kind=None); fl.show(f,False); fl.on=0
            else:
                if not getattr(fl,'on',0): fl.show(f,True); fl.on=1
                k=2.2; m=(1-math.exp(-k*tt))/k; z=.13+fl.v[2]*m-2.6*tt*tt*.62; fl.pose(f,(.045+fl.v[0]*m,.02+fl.v[1]*m,z),rot=fl.w*m*1.6,q=.35*math.exp(-5*tt),ear=-1.2*S(tt*16)*math.exp(-tt),earw=-1.4*math.exp(-3*tt),leg=S(f*1.8)); 
                if z<-.1: fl.show(f,False)
        for q,sx,ph,sz,rr in ST:
            life=((f-120)/38+ph)%1 if f<P else None; act=.35+.4*kn if f<P else 0
            if f>=P: u=max(0,t-ph*.25); life=min(1,u*1.5); act=1.5*(1-life) if u>0 else 0
            else: act*=S(E_*life)
            s_=(.018+.055*life)*sz*(1.7 if f>=P else 1); q.location=(.045+sx*(.075+ (.10*life if f>=P else .02)),-.01+.02*ph,rimz+.01+.16*life*(1.5 if f>=P else 1)); q.rotation_euler=(E_/2,rr+life*1.2,0); q.scale=(s_,s_,s_); q.color=(1,1,1,act)
            for dp in('location','rotation_euler','scale','color'): q.keyframe_insert(dp,frame=f)
        L2=(f-170)/30
        if f<P: hornet_idle(h,f,sway=.2+.25*kn,horn=.25*kn,head=4+3*S(f*.12),lean=0,bob=.02*kn)
        elif f<170: hornet_idle(h,f,sway=1.6*math.exp(-3*t),horn=1.4*math.exp(-3*t)+.4*S(t*26)*math.exp(-3*t),head=16*math.exp(-1.2*t),lean=-9*math.exp(-3*t),flare=.6*math.exp(-3*t),bob=.12*spring(t,3,4))
        else: hornet_idle(h,f,sway=.5*spring(L2,3,3),horn=0,head=3,lean=2*S(L2*14)*math.exp(-2*L2),flare=.7*math.exp(-5*L2),bob=-.20*math.exp(-7*L2)*math.cos(L2*18))
        key(h.root,f,(HX,-.03,0),(0,0,0))
    c=camera((0,-.6,.24),(-.005,0,.115),50,3.5)
    for f in range(F0-1,F1+2): u=ease(0,1,f,120,180); t=(f-P)/30; sh=.005*math.exp(-6*t)*S(t*55) if t>0 else 0; key(c,f,(-.01+.02*u+sh,-.66+.05*sm((f-120)/30)-.05*out3(max(0,t)*3),.22+.02*u+sh))
    c.data.dof.focus_distance=.62
