# the Short's sound: saud.py mix.wav
import sys,json; from gsnd import *
TL=json.load(open('tl_short.json')); T=TL['T']; V,_=sf.read('vo_short.wav'); A={n:(a,b) for a,b,n in TL['shots']}; at=lambda n:A[n][0]; du=lambda n:A[n][1]-A[n][0]; m=Mix(T); P=m.put
Z=at('s7b'); P(Z+.7,birds(T-Z-.7+at('s3a')),.7); P(Z+.4,sea(T-Z-.4+at('s3a')),.16); P(at('s3b'),wind(Z+.7-at('s3b')),.45); P(at('s5c')-.1,rainy(Z+.6-at('s5c')),.55)   # day sound runs through the loop point
P(Z+.75,links(T-Z-.75+.5,16),.8)
for n in('s1a','s3a','s4a','s5a'): P(at(n)+.5,shatter(1.8),1.05); P(at(n)+.5,sub(),.5); 
for n in('s3a','s4a','s5a'): P(at(n)-.12,whoosh(.36),.5); P(at(n),links(.5,5),.7)
P(at('s1b')-.1,wither(du('s1b')+du('s2a')+.1),1.1); P(at('s2a')-.1,whoosh(.5),.5); P(at('s2a')+.1,sub(),.55); P(at('s3a')+.55,switch(),.8); P(at('s3b')+.2,thunder(2.2),.6); P(at('s4a')+.6,flies(du('s4a')+du('s4b')-.6,1.8),1.2); P(at('s4b')-.1,whoosh(.4),.5); P(at('s5b')-.35,roar(du('s5b')+du('s5c')+.8),1.2); P(at('s5b')+.25,thunder(2.),.5)
P(at('s6a')-.1,whoosh(.6),.4); P(at('s6a'),bell(62),.7); P(at('s7a')-.1,whoosh(.4),.4); P(at('s7a'),bell(69),.7); rv=shatter(.55)[::-1]; P(Z+.66-len(rv)/SR,rv,1.0); P(Z-.1,whoosh(.6),.5); P(Z+.1,wither(.9)[::-1],.6)
n=4*max(1,round(T/(16*60/84))); m.T=T-.05; score(m,[(0,at('s2a'),3),(at('s2a'),at('s6a')-.1,4),(at('s6a')-.1,at('s7b'),1),(at('s7b'),T,3)],240*n/T); m.T=T
for B in(m.X,m.M): e=len(B)-m.N; B[:e]+=B[m.N:m.N+e]   # every tail wraps to the start: no fade, no gap at the loop
finish(m,V,sys.argv[1],mdb=-26,xg=.58,loop=True)
