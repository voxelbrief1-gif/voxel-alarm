(bash out.sh p1 > out_p1.log 2>&1; Q=20 bash out.sh p3 > out_p3.log 2>&1) &
(bash out.sh p2 > out_p2.log 2>&1; bash out.sh ig > out_ig.log 2>&1) &
wait; echo done > enc.done
