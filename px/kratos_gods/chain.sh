while pgrep -f "run.sh tl_est2.json raw" >/dev/null; do sleep 3; done
mkdir -p raw_old; for s in $(cat redo.txt) p06a p13b; do mv raw/$s.mp4 raw_old/ 2>/dev/null; done
MARG=1.0 bash run.sh tl_final.json raw 4
bash run.sh tl_short.json raws 4
echo CHAIN DONE >> render_raw.log
