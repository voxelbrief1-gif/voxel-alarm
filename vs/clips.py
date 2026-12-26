# contact sheets / cuts of licensed gameplay clips on the private Drive. log = names and sizes only
import subprocess as sp,sys,os,json,glob
R="vb2drive:BUILDS/"; D=R+"VB_build/2026-12-27_series_s"; mode=sys.argv[1]
def sh(*a): return sp.run(a,capture_output=True,text=True)
if mode=='find':
    print(sh('rclone','lsf','-R','--files-only','--include','*goback_1226/*.mp4',R).stdout[:6000])
if mode=='sheet':
    src=sys.argv[2]; sp.run(['rclone','copy',R+src,'c','--include','*.mp4','-q']); os.makedirs('out/sheets',exist_ok=True)
    for f in sorted(glob.glob('c/*.mp4')):
        n=os.path.basename(f)[:-4]; d=float(sh('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f).stdout or 0); q=sh('ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,avg_frame_rate','-of','csv=p=0',f).stdout.strip(); print(n,round(d,1),q)
        sp.run(['ffmpeg','-v','error','-y','-i',f,'-vf',f"fps=1/2,scale=240:-2,drawtext=text='%{{pts\\:hms}}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black:x=2:y=2,tile=8x9",'-frames:v','1','-q:v','5',f'out/sheets/{n}.jpg'])
    sp.run('cd out/sheets && zip -q ../sheets.zip *.jpg',shell=True); sp.run(['rclone','copy','out/sheets.zip',D,'-q'])
if mode=='cut':   # cuts.json: [[out,file,start,dur],..]
    src=sys.argv[2]; J=json.load(open('w/cuts.json')); os.makedirs('out/clips',exist_ok=True)
    for f in sorted({j[1] for j in J}): sp.run(['rclone','copyto',f'{R}{src}/{f}.mp4',f'c_{f}.mp4','-q'])
    for o,f,s,d in J: sp.run(['ffmpeg','-v','error','-y','-ss',str(s),'-t',str(d),'-i',f'c_{f}.mp4','-an','-vf','fps=30,scale=1920:1080:flags=lanczos','-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p',f'out/clips/{o}.mp4']); print(o,os.path.getsize(f'out/clips/{o}.mp4')//1000,'KB')
    # zips under 7 MB for the connector
    z=[];b=0;k=0
    for p in sorted(glob.glob('out/clips/*.mp4'),key=os.path.getsize):
        s=os.path.getsize(p)
        if z and b+s>7e6: sp.run(['zip','-q','-0','-j',f'out/clips_{k:02d}.zip',*z]); k+=1; z=[]; b=0
        z.append(p); b+=s
    if z: sp.run(['zip','-q','-0','-j',f'out/clips_{k:02d}.zip',*z])
    sp.run(['rclone','copy','out',D+'/clips','--include','*.zip','-q'])
if mode in('steam','steamcut'):   # official trailers of a game from its store page: sheets to choose from, then short silent cuts
    import urllib.request,re
    get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read(); os.makedirs('out/clips',exist_ok=True); os.makedirs('out/sheets',exist_ok=True); M={}
    for a in sys.argv[2].split(','):
        d=json.loads(get(f'https://store.steampowered.com/api/appdetails?appids={a}&l=english&cc=us'))[a]['data']; print(a,d['name'],len(d.get('movies',[])))
        for m in d.get('movies',[]): M[str(m['id'])]=((m.get('mp4') or {}).get('max') or m.get('hls_h264') or m.get('dash_h264'),m['name'],a)
    if mode=='steam':
        for k,(u,n,a) in list(M.items())[:24]:
            r=sp.run(['ffmpeg','-v','error','-y','-i',u,'-c','copy','-an',f's_{k}.mp4'],capture_output=True,text=True); q=sh('ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate:format=duration','-of','csv=p=0',f's_{k}.mp4').stdout.split(); print(a,k,n,q,r.stderr[:80])
            sp.run(['ffmpeg','-v','error','-y','-i',f's_{k}.mp4','-vf',f"fps=1,scale=240:-2,drawtext=text='%{{pts\\:hms}}':fontsize=18:fontcolor=yellow:box=1:boxcolor=black:x=2:y=2,tile=10x14",'-frames:v','1','-q:v','6',f'out/sheets/{a}_{k}.jpg'])
        sp.run('cd out/sheets && zip -q ../steam_sheets.zip *.jpg',shell=True); sp.run(['rclone','copy','out/steam_sheets.zip',D,'-q'])
    else:   # w/cuts.json: [[out,movie id,start,dur],..]
        for o,k,s,d in json.load(open('w/cuts.json')):
            if not os.path.exists(f's_{k}.mp4'): sp.run(['ffmpeg','-v','error','-y','-i',M[k][0],'-c','copy','-an',f's_{k}.mp4'])
            sp.run(['ffmpeg','-v','error','-y','-ss',str(s),'-t',str(d),'-i',f's_{k}.mp4','-an','-vf','fps=30,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080','-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p',f'out/clips/{o}.mp4'])
        sp.run('cd out/clips && zip -q -0 - *.mp4 | split -b 7000000 -d - ../steam_clips.zip.',shell=True); sp.run(['rclone','copy','out',D+'/clips','--include','steam_clips.zip.*','-q'])
