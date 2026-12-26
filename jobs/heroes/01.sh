# reads -> one read each; small copies + what is said in the clips; clips over to the build Drive
H=PX_build/$JOB; C=px_heroes_1227; mkdir -p ../s; cd ../s; P=$GITHUB_WORKSPACE/px
rclone copy "gd:$H/reads" r -q --transfers 12
for k in p s; do mkdir -p r$k; cp r/L__$k* r$k/; python3 $P/assemble.py r$k read_$k $([ $k = p ] && echo 0.7 || echo 0.45) - 2.6 0.55; done
ffmpeg -v error -y -i read_p.wav -b:a 64k read_p.mp3; ffmpeg -v error -y -i read_s.wav -b:a 96k read_s.mp3; rclone copy . "gd:$H" --include "read_*.{wav,json,mp3}" --max-depth 1 -q
rclone copy "gd:$C" c -q --transfers 8 --include '*.mp4'; ls -l c | awk '{print $5,$9}'
rclone copy c "vb2drive:BUILDS/PX_clips/$C" -q --transfers 6; rclone check "gd:$C" "vb2drive:BUILDS/PX_clips/$C" --include '*.mp4' 2>&1 | tail -3; rclone about vb2drive: | grep -i free
mkdir -p p; ls c | xargs -P 4 -I{} ffmpeg -v error -y -i c/{} -vf "scale=-2:432,fps=30" -c:v libx264 -preset veryfast -crf 31 -g 15 -c:a aac -b:a 56k -ac 1 -ar 24000 p/{}
cd p; i=1; z=0; for f in *.mp4; do n=$(stat -c %s "./$f"); [ $z -gt 0 ] && [ $((z+n)) -gt 9300000 ] && { i=$((i+1)); z=0; }; z=$((z+n)); zip -q -0 "../px_$i.zip" "./$f"; done; cd ..
for z in px_*.zip; do [ $(stat -c %s $z) -gt 9500000 ] && { split -b 9000000 -d -a 1 $z ${z%.zip}_part; for x in ${z%.zip}_part?; do mv $x $x.bin; done; rm $z; }; done
rclone copy . "vb2drive:BUILDS/PX_$JOB/look" --include "px_*" --max-depth 1 -q; ls -l px_* | awk '{print $5,$9}'
for f in c/*.mp4; do python3 - "$f" <<'PY'
import sys, subprocess as sp, re
r = sp.run(['ffmpeg','-nostdin','-hide_banner','-i',sys.argv[1],'-vf',"scale=320:-2,select='gt(scene,0.22)',showinfo",'-an','-f','null','-'],capture_output=True,text=True).stderr
print('CUTS', sys.argv[1][2:], *re.findall(r'pts_time:([0-9.]+)', r))
PY
done
python3 $P/hear.py c
