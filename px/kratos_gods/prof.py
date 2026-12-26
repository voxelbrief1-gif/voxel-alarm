import cProfile,pstats,shots as SH,cv2,sys; cv2.setNumThreads(2)
i=sys.argv[1]; w,s,c,m,fx,wv=getattr(SH,i)(.5,1.8,3.6,41.8); w.draw(s,c,1920,1080,1,m,fx,wv)
w,s,c,m,fx,wv=getattr(SH,i)(.52,1.87,3.6,41.87); p=cProfile.Profile(); p.enable(); w.draw(s,c,1920,1080,1,m,fx,wv); p.disable(); pstats.Stats(p).sort_stats('tottime').print_stats(14)
