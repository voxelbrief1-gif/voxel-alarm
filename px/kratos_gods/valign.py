import difflib,re,numpy as np
N=lambda s:re.sub(r"[^a-z0-9]","",s.lower())
def align(text,words):
    """script words with the times heard; words the transcript wrote differently (140) share the span"""
    S=text.split(); A=[N(w) for w in S]; B=[N(w[0]) for w in words]; out=[None]*len(S)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): out[i1+k]=[S[i1+k],words[j1+k][1],words[j1+k][2]]
        elif i2>i1:
            if j2>j1: a,b=words[j1][1],words[j2-1][2]
            else: a=words[j1-1][2] if j1 else 0; b=words[j1][1] if j1<len(words) else a+.3
            c=np.cumsum([0]+[len(x)+1 for x in A[i1:i2]]); c=a+(b-a)*c/c[-1]
            for k in range(i2-i1): out[i1+k]=[S[i1+k],float(c[k]),float(c[k+1])]
    return out
def env(x,sr,h=.01):
    n=int(sr*h); e=np.sqrt(np.array([np.mean(x[i:i+n]**2) for i in range(0,len(x)-n,n)])+1e-12); return 20*np.log10(e)
def edges(x,sr,a,b,th=-46):
    """real sound start/end near [a,b]"""
    e=env(x,sr); e=e-np.percentile(e,95)+0; i=int(a*100); j=min(len(e)-1,int(b*100)); th=-38
    while i>0 and e[i]>th: i-=1
    while i<j and e[i]<=th: i+=1
    while j<len(e)-1 and e[j]>th: j+=1
    while j>i and e[j]<=th: j-=1
    return i/100,(j+1)/100
