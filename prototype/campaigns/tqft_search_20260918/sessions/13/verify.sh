#!/bin/zsh
# Dedicated verification of one session-13 candidate, outside any proposing session.
set -u
CHECKOUT=$HOME/autoTQFT-data/work/checkouts/tqft-search-88f8515e
export PATH=/opt/homebrew/bin:$PATH
cd "$CHECKOUT"
source .autotqft/env.local
export PYTHONPATH="$CHECKOUT/prototype"
OUT="$AUTOTQFT_WORK/dedicated-verify/s13-c0001-20260919-014000"
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry --run-real \
  --source-root "$AUTOTQFT_WORK/dsh-runs/tqft-search-13-20260919-010112/candidates" --source-candidate 0001-candidate.json \
  --output "$OUT/category" --verification-output "$OUT/verification" > "$OUT/run.log" 2>&1
echo "VERIFY_EXIT=$?" | tee -a "$OUT/run.log"
echo "done; leave this pane open"; sleep 86400
