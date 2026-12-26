cd ../s; rclone copy "vb2drive:BUILDS/PX_$JOB/fb" c -q --transfers 8; ls c | wc -l; cd $GITHUB_WORKSPACE; bash px/wr.sh long_v1.json board
