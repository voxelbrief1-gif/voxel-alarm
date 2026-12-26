#!/usr/bin/env bash
# Run once in the repo root of a build's branch. From the next run on every save picks a Drive with room by itself (see pool.sh).
# Old pieces stay where they are and are still found. Edits files only: commits nothing, touches no Drive. Safe to run twice.
set -euo pipefail
python3 -I "$(dirname "${BASH_SOURCE[0]}")/switch.py"
