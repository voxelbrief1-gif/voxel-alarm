R=$PWD; bash px/long.sh long_v7; mkdir -p ../s/dl_v7; cd ../s/dl_v7
LOCAL=../w_long_v7/out bash $R/px/deliver.sh "zip=covers_wide.zip;PX_HEROES_long>PX_L_Every_GTA_Hero>wide_long.jpg>95;PX_Part1>PX_Part1_GTA_Heroes>wide1.jpg>95;PX_Part2>PX_Part2_GTA_Heroes>wide2.jpg>95"
