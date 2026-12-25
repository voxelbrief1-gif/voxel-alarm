from anim import *
def nkey(h,f,x,z,deg,y=.0015): h.needle(x,z,deg,y); h.nd.keyframe_insert('location',frame=f); h.nd.keyframe_insert('rotation_euler',frame=f)
def obj(n,scale=1,pick=None,rot=(0,0,0),org='bottom'):
    """model as one mesh whose origin is bottom centre (or centre), so it can be keyed directly"""
    e,o=model(n,(0,0,0),0,1,pick); C.view_layer.update(); o=o[0]; o.data=o.data.copy(); o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix(); R=Euler(rot).to_matrix().to_4x4(); o.data.transform(R); P=[v.co for v in o.data.vertices]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
    c=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2] if org=='bottom' else (lo[2]+hi[2])/2)); o.data.transform(Matrix.Translation(-c)); o.data.transform(Matrix.Scale(scale,4)); o['dim']=[(hi[i]-lo[i])*scale for i in range(3)]; return o
def path(f,ks):
    """ks: list of (frame, value) eased"""
    if f<=ks[0][0]: return ks[0][1]
    for (a,u),(b,v) in zip(ks,ks[1:]):
        if f<=b: return lerp(u,v,sm((f-a)/(b-a)))
    return ks[-1][1]
def land_(t,a=.34,d=8,w=24): return -a*math.exp(-d*t)*math.cos(t*w) if t>=0 else 0     # squash that rings out, t in s
def shake(t,a=.004,d=8,w=60): return a*math.exp(-d*t)*S(t*w) if t>=0 else 0
def cam(f0,f1,A,B,TA,TB,focus,lens=50,fst=5.0,sh=()):
    c=camera(A,TA,lens,fst,.6); A,B,TA,TB=map(Vector,(A,B,TA,TB)); F=Vector(focus)
    for f in range(f0-1,f1+2):
        u=sm((f-f0)/(f1-f0))*.7+.3*(f-f0)/(f1-f0); L=A.lerp(B,u); T=TA.lerp(TB,u); s_=sum(shake((f-q)/30,a) for q,a in sh); L=L+Vector((s_*.6,0,s_)); key(c,f,L,(T-L).to_track_quat('-Z','Y').to_euler()); c.data.dof.focus_distance=(F-L).length; c.data.dof.keyframe_insert('focus_distance',frame=f)
    return c
