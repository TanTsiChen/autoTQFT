#!/bin/sh
# Resolve the sysimage matching the CURRENT Manifest hash -- echoes its path, or nothing.
# Usage: JULIA_SYSIMAGE=$(sh latest_sysimage.sh <project_dir> <sysimage_dir>)
# The hash-in-filename discipline: a stale image never matches a changed environment.
PROJ="$1"; DIR="$2"
[ -f "$PROJ/Manifest.toml" ] || exit 0
MH=$(shasum -a 256 "$PROJ/Manifest.toml" | cut -c1-12)
CAND="$DIR/sysimage_$MH.so"
[ -f "$CAND" ] && echo "$CAND"
