#!/usr/bin/env bash
# switch.sh [vb3drive]  -> run in the repo root of a build's branch: NEW pieces of this build go to that Drive from the next run on.
# Changes only the build's own working folders (BUILDS/PX_$JOB, BUILDS/VB_build). Finished videos (PX_FINAL_...) stay on vb2drive.
# Only for a build that has no pieces on vb2drive yet. Edits files, commits nothing, touches no Drive.
set -euo pipefail
TO="${1:-vb3drive}"; [[ "$TO" =~ ^vb[3-9]drive$ ]] || { echo "STOP: vb3drive..vb9drive expected"; exit 1; }
RE='vb2drive:BUILDS/(PX_\$JOB|PX_\{os|VB_build)'
mapfile -t F < <(git grep -lE "$RE" -- .github px vb3d voice vs vbdaily 2>/dev/null || true)
[ "${#F[@]}" -gt 0 ] || { echo "nothing to switch"; exit 0; }
sed -i -E "s#$RE#$TO:BUILDS/\1#g" "${F[@]}"
printf 'switched to %s: %s\n' "$TO" "${F[*]}"
