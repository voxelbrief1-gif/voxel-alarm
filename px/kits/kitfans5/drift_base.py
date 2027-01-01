# stick drift Short: scenes on look3 + pad3. python drift.py still SHOT t d out w h spp | seg (farm: SHARD/NSHARDS)
import sys,os,math,random,json,bpy
import numpy as np; from look3 import *; from parts import *; from help3 import *
from mathutils import Vector
pi=math.pi; sin,cos=math.sin,math.cos; ez=lambda u:0 if u<=0 else 1 if u>=1 else u*u*(3-2*u); sg=lambda t,a,b:min(1,max(0,(t-a)/(b-a))); mix=lambda a,b,u:tuple(x+(y-x)*u for x,y in zip(a,b))
BL=os.environ.get('PAD','/home/user/w/pad3.blend'); GM=os.environ.get('GAME','/home/user/w/game'); S={}
def shot(f): S[f.__name__]=f; return f
def mv(u,a,b,ta,tb,l0,l1,foc,f=4,r0=0,r1=0): e=.6*ez(u)+.4*u; return cam(mix(a,b,e),mix(ta,tb,e),l0+(l1-l0)*e,foc,f,r0+(r1-r0)*e)
def glow(name,c,s):
    m=new(name,(0,0,0),.6); b=m.node_tree.nodes['Principled BSDF'].inputs; b['Emission Color'].default_value=(*c,1); b['Emission Strength'].default_value=s; return m
RED=(1,.012,.006)
def xray(R,v): R['BODY'].material_slots[0].material.node_tree.nodes['XRAY'].outputs[0].default_value=v
def bar(R,v): R['BODY'].material_slots[0].material.node_tree.nodes['GLOW'].inputs[1].default_value=v
def run(nm,t,d,out,w,h,spp,pose=None,mb=False):
    if pose is None: pose=S[nm](); eng(w,h,spp)
    pose(t,d); s=bpy.context.scene; s.render.filepath=out; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; bpy.ops.render.render(write_still=True); return pose
def farm(w,h,spp,only=None,rng_=None):
    import subprocess; TL=json.load(open(globals().get('TLF','tl_use.json'))); sh=TL['shots']; NF=int(round(TL['T']*30)); I=int(os.environ.get('SHARD',0)); N=int(os.environ.get('NSHARDS',1)); of=lambda f:next(s for s in sh if s[1]-1e-6<=f/30<s[2]-1e-6); fr=[f for f in range(NF) if not only or of(f)[0] in only]
    if os.environ.get('FRAMES'): ok=set(map(int,open(os.environ['FRAMES']).read().split())); fr=[f for f in fr if f in ok]   # only these frames, the rest by tools/rife/rife_fill.py
    C=TL.get('cost',{}); cs=[C.get(of(f)[0],1) for f in fr]; tot=sum(cs); acc=0; mine=[]
    for f,c in zip(fr,cs):
        if int(min(N-1,(acc+c/2)/tot*N))==I: mine.append(f)
        acc+=c
    if os.environ.get('STEP'): st=int(os.environ['STEP']); mine=[f for f in range(I*st,NF,st*N)] if 0 else [f for f in range(0,NF,st)][I*(NF//st+1)//N:(I+1)*(NF//st+1)//N]
    os.makedirs('out',exist_ok=True); os.makedirs('fr',exist_ok=True); cur=None; print('shard',I,N,mine[:1],mine[-1:],len(mine),flush=True)
    for f in mine:
        s=of(f); key=s[0]
        if key!=cur:
            bpy.ops.wm.read_factory_settings(use_empty=True); pose=S[s[3] if len(s)>3 else key](); eng(w,h,spp); bpy.context.scene.render.use_persistent_data=True; cur=key
            for k,v in TL.get('marks',{}).get(key,{}).items(): setattr(pose,k,v)
        pose(f/30-s[1],s[2]-s[1]); r=bpy.context.scene.render; r.filepath=os.path.abspath(f'fr/f{f:04d}.png'); r.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
    if os.environ.get('STEP'): return
    # one intra video per run of frames
    runs=[]; 
    for f in mine:
        if runs and f==runs[-1][-1]+1: runs[-1].append(f)
        else: runs.append([f])
    for q in runs: subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-start_number',str(q[0]),'-i','fr/f%04d.png','-frames:v',str(len(q)),'-c:v','libx264','-preset','slow','-crf','11','-g','1','-pix_fmt','yuv444p','-color_range','pc','-vf','scale=out_color_matrix=bt709:out_range=pc',f'out/seg_{q[0]:04d}_{len(q):03d}.mp4'],check=True)
