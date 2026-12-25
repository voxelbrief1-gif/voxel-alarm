#!/bin/bash
# render.sh <scale> <spp> <A-B> [prefix] ; shard P of N -> private Drive only. Public CC assets only, no game art.
set -eo pipefail
Q=$1; SPP=$2; O=${3%%-*}; F=$(( ${3##*-}-O+1 )); PRE=$4; mkdir -p w/con
(sudo apt-get -qq update; sudo apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1) >/dev/null 2>&1 &
(python3 -m pip -q install bpy==5.3.1 pillow 2>&1 | tail -1) &
(git clone -q --depth 1 -b px-fleas-assets "https://github.com/${GITHUB_REPOSITORY}" w/a) &
(curl -sfL --retry 6 --retry-all-errors --retry-delay 5 https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb -o w/con/CarConcept.glb) &
bash px/drive.sh; bash drive2/setup.sh; wait
cp vb3d/kitchen/src/*.py vb3d/kitchen/fonts/bc8.ttf w/; A=$(( O+P*F/N )); B=$(( O+(P+1)*F/N-1 )); cd w; echo "frames $A-$B"
timeout 3300 python3 rk.py out $Q $SPP $A-$B 2>&1 | grep -E '^F|Err|line' | tail -3 || true
cd out; n=$(ls *.png | wc -l); [ $n = $((B-A+1)) ] || echo "missing frames: $n"
tar cf ../$PRE$(printf %03d $P).tar *.png; cd ..; rclone copy $PRE$(printf %03d $P).tar "vb2drive:BUILDS/PX_build/$JOB/frames/" --ignore-times -q && echo SAVED $n
