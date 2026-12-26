#!/bin/bash
# render.sh <kit files comma list> <scene> <scale> <spp> <frames total> ; shard P of N, contiguous chunk -> private Drive only
set -eo pipefail
KITS=$1; PRE_=$6; SC=$2; Q=$3; SPP=$4; F=$5; mkdir -p w; 
(sudo apt-get -qq update; sudo apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1 ffmpeg) >/dev/null 2>&1 &
(python3 -m pip -q install bpy==5.3.1 pillow 2>&1 | tail -1) &
(git clone -q --depth 1 -b px-fleas-assets "https://github.com/${GITHUB_REPOSITORY}" w/a) &
bash px/drive.sh; bash drive2/setup.sh
for k in ${KITS//,/ }; do rclone copy "gdsafe:PX_build/$k" kit/ -q; tar xzf kit/$k -C w; done
wait
cp vb3d/fleas/src/*.py w/; RUN=run.py; [ $SC = full ] && RUN=run_full.py
O=0; PRE=''; case "$F" in *-*) O=${F%%-*}; F=$(( ${F##*-}-O+1 )); PRE=${PRE_:-z};; esac   # a range A-B = a later fix, wins over the first tars
A=$(( O+P*F/N )); B=$(( O+(P+1)*F/N-1 )); cd w; echo "frames $A-$B"
timeout 3300 python3 $RUN $SC out $Q $SPP $A-$B | tail -2 || true
cd out; n=$(ls *.png | wc -l); [ $n = $((B-A+1)) ] || { echo "missing frames: $n"; }
tar cf ../$PRE$(printf %03d $P).tar *.png; cd ..; rclone copy $PRE$(printf %03d $P).tar "vbsafe:BUILDS/PX_build/$JOB/frames/"  --ignore-times -q && echo SAVED $n
