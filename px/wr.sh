# render one spec on a warm worker: bash px/wr.sh SPEC [board]   (clips already in ../s/c are used, the rest comes from Drive)
SPEC=$1; H=PX_build/$JOB; R=$GITHUB_WORKSPACE; K=${SPEC%.json}; cd ../s 2>/dev/null || { mkdir -p ../s; cd ../s; }; S=$PWD; mkdir -p c; W=$S/w_$K; rm -rf "$S/w_$K"; mkdir -p $W/src
rclone copyto "gd:$H/$SPEC" $W/spec.json -q || exit 1; python3 -c "import cv2" 2>/dev/null || pip -q install "numpy<2.3" opencv-python-headless pillow soundfile faster-whisper
python3 - $W $S/c <<'PY'
import json, os, sys, subprocess as sp, zipfile
W, C = sys.argv[1:]; s = json.load(open(W + '/spec.json'))
def get(p, to): sp.run(['rclone', 'copyto', ('vb2drive:BUILDS/' + p[3:]) if p.startswith('vb:') else 'gd:' + p, to, '-q', '--timeout', '60s'], check=True, timeout=400)
for n, p in s['files'].items():
    if n.endswith('.mp4'):
        if not os.path.exists(f'{C}/{n}'): get(p, f'{C}/{n}')
        os.symlink(f'{C}/{n}', f'{W}/src/{n}')
    else: get(p, f'{W}/src/{n}')
for n in os.listdir(C):
    if n.startswith('fb_'): os.symlink(f'{C}/{n}', f'{W}/src/{n}')   # own drawn scenes
for z in s.get('zips', []): get(z, W + '/z.zip'); zipfile.ZipFile(W + '/z.zip').extractall(W + '/src')
def mus(m, to):
    g = 'gd:PX_build/music/' + m + '.mp3'
    if sp.run(['rclone', 'copyto', g, to, '-q']).returncode or not os.path.exists(to):
        sp.run(['curl', '-sfL', '-m', '90', '--retry', '3', '-A', 'Mozilla/5.0', '-o', to, 'https://incompetech.com/music/royalty-free/mp3-royaltyfree/' + m.replace(' ', '%20') + '.mp3'], check=True); sp.run(['rclone', 'copyto', to, g, '-q'])
for k, q in enumerate(s.get('music_parts', [])): mus(q['name'], f'{W}/music_{k}.mp3')
if s.get('music'): mus(s['music'], W + '/music.mp3')
print('got', len(s['files']))
PY
L="vb2drive:BUILDS/PX_$JOB/look_$K"
[ "$2" = board ] && { python3 $R/px/cine.py board $W; rclone copy $W/out $L --include "board_*.jpg" --include timing.json -q; exit; }
date -u +%T; python3 $R/px/cine.py render $W || exit 1; date -u +%T; f=$(ls $W/out/PX_*.mp4 | head -1); cp "$f" $S/
rclone copy $W/out "vb3drive:BUILDS/PX_$JOB/out" --include "*.mp4" --include "*.srt" --include "*.wav" --include timing.json -q && echo uploaded; rclone lsl "vb3drive:BUILDS/PX_$JOB/out" | head
ffmpeg -hide_banner -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|LRA|Peak):"
ffmpeg -hide_banner -i "$f" -vf 'blackdetect=d=0.15:pix_th=0.06,freezedetect=n=0.001:d=1.6' -an -f null - 2>&1 | grep -E "black_start|freeze_" | head -30
mkdir -p pv_$K; rm -f pv_$K/*; ffmpeg -v error -y -i "$f" -vf "scale=-2:$([ "$(ffprobe -v error -select_streams v -show_entries stream=height -of csv=p=0 "$f")" -gt 1200 ] && echo 854 || echo 540)" -c:v libx264 -preset veryfast -crf 29 -c:a aac -b:a 80k -ac 1 pv_$K/pv.mp4
split -b 9000000 -d -a 1 pv_$K/pv.mp4 pv_$K/pv_; rm pv_$K/pv.mp4; for x in pv_$K/pv_?; do mv $x $x.bin; done; cp $W/out/timing.json $W/out/*.srt pv_$K/ 2>/dev/null; for a in vo mix; do ffmpeg -v error -y -i $W/out/$a.wav -ac 1 -b:a 128k pv_$K/$a.mp3; done
rclone copy pv_$K $L -q; ls -l pv_$K | awk '{print $5,$9}'; python3 $R/px/qc_speech.py $W "$f" > /dev/null 2>&1; rclone copy $W/out/qc_transcript.txt $L -q; echo done
