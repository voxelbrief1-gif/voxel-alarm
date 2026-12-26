import sys,resource,time,shots as SH
for i in sys.argv[1:]:
    t=time.time(); w,s,c,m,fx,wv=getattr(SH,i)(.5,1.5,3,42); w.draw(s,c,1920,1080,1,m,fx,wv); t1=time.time(); w.draw(s,c,1920,1080,1,m,fx,wv); print(i,'%.1f %.1f'%(t1-t,time.time()-t1),'rss %.2f'%(int(open('/proc/self/statm').read().split()[1])*4096/1e9),'top %.2f'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6),flush=True)
