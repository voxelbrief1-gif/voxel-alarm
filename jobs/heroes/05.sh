# the reads r00..r04 as one file
H=PX_build/$JOB; cd ../s; mkdir -p rr; cp rt/L__r* rr/; python3 $GITHUB_WORKSPACE/px/assemble.py rr read_r 0.7 - 2.7 0.55; ffmpeg -v error -y -i read_r.wav -b:a 96k read_r.mp3; rclone copy . "gd:$H" --include "read_r.*" --max-depth 1 -q; rclone copy rt "gd:$H/reads" -q; ls -l read_r* rr | awk '{print $5,$9}'
