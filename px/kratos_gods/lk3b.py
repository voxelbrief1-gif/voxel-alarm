import bpy
from wd import *; import st2
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
q=np.load('st/hera.npz'); v,t=q['v'],q['t']; n,l=CC(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(len(v),)*2),directed=False); c=np.bincount(l); print(n,sorted(c)[-5:])
o=[]
for k in np.argsort(-c)[:2]:
    m=l[t[:,0]]==k; u=np.unique(t[m]); r=-np.ones(len(v),int); r[u]=np.arange(len(u)); np.savez(f'st/hs{len(o)}.npz',v=v[u],t=r[t[m]]); p=st2.get(f'hs{len(o)}',270,(.8,.78,.74)); o.append(p); print(k,m.sum(),v[u].min(0),v[u].max(0))
d=st2.get('hera2',270,(.8,.78,.74)); r=[]
for p,z in((o[0],.93),(o[1],.93),(d,.5)):
    R=.30 if z>.9 else 1.3
    for an in(90,60,130): r.append(W(None,[Part(*p)]).draw(S(bg=(.05,.05,.06),t=0),((R*np.cos(np.radians(an))*2.2,R*np.sin(np.radians(an))*2.2,z),(0,0,z),75,0,None,0),420,420))
cv2.imwrite('look3.jpg',np.concatenate([np.concatenate(r[i:i+3],1) for i in(0,3,6)],0)[:,:,::-1])
