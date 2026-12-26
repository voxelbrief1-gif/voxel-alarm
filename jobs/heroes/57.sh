R=$PWD; mkdir -p ../s/dl_v5; cd ../s/dl_v5
LOCAL=../w_long_v5/out bash $R/px/deliver.sh "PX_HEROES_long>PX_L_Every_GTA_Hero>thumb_A.jpg>95;PX_Part1>PX_Part1_GTA_Heroes>part1.jpg>95;PX_Part2>PX_Part2_GTA_Heroes>part2.jpg>95;PX_Part3>PX_Part3_GTA_Heroes>part3.jpg>95"
D=vb2drive:BUILDS/PX_FINAL_2026-12-27
for x in thumb_A:PX_L_thumb_A thumb_B:PX_L_thumb_B thumb_C:PX_L_thumb_C part1:PX_Part1_cover part2:PX_Part2_cover part3:PX_Part3_cover short:PX_Short_BOAT_cover; do rclone copyto "c/${x%%:*}.jpg" "$D/${x##*:}.jpg" -q; done
