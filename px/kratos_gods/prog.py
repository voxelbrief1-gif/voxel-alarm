import json,glob,os,tl,sys
T=json.load(open(sys.argv[1])); S=tl.shots(T); tot=0;dn=0
for a,b,i in S:
    n=round((b-a)*30); tot+=n
    if glob.glob(f'{sys.argv[2]}/{i}.mp4'): dn+=n
print(dn,tot,round(dn/tot,3))
