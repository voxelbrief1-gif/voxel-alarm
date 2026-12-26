R=$PWD; cd ../s; mkdir -p vs; [ -f vs/thumb_A.jpg ] || { rclone copyto "gd:PX_build/$JOB/covers_final.zip" vs/c.zip -q; unzip -qoj vs/c.zip -d vs; }; ls vs
timeout 1200 python3 $R/px/viewer_score.py dl_v7/out/PX_L_Every_GTA_Hero.mp4 "Everyone Said Niko Was Dead. So Who Is This in GTA 6?" vs/thumb_A.jpg vs/vs_long7.json
rclone copy vs "gd:PX_build/$JOB/w" --include "vs_*.json" -q
