bash px/wr.sh short_v2.json
# case board, wall, door: drawn here, stay in ../s/c for the long
H=PX_build/$JOB; R=$GITHUB_WORKSPACE; cd ../s; rclone copyto "gd:$H/photos.zip" photos.zip -q; mkdir -p photos; unzip -qjo photos.zip -d photos; ls photos | wc -l
date -u +%T; python3 $R/px/draw/files.py fb photos; python3 $R/px/draw/cj.py fb; date -u +%T; cp fb/*.mp4 c/; ls -l fb | awk '{print $5,$9}'; rclone copy fb "vb2drive:BUILDS/PX_$JOB/fb" -q; for f in fb/*.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)"; done
