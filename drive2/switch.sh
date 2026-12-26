#!/usr/bin/env bash
# switch.sh [vb3drive]  -> run in the repo root of a build's branch: NEW pieces of this build go to that Drive from the next run on.
# Moves only the heavy pieces: rendered videos (BUILDS/PX_$JOB/out) and 3D render output (BUILDS/VB_build in vb_3d.yml).
# Finished videos (PX_FINAL_...), previews, boards and voice reads stay on vb2drive, where the Google Drive connector can see them.
# Only for a build that has no pieces on vb2drive yet. Edits files, commits nothing, touches no Drive.
set -euo pipefail
TO="${1:-vb3drive}"; [[ "$TO" =~ ^vb[3-9]drive$ ]] || { echo "STOP: vb3drive..vb9drive expected"; exit 1; }
F=(); for f in $(git ls-files .github/workflows/px_cine.yml .github/workflows/vb_3d.yml px/deliver.sh); do
  case "$f" in *vb_3d.yml) RE='vb2drive:BUILDS/(VB_build)';; *) RE='vb2drive:BUILDS/(PX_\$JOB/out)';; esac
  grep -vE 'board_\*' "$f" | grep -qE "$RE" || continue
  sed -i -E "/board_\*/! s#$RE#$TO:BUILDS/\1#g" "$f"; F+=("$f")
done
[ "${#F[@]}" -gt 0 ] || { echo "nothing to switch"; exit 0; }
printf 'switched to %s: %s\n' "$TO" "${F[*]}"
