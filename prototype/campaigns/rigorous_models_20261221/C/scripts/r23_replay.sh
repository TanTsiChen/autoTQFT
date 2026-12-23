#!/bin/sh
# Serial offline replay, from C. Searches and paper retrieval remain separate.
set -eu
for unit in collision layout bounds relax group selectors independent figure literature
do
    sh scripts/r23_job.sh "$unit" "scripts/r23_$unit.py"
done > results/r23/replay.log
cat results/r23/replay.log
sh scripts/r23_job.sh audit scripts/r23_audit.py
