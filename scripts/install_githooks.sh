#!/bin/sh
# One-time bootstrap: route git hooks to the committed, vendor-neutral gate scripts.
# After this, ANY process using git on this checkout -- any agent harness, any model
# vendor, any bare shell -- meets the pre-commit data-path guard and the pre-push gate.
cd "$(git rev-parse --show-toplevel)" || exit 2
chmod +x scripts/githooks/* scripts/prepush_suites.sh \
         scripts/scientific_milestone_suites.sh scripts/privacy_scan.sh \
         scripts/test_privacy_scan.sh scripts/install_githooks.sh 2>/dev/null
git config core.hooksPath scripts/githooks
echo "core.hooksPath -> scripts/githooks (pre-commit guard + pre-push gate, vendor-neutral)"
