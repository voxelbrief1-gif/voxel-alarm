#!/bin/bash
# render2.sh <module er|fo> <scale> <spp> <A-B> [prefix] ; shard P of N -> Actions cache of this repo only (nothing on Drive, nothing public); $K = main or fix. Public CC0 assets only, no game art.
set -eo pipefail
M=$1; Q=$2; SPP=$3; O=${4%%-*}; F=$(( ${4##*-}-O+1 )); PRE=$5; mkdir -p w
(sudo apt-get -qq update; sudo apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1) >/dev/null 2>&1 &
(python3 -m pip -q install bpy==5.3.1 pillow 2>&1 | tail -1) &
(git clone -q --depth 1 -b px-fleas-assets "https://github.com/${GITHUB_REPOSITORY}" w/a) &
wait
cp vb3d/kitchen/src/*.py vb3d/kitchen/fonts/*.ttf w/; A=$(( O+P*F/N )); B=$(( O+(P+1)*F/N-1 )); cd w; echo "frames $A-$B"
timeout 5700 python3 rk2.py $M out $Q $SPP $A-$B 2>&1 | grep -E '^F|Err|line' | tail -3 || true
cd out; n=$(ls *.png | wc -l); [ $n = $((B-A+1)) ] || echo "missing frames: $n"
D=../../kc/${K}_$(printf %02d $P); mkdir -p $D; cp *.png $D/; ls $D | wc -l; du -sh $D
