# bash run.sh tl.json outdir n : n separate workers, each restarts if it is killed
rm -rf $2/.p* $2/.s* $2/tmp_*; mkdir -p $2; export NUMBA_NUM_THREADS=1
for i in $(seq $3); do (while ! nice -n 5 python3 render.py $1 $2 >> render_$2.log 2>&1; do sleep 2; done; echo "worker done" >> render_$2.log) & sleep 6; done; wait
