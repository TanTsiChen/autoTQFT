#!/bin/sh
set -eu
sh scripts/r10_job.sh c138_terms c138_terms
sh scripts/r10_job.sh c138_read c138_read
sh scripts/r10_job.sh c138_hole c138_hole
sh scripts/r10_job.sh c138_symmetry c138_symmetry
sh scripts/r10_job.sh c138_gap c138_gap
sh scripts/r10_job.sh c138_open c138_open
sh scripts/r10_job.sh c138_bound_read c138_bound_read
sh scripts/r10_job.sh c152_stability c152_stability
sh scripts/r10_job.sh c150_witness c150_witness
sh scripts/r10_job.sh c138_figure c138_figure
/usr/bin/time -l rsvg-convert results/r10/c138_edge.svg -o results/r10/c138_edge.png 2>results/r10/c138_render.time || grep -q 'sysctl kern.clockrate' results/r10/c138_render.time
sh scripts/r10_job.sh c138_nfr c138_nfr
sh scripts/r10_job.sh r10_audit r10_audit
