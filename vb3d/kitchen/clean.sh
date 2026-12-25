#!/bin/bash
# clean.sh list | frames : look at this job's build folder on private Drive, or remove its own render pieces (frame tars, 6 MB transfer pieces) once the finals are there. Whole videos, marks and every other folder stay.
set -eo pipefail
[[ "$JOB" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}_[A-Za-z0-9_]+$ ]] || { echo "bad job name"; exit 1; }
bash px/drive.sh; bash drive2/setup.sh; X="vb2drive:BUILDS/PX_build/$JOB"
echo "== siblings"; rclone lsf --dirs-only vb2drive:BUILDS/PX_build/; rclone about vb2drive:
echo "== $JOB"; rclone lsl "$X"; rclone size "$X"
echo "== finals $2"; [ -n "$2" ] && rclone lsl "vb2drive:BUILDS/$2/"
[ "$1" = frames ] || exit 0
n=$(rclone lsf "vb2drive:BUILDS/$2/" --include "*.mp4" | wc -l); [ "$n" -ge 2 ] || { echo "finals missing, nothing removed"; exit 1; }
rclone delete "$X" --include "/frames/*.tar" --include "/*.mp4.[0-9][0-9]" --drive-use-trash=false -v 2>&1 | grep -c Deleted
echo "== left"; rclone lsl "$X"; rclone size "$X"; rclone about vb2drive:
