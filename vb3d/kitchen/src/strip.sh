#!/bin/bash
# strip.sh out.png img... : side by side at 500 px width each
o=$1; shift; n=$#; a=(); f=""; i=0; for x in "$@"; do a+=(-i $x); f+="[$i]scale=500:889[s$i];"; i=$((i+1)); done; l=$(for j in $(seq 0 $((n-1))); do echo -n "[s$j]"; done); ffmpeg -v error -y "${a[@]}" -filter_complex "$f${l}hstack=$n" $o
