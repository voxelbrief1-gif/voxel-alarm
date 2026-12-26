while ! [ -f enc.done ]; do sleep 3; done; Q=20 bash out.sh p1 > out_p1.log 2>&1; echo d > enc3.done
