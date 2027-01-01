# loud fans Short: PC fans rev like an engine, Task Manager, end the app, engine idles. python fans.py still|sheet|farm (like dust.py)
import sys,os,math,random,json; import bpy
import dust as D; from dust import *
from PIL import Image,ImageDraw,ImageFont
S=DB.S; S.clear(); shot=DB.shot
HERE=os.path.dirname(os.path.abspath(__file__)); TMP='/tmp/fscr_%d'%os.getpid(); os.makedirs(TMP,exist_ok=True)
FN=lambda s,n='Inter-Black.otf':ImageFont.truetype(f'{HERE}/fonts/{n}',s)
FR=lambda s:FN(s,'Inter-Regular.otf') if os.path.exists(f'{HERE}/fonts/Inter-Regular.otf') else FN(s)
ROWS=[('Background Helper',98.0),('Web Browser',1.2),('Music Player',0.6),('Chat App',0.3),('Game Launcher',0.2),('System',0.1)]
ROWS=[('Launcher Update Service',97.8,'312 MB'),('Web browser (14)',1.1,'1,204 MB'),('Music player',0.4,'188 MB'),('Chat (6)',0.3,'402 MB'),('Photos',0.1,'96 MB'),('Desktop Window Manager',0.1,'74 MB'),('Windows Explorer',0.0,'121 MB')]
def heat(c): k=min(1,c/70); return (int(255-10*k),int(244-104*k),int(196-196*k)) if c>0.05 else (46,46,52)
def screen(mode,t=0,cur=None,click=0,gone=0):
    "desktop at 3 AM, or a dark task list in the style of Windows 11 (own drawing, invented app names)"
    key=f'{TMP}/{mode}_{int(t*30)}_{cur}_{int(click*10)}_{int(gone*10)}.jpg'
    if os.path.exists(key): return key
    W,H=1600,900; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im,'RGBA'); M=lambda s:FN(s,'Inter-Medium.otf')
    for y in range(H): d.line([(0,y),(W,y)],fill=(int(8+26*y/H),int(14+30*y/H),int(40+50*y/H)))
    for k in range(5): d.ellipse((700+60*k,60+40*k,1500-50*k,760-60*k),fill=(40+20*k,70+25*k,160+15*k,26))
    d.rectangle((0,H-58,W,H),fill=(22,24,32,245)); [d.rounded_rectangle((640+58*i,H-48,682+58*i,H-10),8,fill=(70+30*i,110,200,230)) for i in range(5)]; d.text((W-150,H-46),'3:04 AM',font=M(24),fill=(235,235,240))
    if mode=='tm':
        x0,y0,x1,y1=150,40,1450,830; d.rounded_rectangle((x0,y0,x1,y1),14,fill=(32,32,36,252)); d.rectangle((x0,y0,x0+70,y1),fill=(38,38,44))
        for k in range(7): d.rounded_rectangle((x0+20,y0+80+62*k,x0+50,y0+110+62*k),6,outline=(200,200,210),width=3)
        d.rounded_rectangle((x0+8,y0+78,x0+62,y0+114),8,fill=(70,110,180,120)); d.text((x0+96,y0+16),'Task Manager',font=M(24),fill=(220,220,226)); d.rounded_rectangle((x0+330,y0+10,x0+760,y0+50),8,fill=(44,44,50),outline=(70,70,78)); d.text((x0+356,y0+19),'Type a name, publisher, or PID to search',font=M(17),fill=(150,150,158)); d.text((x1-420,y0+22),'Run new task',font=M(20),fill=(215,215,222)); d.text((x0+96,y0+62),'Processes',font=FN(34),fill=(245,245,248))
        tot=sum(r[1] for r in ROWS if not(gone>.5 and r[1]>50)); cpu=min(100,round(tot+1.2)); cx=x1-520; mx=x1-330; dx=x1-170
        d.text((cx,y0+70),f'{cpu}%',font=FN(30),fill=(255,255,255)); d.text((cx,y0+108),'CPU  v',font=M(22),fill=(200,205,215)); d.text((mx,y0+70),'41%',font=FN(30),fill=(255,255,255)); d.text((mx,y0+108),'Memory',font=M(22),fill=(200,205,215)); d.text((dx,y0+70),'1%',font=FN(30),fill=(255,255,255)); d.text((dx,y0+108),'Disk',font=M(22),fill=(200,205,215))
        d.text((x0+96,y0+110),'Name',font=M(22),fill=(200,205,215)); d.line([(x0+80,y0+146),(x1-10,y0+146)],fill=(60,60,66),width=2)
        rows=[r for r in ROWS if not(gone>.5 and r[1]>50)]; y=y0+160; d.text((x0+96,y),'Apps (%d)'%len(rows),font=FN(22),fill=(150,190,255)); y+=44
        for nm,c,mem in rows:
            hot=c>50
            if hot: d.rectangle((x0+80,y-8,x1-10,y+46),fill=(90,90,100,255) if click<.5 else (70,110,180,255))
            d.rounded_rectangle((x0+100,y+4,x0+128,y+32),6,fill=(80+(hash(nm)%120),120,200)); d.text((x0+146,y+2),nm,font=M(26),fill=(240,240,244))
            d.rectangle((cx-20,y-8,mx-30,y+46),fill=heat(c)+(255,)); d.text((cx,y+2),f'{c:.1f}%',font=M(26),fill=(20,20,24) if c>0.05 else (225,225,230)); d.text((mx,y+2),mem,font=M(26),fill=(225,225,230)); d.text((dx,y+2),'0 MB/s',font=M(26),fill=(225,225,230)); y+=60
        bx=(x1-250,y0+14,x1-24,y0+58); d.rounded_rectangle(bx,8,fill=(76,140,240,255) if click>.5 else (58,58,66,255)); d.text((bx[0]+44,bx[1]+8),'End task',font=M(24),fill=(255,255,255))
        if cur: px,py=cur; d.polygon([(px,py),(px,py+54),(px+14,py+40),(px+26,py+64),(px+36,py+58),(px+24,py+36),(px+42,py+34)],fill=(255,255,255),outline=(0,0,0))
    im.save(key,quality=93); return key
def scrmat():
    m=bpy.data.materials.new('scr'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.01,.01,1); b.inputs['Roughness'].default_value=.25; i=n.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(screen('desk')); l.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.1
    def show(p):
        if i.image.filepath!=p: i.image.filepath=p; i.image.reload()
    return m,show
def quad(P,m): o=mesh('sc',P,[(0,1,2,3)],m); uv=o.data.uv_layers.new(name='u'); [setattr(uv.data[k],'uv',q) for k,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return o
def monitor(R,w=13.0,loc=(-8.5,5.5,9.2),rz=.55):
    e=E('MON'); e.parent=R['root']; e.location=loc; e.rotation_euler=(0,0,pi/2+rz); h=w*9/16; bz=smudge(new('bez',(.014,.014,.016),.35),.28,.5,2)
    par(box('mb',(w+.3,.34,h+.3),(0,.19,0),bz,.07),e); par(box('neck',(.8,.5,4.2),(0,.9,-h/2-1.6),bz,.08),e); par(box('foot',(4.6,3.0,.25),(0,1.0,-h/2-3.6),bz,.08),e)
    m,show=scrmat(); par(quad([(-w/2,-.01,-h/2),(w/2,-.01,-h/2),(w/2,-.01,h/2),(-w/2,-.01,h/2)],m),e); return e,show
def mug(R,loc=(3.0,12.6,0)):
    e=E('MUG'); e.parent=R['root']; e.location=loc; c=smudge(new('cer',(.62,.08,.06),.35,0,.4),.3,.45,2); par(cyl('mg',.9,2.1,(0,0,1.05),c,'Z',48,None,.06),e); par(cyl('in',.78,.1,(0,0,2.02),new('cof',(.08,.04,.02),.2),'Z',40,None,0),e); par(torus(.55,.13,c,(.98,0,1.1)),e).rotation_euler=(pi/2,0,0); return e
def blur(R):
    "a soft red disk over each front fan = the blades at full speed"
    bl=glow('blur',(1,.03,.01),0.); ds=[]
    for f in R['front']:
        o=cyl('bd',1.14,.04,tuple(f.location+Vector((0,-.18,0))),bl,'Y',48,None,0); o.parent=R['root']; ds.append(o)
    return bl,ds
def night(R):
    w=bpy.context.scene.world.node_tree.nodes
    for n in w:
        if n.type=='BACKGROUND': n.inputs[1].default_value*=.18
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.data.energy*=.16
    mp=L((-8.5,5.5,9.2)); soft(tuple(Vector(mp)+Vector((2.5,2,0))),L((0,8,4)),6,520,(.55,.68,1),'screenlight'); soft(L((8,14,14)),L((0,6,3)),3,90,(1,.78,.55),'lamp')
    setglow(R['fanglow'],1.3,(.05,.45,1)); setglow(R['cardglow'],2.2,(.6,.1,1)); rg=glow('deskrgb',(.55,.1,1),2.0)
    e=R['root']; kb=par(bevel(box('kb',(9.0,3.0,.45),(-1.5,15.2,.25),smudge(new('kbm',(.03,.03,.035),.5),.35,.55,2),0),.08,2),e); [par(box('key',(.62,.62,.18),(-5.4+.72*c,14.1+.72*r,.55),new('kc',(.06,.06,.07),.45),.04),e) for r in range(4) for c in range(12)]
    par(box('kbg',(9.2,3.2,.05),(-1.5,15.2,.03),rg,0),e); par(bevel(cyl('ms',.7,.5,(4.6,15.6,.25),new('msm',(.03,.03,.035),.4),'Z',32,None,0),.1,2),e).scale=(1,1.6,1)
def room_pc():
    R=pcset(False,front=False); e,show=monitor(R); m=mug(R); bl,ds=blur(R); R.update(show=show,mug=m,bl=bl,ds=ds); night(R); return R
P0=((7.6,19.5,6.2),(-.6,8.5,4.6),42); P1=((4.6,15.2,5.0),(.2,8.5,4.6),50)      # front view: fans face-on, mug in front, monitor behind-left
MON=((4.0,16.5,12.2),(-8.5,5.5,9.6),36)                                          # close on the monitor
def engine(R,t,k):
    "k 0..1 = how hard the fans rev; the mug rattles with it"
    fanspin(R,1.5*t+k*t*34); setglow(R['bl'],.45*k**1.5); [setattr(o,'hide_render',k<.12) for o in R['ds']]
    r=random.Random(int(t*30)); a=.05*k; R['mug'].location=(3.0+r.uniform(-a,a)+.1*k*min(t,1.2),12.6+r.uniform(-a,a),0); R['mug'].rotation_euler=(0,0,r.uniform(-a,a)*1.5)
@shot
def A():
    "frame 0 = loop point: fans rev into a red blur, the mug rattles, empty desktop behind"
    R=room_pc()
    def pose(t,d): R['show'](screen('desk',t)); engine(R,t,ez(sg(t,.05,.75))); hc(min(1,t/d),P0,P1,6,(.2,8.5,4.6))
    return pose
@shot
def B():
    "monitor: Task Manager opens, sorted by CPU, one app at 98%"
    R=room_pc()
    def pose(t,d): R['show'](screen('tm',t)); engine(R,t+3,1); hc(t/d,MON,((3.2,15.6,12.0),(-8.5,5.5,9.6),39),5)
    return pose
@shot
def C():
    "cursor goes to End task and clicks; the row disappears"
    R=room_pc()
    def pose(t,d):
        v=sg(t,.1,d*.72); u=1-(1-v)**3; cur=(int(560+(1300-560)*u-60*math.sin(math.pi*u)),int(520+(70-520)*u+25*math.sin(math.pi*v*2)*(1-v)))   # eases out like a hand, small arc; cl=1 if t>d*.8 else 0; gone=1 if t>d*.9 else 0
        R['show'](screen('tm',t,cur,cl,gone)); engine(R,t+5,1); hc(t/d,((3.2,15.6,12.0),(-8.5,5.5,9.6),39),((3.0,15.3,11.95),(-8.5,5.5,9.6),40),5)
    return pose
@shot
def C2():
    "the engine winds down: blades slow to calm, the mug stops; camera lands on frame 0"
    R=room_pc()
    def pose(t,d): k=1-ez(sg(t,0,min(1.4,d*.7))); R['show'](screen('desk',t)); engine(R,t,k); hc(min(1,t/d),P1,P0,6,(.2,8.5,4.6))
    return pose
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        w,h,spp=map(int,sys.argv[3:6]); last=None
        for q in sys.argv[6:]:
            n,t,d=q.split(',')
            if n!=last: bpy.ops.wm.read_factory_settings(use_empty=True); pose=S[n](); DB.eng(w,h,spp); last=n
            DB.run(n,float(t),float(d),f'{sys.argv[2]}/{n}_{float(t):.2f}.jpg',w,h,spp,pose)
        sys.exit()
    if sys.argv[1]=='still': DB.run(sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],*map(int,sys.argv[6:9]))
    else:
        TL=json.load(open('tl_use.json')); MAP=dict(A1='A',B1='B',C1='C',C2='C2')
        for x in TL['shots']: x[3]=MAP.get(x[3],x[3])
        json.dump(TL,open('tl_farm.json','w')); DB.TLF='tl_farm.json'; DB.farm(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5].split(',') if len(sys.argv)>5 and sys.argv[5]!='all' else None)
