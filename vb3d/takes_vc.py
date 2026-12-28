# voice check of the same line in every take. args: Drive folder id, then TAKE_LETTER:start_word:count ... numbers only in the log
import subprocess,sys,json,glob,os
sh=lambda c:subprocess.run(c,shell=True,check=True)
sh('pip -q install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu; pip -q install "transformers<5" praat-parselmouth soundfile scipy')
sh(f'mkdir -p tk ln; rclone copy gd: tk --drive-root-folder-id {sys.argv[1]} --include "*_??.wav" --include "*_??.json" -q')
for s in sys.argv[2:]:
    l,a,n=s.split(':'); a,n=int(a),int(n)
    for f in sorted(glob.glob(f'tk/{l}_*.json')):
        q=json.load(open(f)); w=q['words'] if isinstance(q,dict) else q
        if len(w)<a+n: print('SHORT',f); continue
        s0=max(0,w[a][1]-.05); e=w[a+n-1][2]+.12; sh(f'ffmpeg -v error -y -ss {s0} -to {e} -i {f[:-4]}wav -af atempo=1.07 ln/{os.path.basename(f)[:-5]}_{a:02d}.wav')
sh(f'cd .. && python -W ignore voice/voice_check.py w/ln --out rep.json --top 60')
