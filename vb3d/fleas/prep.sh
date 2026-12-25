#!/bin/bash
# make the job folders once, before parallel shards (parallel mkdir makes twin folders on Drive)
set -e
bash px/drive.sh; bash drive2/setup.sh; rclone mkdir "vb2drive:BUILDS/PX_build/$JOB/frames"; rclone lsf "vb2drive:BUILDS/PX_build/$JOB"; echo PREP OK
