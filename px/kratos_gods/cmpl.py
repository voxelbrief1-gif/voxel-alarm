import json,sys,tl,os
A={i:b-a for a,b,i in tl.shots(json.load(open(sys.argv[1])))}; B={i:b-a for a,b,i in tl.shots(json.load(open(sys.argv[2])))}
bad=[]
for i in B:
    have=A[i]*1.08+2/30
    if B[i]>have+.001: bad.append((i,round(have,2),round(B[i],2),os.path.exists(f'raw/{i}.mp4'),os.path.isdir(f'raw/{i}.id')))
print(len(bad),bad)
