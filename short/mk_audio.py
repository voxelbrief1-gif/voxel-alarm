# sounds of the day file -> lists for loopmix.py; gains lowered by the word check live in duck.json
import json,os,numpy as np,librosa,sys; from snd import *; from anchors import *
v=np.load('vo.npz'); DK=json.load(open('duck.json')) if os.path.exists('duck.json') else {}
F=[(k,at(t),g*DK.get(str(i),1)) for i,(k,t,g) in enumerate(D['sounds'])]; B=[('room',0,T,.5)]+[(k,at(a),at(b)-at(a),g*DK.get('b%d'%i,1)) for i,(k,a,b,g) in enumerate(D.get('beds',[]))]
OFF=0
