while pgrep -f "bash chain.sh" >/dev/null; do sleep 3; done
for s in p01a p03c p08a p25c p28b p27b p18b; do mv raw/$s.mp4 raw_old/ 2>/dev/null; done
MARG=1.0 bash run.sh tl_final.json raw 4
echo CHAIN2 DONE >> render_raw.log
