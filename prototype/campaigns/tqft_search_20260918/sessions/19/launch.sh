#!/bin/zsh
# tqft-search-19: accounted method-development run on the frozen checkout at 44aa19fb.
set -u
CHECKOUT=$HOME/autoTQFT-data/work/checkouts/tqft-search-44aa19fb
T=$HOME/autoTQFT-data/work/tqft-search/19
export PATH=/opt/homebrew/bin:$PATH
cd "$CHECKOUT"
source .autotqft/env.local
export PYTHONPATH="$CHECKOUT/prototype"
export AUTOTQFT_DSH_EFFORT=max
export AUTOTQFT_METHOD_MAX_VERSIONS=8
export AUTOTQFT_METHOD_MAX_OUTPUT_BYTES=16777216
export AUTOTQFT_METHOD_MAX_SECONDS=900
export AUTOTQFT_PRESENTED_MAX_RANK=24
RUN_ROOT="$AUTOTQFT_WORK/dsh-runs/tqft-search-19-$(date +%Y%m%d-%H%M%S)"
echo "$RUN_ROOT" > "$T/run_root.txt"
cd integrations/dsh
node packages/bundle/lib/launch.js --mode run --program method-development \
  --route relay-openai --model gpt-6-astra --effort max --slots 16 \
  --identity-budget 3600 --keep-home \
  --method-roots "$AUTOTQFT_WORK/dsh-runs/tqft-search-18-20260920-104427:$AUTOTQFT_WORK/dsh-runs/tqft-search-17-20260920-101355:$AUTOTQFT_WORK/dsh-runs/tqft-search-16-20260920-094327" \
  --run-root "$RUN_ROOT" "$(cat "$T/brief.txt")" > "$RUN_ROOT.log" 2>&1
echo "LAUNCH_EXIT=$?" | tee -a "$RUN_ROOT.log"
echo "LAUNCH_EXIT written; leave this pane open"; sleep 86400
