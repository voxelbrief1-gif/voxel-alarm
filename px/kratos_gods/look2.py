from wd import *
o=[]
for g in ['ZEUS','HERMES','HELIOS']:
    a=load('g_'+g); q=np.load(f'mesh/k_{g}.npz'); k=Part(q['P'],q['N'],q['C'],q['A']); r=[]; c=(k.P.reshape(-1,3).min(0)+k.P.reshape(-1,3).max(0))/2
    D=np.zeros((len(k.P),1,3),'f4')
    for i in range(int(q['m'])): m=q['I']==i; e=k.P[m].reshape(-1,3).mean(0)-c; D[m]=e*.45
    kk=Part(k.P+D,k.N,k.C,k.A)
    for p,an in((a,60),(a,90),(a,150),(kk,75)): r.append(W(None,[p]).draw(S(bg=(.05,.05,.06),t=0),((7.4*np.cos(np.radians(an)),7.4*np.sin(np.radians(an)),2.2),(0,0,1.6),60,0,None,0),480,480))
    o.append(np.concatenate(r,1))
im=np.concatenate([np.concatenate(o[:3],0),np.zeros((1,1920,3),'u1')],0); cv2.imwrite('look2.jpg',cv2.resize(im,None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA)[:,:,::-1])
