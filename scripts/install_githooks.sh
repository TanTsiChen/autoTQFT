#!/bin/sh
# One-time bootstrap: route git hooks to the committed, vendor-neutral gate scripts.
# After this, any process using ordinary Git on this checkout -- any agent
# harness, model vendor, or bare shell -- meets the committed guards unless it
# makes Git's explicit hook bypass. Remote CI enforcement is a separate policy.
set -e
cd "$(git rev-parse --show-toplevel)" || exit 2
chmod +x scripts/githooks/* scripts/prepush_suites.sh \
         scripts/scientific_milestone_suites.sh scripts/privacy_scan.sh \
         scripts/test_privacy_scan.sh scripts/install_githooks.sh
[ -x scripts/githooks/pre-commit ] && [ -x scripts/githooks/pre-push ] || {
  echo "hook installation failed: committed pre-commit/pre-push hooks are not executable" >&2
  exit 2
}
git config core.hooksPath scripts/githooks
echo "core.hooksPath -> scripts/githooks (pre-commit guard + pre-push gate, vendor-neutral)"
