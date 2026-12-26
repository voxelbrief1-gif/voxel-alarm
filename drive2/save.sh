#!/usr/bin/env bash
# save.sh <folder> <BUILDS/...>  small files (under 9.5 MB, what the Drive connector can open) -> vbsafe:, big ones -> vbpool:
set -euo pipefail
rclone copy "$1" "vbsafe:$2" -q --transfers 6 --max-size 9500k
rclone copy "$1" "vbpool:$2" -q --transfers 6 --min-size 9500k
echo "VB: saved"
