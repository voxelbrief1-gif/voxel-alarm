R=$PWD; bash px/long.sh long_v8; mkdir -p ../s/dl_v8; cd ../s/dl_v8
LOCAL=../w_long_v8/out bash $R/px/deliver.sh "zip=covers_wide.zip;PX_Part3>PX_Part3_GTA_Heroes>wide3.jpg>95"
