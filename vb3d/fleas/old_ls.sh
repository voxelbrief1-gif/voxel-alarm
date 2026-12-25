#!/bin/bash
# old_ls.sh : read only. Lists this build's old job folders (vb2drive) with sizes, and where the kits and finals are.
set -e; which gawk >/dev/null || sudo apt-get -qq install -y gawk >/dev/null
bash px/drive.sh; bash drive2/setup.sh
rclone about vb2drive: | grep -iE "used|free|trash"
for d in 2026-12-25_kitchen_full_hq1 2026-12-25_kitchen_sample 2026-12-25_kitchen_full_ani1 2026-12-25_kitchen_ani2; do echo "== $d"; rclone lsf -R --files-only --format "sptT" "vb2drive:BUILDS/PX_build/$d" 2>&1 | gawk -F';' '{split($2,a,"/"); k=(a[2]!=""?a[1]"/ *."gensub(/.*\./,"",1,$2):$2); n[k]++; s[k]+=$1; t[k]=$3} END{for(k in n) printf "%-60s n=%d %.1f MB last %s\n",k,n[k],s[k]/1e6,t[k]}' | sort; done
echo "== finals"; rclone lsf -R --files-only --format "sp" "vb2drive:BUILDS/PX_FINAL_2026-12-26" || true
echo "== top"; rclone lsf --format "p" "vb2drive:BUILDS/PX_build"; echo "== kits gd"; rclone lsf --files-only --format "sp" "gd:PX_build" | grep -iE "kit|loop|flea" || true
