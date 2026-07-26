#!/bin/sh
# Resolve a sysimage matching both the current Manifest and machine-local
# runtime identity -- echoes its path, or nothing. Julia package sysimages may
# embed the depot and Julia installation paths, so a copied image without a
# matching runtime fingerprint is deliberately ignored after migration.
# Usage: JULIA_SYSIMAGE=$(sh latest_sysimage.sh <project_dir> <sysimage_dir>)
# The hash-in-filename discipline rejects changed package environments; the
# sidecar rejects a changed depot, Julia executable/version, OS, or architecture.
PROJ="$1"; DIR="$2"
[ -f "$PROJ/Manifest.toml" ] || exit 0
MH=$(shasum -a 256 "$PROJ/Manifest.toml" | cut -c1-12)
CAND="$DIR/sysimage_$MH.so"
SIDE="$CAND.runtime-sha256"
[ -f "$CAND" ] && [ -f "$SIDE" ] || exit 0
JULIA="${JULIA_BIN:-julia}"
FP=$("$JULIA" --startup-file=no --history-file=no \
    "$PROJ/sysimage_runtime_fingerprint.jl" "$PROJ/Manifest.toml" 2>/dev/null) ||
    exit 0
RECORDED=$(tr -d '[:space:]' < "$SIDE")
[ -n "$FP" ] && [ "$RECORDED" = "$FP" ] && echo "$CAND"
