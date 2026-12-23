#!/bin/zsh
# Run from A, with no argument to regenerate the receipts or "audit" to replay.
set -eu
sources=(contacts uniform independent lattice category release records figure)
tags=(check_contact uniform independent tori category release coverage figure)
suffix=""
hashes=results/phys17_outputs.sha256
if (( $# )); then
    [[ $# == 1 && "$1" == "audit" ]] || { printf 'Use no argument or audit.\n'; exit 2; }
    suffix="_replay"
    shasum -a 256 -c "$hashes"
fi
outputs=()
for ((i=1;i<=$#sources;i++)); do
    tag=$tags[$i]
    /bin/zsh scripts/phys17_job.zsh "$sources[$i]" "$tag$suffix"
    outputs+=("results/phys17_$tag.log")
    if [[ -n "$suffix" ]]; then
        cmp "results/phys17_$tag.log" "results/phys17_$tag$suffix.log"
    fi
done
outputs+=(results/phys17_contact.json results/phys17_paths.svg results/phys17_paths.png)
if [[ -z "$suffix" ]]; then
    shasum -a 256 "${outputs[@]}" > "$hashes"
fi
shasum -a 256 -c "$hashes"
