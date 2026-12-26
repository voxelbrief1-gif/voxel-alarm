#!/usr/bin/env bash
# Saves one small file on vb2drive, reads it back, deletes only that file (and its folder, only if empty).
set -euo pipefail
N="drive_test_${GITHUB_RUN_ID:-local}.txt"; P="${1:-vb2drive}:VB_drive_test"
S="VoxelBrief drive test ${GITHUB_RUN_ID:-local}"
printf '%s' "$S" > "/tmp/$N"
rclone copyto "/tmp/$N" "$P/$N" -q && echo "VB: test file saved"
B="$(rclone cat "$P/$N")"; [ "$B" = "$S" ] && echo "VB: test file read back, same text" || { echo "VB STOP: read back differs"; exit 1; }
rclone deletefile "$P/$N" --drive-use-trash=false -q && rclone rmdir "$P" -q
[ -z "$(rclone lsf "$P" 2>/dev/null || true)" ] && echo "VB: test file deleted"
