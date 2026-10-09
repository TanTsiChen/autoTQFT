# Separate common push checks from domain qualification

## Change and scientific boundary

The former default push gate ran complete theory construction, enumeration
and native-equivalence batteries on unrelated changes. A recent normal push
at `25720a41` took 930.81 seconds. Whole-module selection also meant that adding
a specialized scientific test silently expanded every contributor's gate.

This change is independently based on published main `8ae22bbf`. It changes
test selection, its controls and guidance, and the CI privacy-cache wiring.
It contains no theory, numerical or lattice implementation and no scientific
test-file edits. PR161 and unpublished reconstruction deliveries are not
dependencies.

The native Git hook still requires a clean exact outbound head, runs the
script once, propagates failure and rejects mid-check source changes. Its
implementation is unchanged. No bypass, result cache, test registry, automatic
impact selector or permissive failure mode is introduced.

## Execution selections

| Selection | Responsibility |
| --- | --- |
| Default / `--common` | Repository checks, exact JSON, actual small complete NF/NFR verification and original evidence, typed outcomes, lattice algebra and small finite-matrix/state-precision controls. No native theory battery. |
| `--theory` | The former theory mathematical battery, complete category input classes and named Worker/method controls; includes construction, enumeration and native equivalence and can be slow. |
| `--fullchain` | Category/lattice/feedback joins, target separation, operator and host controls. |
| `--numerical` | Small real ED, measurement/evidence and detached-execution controls from the former shared selection. |
| `--theory-regressions` | Theory selection with the complete Worker/method modules replacing their named subset. |

An explicit selection does not implicitly run other selections. Options may
be combined; repeated options and shared blocks run once. A broad theory
class/module replaces the small common subset of those same tests. Argument
and required native-configuration errors are detected before running a test
prefix. Any selected failure prevents the final pass messages.

The distinction is applicability, not weaker assurance for slow work. Required
domain and independent tests remain required when their predicates or
consumers change. Tests outside these selections retain their ordinary
entrypoints and affected-change/release obligations. These options are not
exhaustive domain qualification: numerical MPS/solver batteries, full native
category qualification, real-agent research and releases keep their declared
scopes. A common pass cannot substitute for them.

## Preserved tests and removed repetition

All files under `prototype/`, including the scientific tests and Julia
aggregate, are unchanged from the base. A one-time recording comparison runs
both old and new shell entrypoints, normalizes only fixture directory
spelling, and compares all script arguments and unittest selections:

- Former ordinary selection equals the new combined common, theory,
  full-chain and numerical selections: 101 recorded command/test selections,
  with no lost, added or duplicated selection.
- Former expanded selection equals common plus theory-regressions,
  full-chain and numerical: 63 selections, again with no difference. Module
  selections represent many tests; these numbers are not test counts.

The comparison is review evidence, not a second maintained command list.
Hook tests exercise the actual script for isolated domains, shared work,
repeated flags, expanded theory, unavailable native configuration, invalid
arguments and failure propagation. Existing native-hook and installer checks
remain intact.

No constructor fixture or scientific predicate is rewritten in this unit.
Potential later fixture reuse must distinguish constructor/verifier tests
from readers that only need original evidence; it must preserve separate
real producer/consumer integration and independent mathematics.

## CI repair

The scanner defaults to the common Git directory, but the workflow previously
cached a different file. Observed remote jobs reported a nonexistent cache
path and repeatedly cold-scanned 73,754 items. The job now declares one
`AUTOTQFT_PRIVACY_FRONTIER` value, used both by the scanner and by the cache
action. Scanner rules, ruleset invalidation, new-history coverage and cold
fallback are unchanged.

Push and PR jobs each run incremental scanning. Scheduled and manual jobs run
the full scan; manual dispatch no longer first repeats an incremental scan.
The separate push/PR events are preserved because a branch tip and its
synthetic merge are different inputs. Remote CI remains privacy checking;
this change does not silently install a scientific environment on every event.

## Validation

| Executed check | Result |
| --- | --- |
| New default with Julia runtime/project unset | Passed in 22.05 s, no skips; includes 15 selected Python tests plus repository/exact-data checks. |
| Real combined full-chain/numerical selection, also without Julia configuration | 66 Python tests passed in 15.56 s, no skips. Includes actual category receiving, ED, entropy/history, execution and feedback. Five small cases overlap the earlier default invocation. |
| Actual native-hook/installer and shell selection controls | Passed, including exact-head binding, independent selection, deduplication and failure propagation. |
| Privacy self-test | All 20 previous cases preserved; two added explicit-frontier cold/warm checks pass, including preservation of the default frontier. |
| CI configuration | YAML parses, scanner/cache use one path, and each of the four event types selects exactly one scan with the intended mode. |
| Structural and publication checks | Shell syntax, lifecycle, local documentation links, intended-file privacy and diff checks pass. |

The timing observations are not a controlled cross-platform benchmark or hard
limits. They compare different declared scopes; no mathematical algorithm was
accelerated. The costly theory battery and complete Worker/method expansion
are not rerun solely to reorganize their unchanged commands and tests. Their
selection preservation is checked mechanically; no new full theory or release
qualification is claimed. Native-hook publication and remote CI results are
recorded on the standalone PR after execution.

Local commands, logs and the preservation comparison remain under
`WORK/validation-scopes-20261008-i_neqbtn`. This unit creates no new scientific
database or environment copy and starts no live-model research.
