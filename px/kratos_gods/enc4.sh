(for p in p3 p2 p1; do Q=19 bash out.sh $p > out_$p.log 2>&1; done) &
bash out.sh ig > out_ig.log 2>&1 &
wait; echo d > enc.done
