bash px/wr.sh long_v1.json; cd ../s; python3 $GITHUB_WORKSPACE/px/cutparts.py w_long_v1 PX_HEROES_long.mp4; ls -l w_long_v1/out | awk '{print $5,$9}'
