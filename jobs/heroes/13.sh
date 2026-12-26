R=$PWD; mkdir -p ../s/dlw/src; cd ../s/dlw; D=vb2drive:BUILDS/PX_FINAL_2026-12-27
for f in PX_L_Every_GTA_Hero PX_Part1_GTA_Heroes PX_Part2_GTA_Heroes PX_Part3_GTA_Heroes; do rclone copyto "$D/$f.mp4" src/$f.mp4 -q; done; ls -l src
LOCAL=src bash $R/px/deliver.sh "zip=covers_wide.zip;PX_L_Every_GTA_Hero>PX_L_Every_GTA_Hero>wide_long.jpg>95;PX_Part1_GTA_Heroes>PX_Part1_GTA_Heroes>wide1.jpg>95;PX_Part2_GTA_Heroes>PX_Part2_GTA_Heroes>wide2.jpg>95;PX_Part3_GTA_Heroes>PX_Part3_GTA_Heroes>wide3.jpg>95"
for x in wide_long:PX_L wide1:PX_Part1 wide2:PX_Part2 wide3:PX_Part3; do rclone copyto "c/${x%%:*}.jpg" "$D/${x##*:}_wide_cover.jpg" -q; done
