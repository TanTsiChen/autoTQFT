# CI trigger and verified-frontier qualification

Scope: issue #305 and PR #306, based on main
`4314e5dea35ade6409dfa51d6b2fdb4d4d9122a7`. Historical all-ref findings remain
separate in issue #304.

## Changed responsibility

Ordinary CI checks PR merge results and pushes to main. Only successful main
scans publish reusable frontiers. PRs consume that proof without publishing
their temporary merge tip. The scanner still checks the ruleset and retained
tip objects, and falls back to a complete lineage scan when proof is missing.
Weekly/manual all-ref scans and the portable PBS controls are unchanged.

## Validation

- All 103 privacy controls passed. Added cases use successive synthetic merge
  refs and fresh clones: the preceding merge object is absent, its frontier
  causes a cold scan, the verified base remains warm, and new private content
  is rejected. Existing missing-cache, changed-rule, commit-message and full
  history controls remain in the suite.
- Shell syntax, workflow YAML parsing, lifecycle checks and the native common
  pre-push gate passed. The gate's two numerical controls ran through remote
  PBS against the unchanged scientific source at the submitted commit.
- The [first live PR run](https://github.com/TanTsiChen/autoTQFT/actions/runs/38766570362)
  at `da8ffa385f27b8d0f4543ed82c8d2f48b5defa34` passed. It restored the exact
  existing main-commit cache through the migration key and reported
  `privacy_scan=PASS items=7681 frontier=warm`; the scan step took two seconds.
  All 103 privacy cases passed. The PBS suite ran 37 tests with one optional
  dependency skip. No feature-push workflow was created for this head.

This report is the ordinary follow-up commit for qualifying a second actual
PR update. Its CI result belongs in the PR review evidence. Final acceptance
must check that update as well as these local controls. These observations do
not measure billed runner time, qualify scientific methods or resolve #304.
