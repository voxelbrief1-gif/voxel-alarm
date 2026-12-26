#!/bin/bash
# judge2.sh <folder in BUILDS> <PX_build folder that holds out/tx_L.json, tx_S.json>
bash drive2/setup.sh; mkdir -p f t o; rclone copy "vb2drive:BUILDS/$1" f --include "VB_Long*.mp4" --include "VB_Short*.mp4" -q; for n in L S; do x=$(rclone lsf -R --files-only --format tp "gdsafe:PX_build/$2" 2>/dev/null | grep "tx_$n.json" | sort | tail -1 | cut -d";" -f2); echo "$n $x"; rclone copyto "gdsafe:PX_build/$2/$x" t/tx_$n.json -q; done; ls f t | wc -l
for k in "S Short" "L Long"; do set -- $k "$2"; echo "=== second opinion $1"; python3 voice/view_judge2.py "$(ls f/VB_$2*.mp4 | head -1)" t/tx_$1.json o/marks2_$1.json 2; rclone copy o "gdsafe:PX_build/$3/marks2" -q; done
