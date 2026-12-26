R=$PWD; cd ../s; mkdir -p vs; rclone copyto "gd:PX_build/$JOB/covers_final.zip" vs/c.zip -q; unzip -qoj vs/c.zip -d vs
REFS=ZK4QzsZSods,B-qxxhJmr4M timeout 1300 python3 $R/px/viewer_score.py w_short_v4/out/PX_Short_BOAT.mp4 "The Map on This GTA 6 Boat Isn't From GTA 6" vs/short.jpg vs/vs_short.json
timeout 600 python3 $R/px/viewer_score.py w_long_v3/out/PX_HEROES_long.mp4 "Everyone Said Niko Was Dead. Then GTA 6 Opened a Door." vs/thumb_A.jpg vs/vs_long.json
rclone copy vs "gd:PX_build/$JOB/w" --include "vs_*.json" -q
