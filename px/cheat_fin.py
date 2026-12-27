# joins the long on one runner: finished shots (newest version wins) -> captions/cards -> sound -> final file, parts, preview, sheets; everything back to Drive, big files also in 9.4 MB pieces
import subprocess,os,sys,json,glob
from concurrent.futures import ThreadPoolExecutor as P
run=lambda c:subprocess.run(c,shell=True,check=True); B='/home/user/work/long'; J=f"gdsafe:PX_build/{os.environ['JOB']}"; PO=f"vbpool:BUILDS/PX_build/{os.environ['JOB']}"; FI='vbsafe:BUILDS/PX_FINAL_2026-12-31_game_cheated'
run('sudo mkdir -p /home/user/work && sudo chown -R $USER /home/user && cp -r long /home/user/work/ && pip -q install numpy opencv-python-headless pillow'); os.makedirs(B+'/r',exist_ok=True)
for k in ([] if sys.argv[2:3] in (['join'],['parts']) else sys.argv[1].split(',')): run(f'rclone copy {PO}/out_{k} {B}/r -q --transfers 16 --ignore-times')
S=json.load(open(B+'/shots.json')); bad=[]
def n(p): return int(subprocess.run(f'ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 {p}',shell=True,capture_output=True,text=True).stdout.strip() or 0)
for s in S:
    p=f'{B}/r/{s[0]}.mp4'; w=round(s[2]*30)-round(s[1]*30); g=n(p) if os.path.exists(p) else 0
    if g<w: bad.append((s[0],g,w))
print('shots',len(S),'short or missing',bad,flush=True)
if sys.argv[2:3] not in (['join'],['parts']) and [b for b in bad if b[2]-b[1]>2]: sys.exit('missing shots')
T=json.load(open(B+'/tl.json'))['T']; NF=round(T*30); K=8; e=[round(NF*i/K) for i in range(K+1)]
K=16; e=[round(NF*i/K) for i in range(K+1)]; M=sys.argv[2] if len(sys.argv)>2 else 'all'
if M not in ('join','parts'):
    me,NS=int(os.environ['SHARD']),int(os.environ['NSHARDS']); mine=[i for i in range(K) if i%NS==me]
    if len(sys.argv)>3: mine=[i for i in map(int,sys.argv[3].split(',')) if i%NS==me]
    with P(4) as p: list(p.map(lambda i:run(f'cd {B} && python3 comp_l.py part {i} {e[i]} {e[i+1]}'),mine))
    for i in mine: assert n(f'{B}/out_p{i:03d}.mp4')==e[i+1]-e[i],i
    run(f'mkdir -p co && cp {B}/out_p*.mp4 co/ && rclone copy co {PO}/comp --ignore-times --transfers 4 -q'); print('parts',mine,'saved'); sys.exit()
F=B+'/PX_Long_Game_Cheated.mp4'
if M=='parts': run(f'rclone copy {FI}/PX_Long_Game_Cheated.mp4 {B} -q')
else:
    run(f'rclone copy {PO}/comp {B} -q --transfers 8')
    open(B+'/l.txt','w').write(''.join(f"file 'out_p{i:03d}.mp4'\n" for i in range(K))); run(f'rclone copy {J} {B}/mx -q --include "mix.flac.*" && cat {B}/mx/mix.flac.? > {B}/mix.flac')
    F=B+'/PX_Long_Game_Cheated.mp4'; run(f'cd {B} && ffmpeg -v error -y -f concat -safe 0 -i l.txt -i mix.flac -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19.5 -maxrate 9M -bufsize 18M -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -t {T} {F}')
print('final',os.path.getsize(F)/1e6,'MB',n(F),'frames, wanted',NF,flush=True); os.makedirs('fo',exist_ok=True); run(f'mkdir -p fo/pc && cp {F} fo/ && rclone copy {F} {FI} -q'); q=open(B+'/parts_l.py').read(); import re; open(B+'/parts_l.py','w').write(re.sub(r':d=\.(\d)',r':d=0.\1',q))
for i in (1,2,3): run(f'cd {B} && python3 parts_l.py {i}')
run(f'cd {B} && for i in 0 1 2 3 4 5 6 7; do ffmpeg -v error -y -ss $((i*48)) -t 48 -i {F} -vf "fps=1,scale=384:216,tile=6x8" -frames:v 1 -q:v 3 sh_$i.jpg; done')
run(f'ffmpeg -v error -i {F} -vf "blackdetect=d=0.06:pix_th=0.06,freezedetect=n=0.0008:d=0.7" -an -f null - 2> {B}/x.txt; ffmpeg -i {F} -vf "blackdetect=d=0.06:pix_th=0.06,freezedetect=n=0.0008:d=0.7" -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_|I:|Peak:" > {B}/checks.txt; true')
for f in [F]+sorted(glob.glob(B+'/PX_Part_*.mp4')): b=os.path.basename(f); run(f'cp {f} fo/; mkdir -p fo/pc; split -b 9400000 -d -a 2 {f} fo/pc/{b}.')
RV='rv'; os.makedirs(RV,exist_ok=True); run(f'for i in 1 2 3; do ffmpeg -v error -y -i {B}/PX_Part_$i.mp4 -vf "fps=1/5,scale=480:270,tile=5x6" -frames:v 1 -q:v 3 rv/rp_$i.jpg & done; wait; cp {B}/sh_0.jpg {B}/sh_1.jpg rv/; for t in 4.9 6.1 54.5 56.9 0 374.3; do ffmpeg -v error -y -ss $t -i {F} -frames:v 1 -vf scale=1280:-1 rv/full_$t.jpg; done; for i in 1 2 3; do ffprobe -v error -show_entries format=duration,size -of csv=p=0 {B}/PX_Part_$i.mp4 >> rv/parts.txt; done; grep -E "black_start|freeze_|I:  |Peak:" {B}/checks.txt | tail -c 9000 > rv/checks_s.txt')
run(f'cp {B}/sh_*.jpg {B}/checks.txt fo/; ls -la fo fo/pc | tail -60; cd fo && sha256sum *.mp4 > sums.txt && cp sums.txt ../rv/ && cd .. && rclone copy rv {J}/rev2 -q && rclone copy fo {FI} --transfers 6 -q && rclone lsf -R {FI} | head -80')
