cd ../s; python3 $GITHUB_WORKSPACE/px/draw/files.py fb photos kca,khi,kns,rowd,rowq; cp fb/*.mp4 c/; rclone copy fb "vb2drive:BUILDS/PX_$JOB/fb" -q; ls fb | wc -l; cd $GITHUB_WORKSPACE
bash px/wr.sh long_v2.json; cd ../s; python3 $GITHUB_WORKSPACE/px/cutparts.py w_long_v2 PX_HEROES_long.mp4; cd $GITHUB_WORKSPACE; bash px/vc.sh long_v2 "vo mix"
