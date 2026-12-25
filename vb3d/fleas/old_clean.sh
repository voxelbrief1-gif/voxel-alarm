#!/bin/bash
# old_clean.sh : removes this build's four finished job folders (frames, previews, split parts) from vb2drive. Final video, kits and code are not in them.
set -eo pipefail
bash px/drive.sh; bash drive2/setup.sh
n(){ rclone lsf -R --files-only "$1" | wc -l; }
# the delivered final must be there and be the same file as the one in the job folder
a=$(rclone md5sum "vb2drive:BUILDS/PX_FINAL_2026-12-26/PX_Short_Silksong_Kitchen.mp4" | cut -c1-32); b=$(rclone md5sum "vb2drive:BUILDS/PX_build/2026-12-25_kitchen_full_hq1/PX_Short_Silksong_Kitchen.mp4" | cut -c1-32)
echo "final $a job $b"; [ ${#a} = 32 ] && [ "$a" = "$b" ] || { echo "final differs, nothing removed"; exit 1; }
# same file counts as in the list of 23:50 UTC, else somebody added something
[ "$(n vb2drive:BUILDS/PX_build/2026-12-25_kitchen_full_hq1)" = 42 ] && [ "$(n vb2drive:BUILDS/PX_build/2026-12-25_kitchen_sample)" = 18 ] && [ "$(n vb2drive:BUILDS/PX_build/2026-12-25_kitchen_full_ani1)" = 22 ] && [ "$(n vb2drive:BUILDS/PX_build/2026-12-25_kitchen_ani2)" = 14 ] || { echo "counts changed, nothing removed"; exit 1; }
echo "== names"; rclone lsf -R --files-only --format sp vb2drive:BUILDS/PX_build --include "/2026-12-25_kitchen_full_hq1/**" --include "/2026-12-25_kitchen_sample/**" --include "/2026-12-25_kitchen_full_ani1/**" --include "/2026-12-25_kitchen_ani2/**"
echo "== before"; rclone about vb2drive: | grep -E "Used|Free"
rclone purge "vb2drive:BUILDS/PX_build/2026-12-25_kitchen_full_hq1" --drive-use-trash=false
rclone purge "vb2drive:BUILDS/PX_build/2026-12-25_kitchen_sample" --drive-use-trash=false
rclone purge "vb2drive:BUILDS/PX_build/2026-12-25_kitchen_full_ani1" --drive-use-trash=false
rclone purge "vb2drive:BUILDS/PX_build/2026-12-25_kitchen_ani2" --drive-use-trash=false
sleep 20; echo "== after"; rclone about vb2drive: | grep -E "Used|Free"; rclone lsf vb2drive:BUILDS/PX_build
echo "== kept"; rclone lsl vb2drive:BUILDS/PX_FINAL_2026-12-26 --include "PX_Short_Silksong_Kitchen*"
