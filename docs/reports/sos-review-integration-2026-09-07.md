# SOS review integration checkpoint

This engineering checkpoint integrates the reviewed SOS candidate with main
while preserving scientific source identities and retained experiment bytes.
It prepares a new branch for the native development gate and GitHub privacy
CI. It does not merge into main, create a scientific release, or extend the
four finite-model accuracy results to larger lattices.

## Review dispositions

| Item | Resolution and evidence |
| --- | --- |
| E1: ledger integration | Merge `cac8eb83` preserves both parent histories. Main events 1 through 1067 remain byte-identical; the committed writer appends all 31 SOS note payloads at 1068 through 1098. Prefix, payload and contiguous-sequence checks pass. |
| E2: superseded follow-up | Preserve its exact source tip in the verified local archive before removing the redundant worktree and branch label. Current structural defaults remain in the integrated candidate. |
| E3: report names | Rename all thirteen SOS reports to descriptive-name/date order and update repository Markdown references. Historical ledger payloads and original commit hashes remain unchanged. |
| E4: stale float table | Replace it with the [retained benchmark summary](sos-retained-benchmarks-2026-09-07.md), including methods, bounds, reference differences, measured SOS times and evidence locations. Reopen all selected payload hashes. |
| E5: agent UI metadata | Remove the repository's `agents/openai.yaml` and local installation instructions; preserve the portable [skill](../../.claude/skills/sos-lattice-energy/SKILL.md) and command reference. |
| E6: commit descriptions | Require rationale and focused validation in substantive new commit bodies under [governance](../REPOSITORY_GOVERNANCE.md#commits). Preserve historical scientific source hashes. |
| E7: local cleanup | Recover and verify a self-contained source bundle, compare all archived source trees, and preserve ignored local files. Remove 39 clean duplicate worktrees, nine archived branch labels, eighteen dead sessions and two empty directories. Move the unrelated dirty worktree intact into persistent archive storage and verify its patch and tracked file bytes. All nonempty experiment roots remain intact. |
| G7: numerical test fragility | `9d1cad23` selects SCS for both sides of the degenerate four-spin SU(2) optimality fixture. Original numerical accuracy assertions, exact PSD/operator verification, and separate Clarabel coverage remain. Solver failure is never a passing result. |

The cleanup archive is `sos-review-20260907` beneath persistent work archives.
It includes a self-contained `sources.bundle`, a recovered `recovery.git`,
source-ref manifest, preserved ignored files, terminal diagnostics and the
complete dirty worktree. Bundle SHA256:
`034610b517154a1509740a9e70ae66024947f806e0fcac3eb337bbce0e1084c3`.
The earlier `sos-precision` checkout remains until successful publication;
main, the original completed SOS branch and the integration branch remain.

## Focused validation

The Clarabel failure was reproduced in the review's CPython 3.12 environment.
The repaired SU(2) control and full numerical backend suite passed on CPython
3.12 and 3.13, including exact spectral, complete-particle, CAR, repair and
failure controls. The common-run/bridge suite passed on CPython 3.13.

Ledger validation, lifecycle and gate-policy inventories, changed Markdown
links, report-name checks, compared exact Hamiltonian/scope identities,
retained payload hashes, and staged whitespace checks passed. The checkpoint
retains earlier qualified exact-verifier and model/ED/DMRG results; it does not
repeat the four expensive benchmarks just to publish unchanged evidence.

Publication requires a clean final tip and the complete native G0/G1 gate
before Git transfers the new branch. GitHub currently runs the privacy job;
its success is checked on the exact pushed SHA and is separate from local
scientific validation. The CI result is not asserted in this pre-push report.
