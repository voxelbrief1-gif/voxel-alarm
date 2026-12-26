R=$PWD; cd ../s; mkdir -p vs; [ -f vs/short.jpg ] || { rclone copyto "gd:PX_build/$JOB/covers_final.zip" vs/c.zip -q; unzip -qoj vs/c.zip -d vs; }
REFS=ZK4QzsZSods,B-qxxhJmr4M timeout 900 python3 $R/px/viewer_score.py w_short_v5/out/PX_Short_BOAT.mp4 "The Map on This GTA 6 Boat Isn't From GTA 6" vs/short.jpg vs/vs_short5.json
rclone copy vs "gd:PX_build/$JOB/w" --include "vs_*.json" -q
