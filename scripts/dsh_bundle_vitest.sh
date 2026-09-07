#!/bin/sh
# Claim-scoped G2 selector for the dsh integration: keyless policy and tool
# tests over the built bundle under integrations/dsh. Requires a prior
# `corepack pnpm install`; a missing workspace install is a failure, not a pass.
set -eu
cd "$(dirname "$0")/../integrations/dsh"
test -x ./node_modules/.bin/vitest || { echo "dsh workspace is not installed (run corepack pnpm install in integrations/dsh)"; exit 1; }
./node_modules/.bin/tsc -b tsconfig.json
exec ./node_modules/.bin/vitest run
