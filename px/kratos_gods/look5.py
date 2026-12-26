from wd import *
r=[]
for n,R,z in(('throne',4,1),('hand',5,0),('pad',2.4,0),('gate',6,1.6),('pl0_HEPHAESTUS',5,.6),('sword',4,1),('box',3.2,.4),('cabin',3.2,.6),('fly',1.9,0)):
    p=load(n)
    if n=='box': p=cat([p,load('lid').at(TR(0,.5,.8,1,0,-.9))])
    if n=='gate': p=cat([p,load('leaf').at(TR(-.92,0,0,1,-.6)),load('leaf').at(TR(.92,0,0,(-1,1,1),.6))])
    if n=='cabin': p=cat([p,load('door').at(TR(.02-.27+.27,-.62,.03,.9))])
    if n=='fly': p=cat([p,load('wingL').at(TR(.05,0,.12,1,0,.2)),load('wingR').at(TR(.05,0,.12,1,0,-.2))])
    a=np.radians(65 if n in('throne','pl0_HEPHAESTUS') else -60); r.append(W(None,[p]).draw(S(bg=(.05,.05,.06),t=0),((R*np.cos(a),R*np.sin(a),z+R*.35),(0,0,z),42,0,None,0),420,420))
cv2.imwrite('look5.jpg',np.concatenate([np.concatenate(r[i:i+3],1) for i in(0,3,6)],0)[:,:,::-1])
