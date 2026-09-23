#!/bin/zsh
# Dedicated verification of one session-16 candidate, outside any proposing session.
# Usage: zsh verify.sh NNNN   (candidate ordinal under the run root's candidates/)
set -u
ORD=${1:?candidate ordinal}
CHECKOUT=$HOME/autoTQFT-data/work/checkouts/tqft-search-44aa19fb
export PATH=/opt/homebrew/bin:$PATH
cd "$CHECKOUT"
source .autotqft/env.local
export PYTHONPATH="$CHECKOUT/prototype"
export AUTOTQFT_PRESENTED_MAX_RANK=24
OUT=$HOME/autoTQFT-data/work/dedicated-verify/s16-c$ORD-$(date +%Y%m%d-%H%M%S)
mkdir -p "$OUT"; echo "$OUT" > $HOME/autoTQFT-data/work/tqft-search/16/verify_root_$ORD.txt
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry --run-real \
  --source-root "$AUTOTQFT_WORK/dsh-runs/tqft-search-16-20260920-094327/candidates" --source-candidate $ORD-candidate.json \
  --output "$OUT/category" --verification-output "$OUT/verification" > "$OUT/run.log" 2>&1
echo "VERIFY_EXIT=$?" | tee -a "$OUT/run.log"
echo "done; leave this pane open"; sleep 86400
