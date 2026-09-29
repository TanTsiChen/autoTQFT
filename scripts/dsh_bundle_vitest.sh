#!/bin/sh
# Claim-scoped G2 selector for the dsh integration: keyless policy and tool
# tests over the built bundle under integrations/dsh. Requires a prior
# `corepack pnpm install`; a missing workspace install is a failure, not a pass.
set -eu
repo_root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
# Python fixture/readback processes must consume the same checkout as the
# built host and its worker, not an ambient import from another session.
export PYTHONPATH="$repo_root/prototype"
cd "$repo_root/integrations/dsh"
test -x ./node_modules/.bin/vitest || { echo "dsh workspace is not installed (run corepack pnpm install in integrations/dsh)"; exit 1; }
./node_modules/.bin/tsc -b tsconfig.json
exec ./node_modules/.bin/vitest run
