# cuts a finished 1080p30 long into parts from a cut list; lays a cover shot, a part tag and an end tag; 2-pass under 96 MB
import json,subprocess,os
C=json.load(open('k/cut.json')); FPS=30; r=lambda t:round(t*FPS)
def sh(c): print('+',c[:110]); subprocess.run(c,shell=True,check=True)
ONLY=os.environ.get('ONLY','')
for n,p in C.items():
    if ONLY and n!=ONLY: continue
    T=r(p['T']); L=[]; V=[]; acc=0
    for i,(a,b) in enumerate(p['seg']):
        # frame-exact lengths taken from the running total, so the picture never drifts from the sound
        s=p['joins'][i]; e=p['joins'][i+1] if i+1<len(p['joins']) else p['T']; m=r(e)-r(s); f0=r(a)
        # first and last frame of a piece can belong to the skipped neighbour shot: drop them, hold the next one instead
        x=1 if f0>0 else 0; L.append(f"[0:v]trim=start_frame={f0+x}:end_frame={f0+m-1},setpts=PTS-STARTPTS,tpad=start={x}:stop=1:start_mode=clone:stop_mode=clone[s{i}]"); V.append(f'[s{i}]'); acc+=m
    c0,c1=r(p['cover'][0]),r(p['cover'][1]); d=c1-c0
    L.append(''.join(V)+f"concat=n={len(V)}:v=1:a=0,fps={FPS},format=yuv420p[b]")
    L.append(f"[1:v]scale=3840:-2,zoompan=z='1+0.045*on/{d}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={d}:s=1920x1080:fps={FPS},setpts=PTS+{c0}/{FPS}/TB,format=yuv420p[c]")
    L.append(f"[b][c]overlay=eof_action=pass:enable='between(n,{c0},{c1-1})'[v1]")
    L.append(f"[2:v]format=rgba,fade=t=in:st=0.15:d=0.25:alpha=1,fade=t=out:st=3.4:d=0.3:alpha=1[t]"); L.append(f"[v1][t]overlay=enable='lt(t,3.8)'[v2]")
    es=p['T']-2.3; L.append(f"[3:v]format=rgba,fade=t=in:st={es:.3f}:d=0.25:alpha=1[e]"); L.append(f"[v2][e]overlay=enable='gte(t,{es:.3f})',format=yuv420p[v]")
    fg=';'.join(L); D=p['T']+1
    inp=f"-i k/src.mp4 -loop 1 -framerate {FPS} -t 0.03 -i k/cover_{n}.jpg -loop 1 -framerate {FPS} -t 4 -i k/tag_{n}.png -loop 1 -framerate {FPS} -t {D:.2f} -i k/end_{n}.png"
    sh(f'ffmpeg -nostdin -v error -y {inp} -filter_complex "{fg}" -map "[v]" -frames:v {T} -c:v libx264 -crf 12 -preset veryfast k/m{n}.mp4')
    K=min(4600,int(95e6*8/p['T']/1000)-200); x=f"-c:v libx264 -preset slower -profile:v high -pix_fmt yuv420p -b:v {K}k -maxrate {K*3}k -bufsize {K*4}k -g 60 -x264-params aq-mode=3"
    sh(f'ffmpeg -nostdin -v error -y -i k/m{n}.mp4 {x} -pass 1 -passlogfile k/p{n} -an -f mp4 /dev/null')
    sh(f'ffmpeg -nostdin -v error -y -i k/m{n}.mp4 -i k/mix{n}.m4a {x} -pass 2 -passlogfile k/p{n} -map 0:v -map 1:a -c:a copy -movflags +faststart -shortest out/PS5_Liquid_Metal_Part{n}.mp4')
    f=f'out/PS5_Liquid_Metal_Part{n}.mp4'; print('VB:',f,os.path.getsize(f),subprocess.run(f'ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,nb_frames -of csv=p=0 {f}',shell=True,capture_output=True,text=True).stdout.replace(chr(10),' '))
    sh(f'ffmpeg -nostdin -v error -y -i {f} -vf scale=640:-2 -c:v libx264 -crf 31 -preset medium -c:a aac -b:a 56k out/small{n}.mp4')
    sh(f'ffmpeg -nostdin -v error -y -ss {(c0+6)/FPS:.3f} -i {f} -frames:v 1 -q:v 2 out/coverframe{n}.jpg')
