# Selected research-proof checking — 2026-10-12

## Scope and state

[Issue #273](https://github.com/TanTsiChen/autoTQFT/issues/273) addresses usable
mechanical checking of mathematical research products, separately from complete
category acceptance. The original local qualification used `d88f5034c`; the
separate delivery is based on reviewed main `8d821c60b` and excludes the later
scientific-receiving commits retained on the research branch. That initial
delivery was published as PR #275 at `4520ce5e9`. Independent review reproduced
two false-acceptance paths and a diagnostics defect despite its passing tests;
that head is not qualified for acceptance. The corrective qualification below
supersedes that assessment, not its original evidence. Independent re-reviews
of `f45255eba` report no actionable findings. The guidance follow-up at
`1ad4f53de` is independently reviewed and received on current main; #275 is
merged at `fc6d0a59d`. The closeout below concludes the bounded #273 capability,
not a new category, general multiplicity-budget proof or joint release.

The prior whole-chain review found that research reports correctly remain
untrusted and complete categories already have independent exact verification.
The missing capability was a direct named-theorem check beyond the fixed
based-ring prototype. The repair adds that tool, not a second research system.

## Implementation and boundaries

`prototype/autotqft/backends/lean.py` runs the selected Lake project/module,
Lean's bundled `leanchecker --fresh`, and the small declaration inspector
`prototype/lean/ResearchAudit.lean`. The inspector records each requested
proposition, full type expression, declaration safety and actual transitive
axiom declarations/origins. Logs and
the selected result remain in a fresh output directory; the CLI returns a
compact summary. Build/kernel logs are not loaded wholesale into Python memory.

The existing [research-proof policy](../design/agentic-theory-control-and-proposal-experiments.md#mechanically-checkable-research-claims)
and [operator guide](../INSTALL_AND_OPERATE.md#checking-research-proofs) own the
scientific boundary and executable interface. The runner introduces no source
hash lock, theorem registry, category carrier, proof-discovery algorithm, worker
or implicit research timeout. Existing exact certificate owners are reused.
No shared DSH/Worker grant or numerical implementation changes.

`checked` concerns only the recorded formal statement. Explicit hypotheses do
not become proved facts; correspondence to the intended category mathematics
still requires review. Unsafe/partial declarations, non-propositions, actual
Lean admissions and extra axioms cannot receive this status. Recognized
axioms are compared with this toolchain's standard library, not trusted by
name. Native evaluation retains its extra compiler/execution
trust obligation rather than being accepted by an axiom-name prefix. Failed
builds, unavailable tools or kernel-replay failures remain unresolved, not
mathematical counterexamples.

The execution boundary assumes an authorized project and honest installed
tooling. It is not a hostile-project sandbox: Lake can execute build code and
fetch dependencies. Inspection does not enable imported project initializers.
Generating proof source or printing a success message is not proof acceptance.
The official [Lean validation guide](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)
explains the distinction between formal meaning, axiom inspection and kernel
replay; these checks do not mechanize missing categorical bridges.

## Initial qualification and its limits

The optional native tests use Lean 4.32.0, the toolchain already declared by the
based-ring prototype. This is a tested environment, not a new global version
lock. Complete category use still requires no Lean installation.

| Check | Observation and limit |
| --- | --- |
| `autotqft.backends.lean_test` with the selected native Lake | All 11 tests pass, no skips, 100.460 s. Covers actual conditional and finite propositions, indirect `sorry`, custom and native-evaluation axioms, non-propositions, missing targets, unavailable tooling, malformed inspection, retained logs, compact CLI/exit codes and non-overwrite behavior. |
| Deliberately unchecked Lean declaration | A project using `debug.skipKernelTC` builds a false theorem with an invalid proof term; fresh kernel replay rejects it. Build success alone does not produce acceptance. |
| Actual selected structural proof | Direct CLI checks `AutoTQFT.computationOutsideChangedOrbitIsPreserved` and `AutoTQFT.skippedEquationRemainsTrue`. Both are checked with only standard logical axioms. The unchanged source was copied into a small writable project; build 0.230 s, fresh replay 30.906 s, inspection 0.742 s. The support/disjointness hypotheses remain explicit; this does not qualify a Julia watch implementation. |
| Existing exact certificate replay | The retained multiplicity-law audit checks five cases, 3,308,328 finite root inequalities and 76 admissible branches; all 15 negative controls reject. The checker and original inputs are unchanged. This does not prove the conductor reduction or category-to-number-theory bridge. |
| Category independence | Two selected `verification.category_test.CategoryCoreTest` Python controls pass: complete NF/NFR entry without legacy envelopes, and operational failures remaining nonresults. No new native category campaign was run. |
| Existing formal environment/generator | `prototype/gen_lean_cert_test.py` and `scripts/check_environment_test.py` pass. The narrower based-ring capability is retained, not replaced. |
| Repository controls | The common development gate, lifecycle inventory and diff checks pass. This is not full-domain or release qualification. |

On the main-based delivery, all 13 selected tests pass without skips in
105.895 s: the 11 proof controls, including actual Lean and adversarial kernel
replay, plus the two category-independence controls. The existing formal
generator/environment controls and source inventory pass again. Main's task
ledger is retained as an exact prefix; only this delivery's events are appended
through its existing writer. No numerical, full-chain or shared-host source is
changed. Publication uses the normal clean-head development gate; the test
results above do not claim independent PR review or integrated release E2E.

The structural proof source equals the repository's
`prototype/lean/IncrementalAssociativity.lean`. Original campaign proof/data
directories were read, not rewritten. The exact replay reuses
`WORK/theory-mb-trajectory-audit-20261009-vuuIfAPY/check_certificates.py` and
`cases.jsonl`; its mathematical scope remains with the
[multiplicity-laws receiving report](multiplicity-laws-receiving-2026-09-30.md).

## Independent-review correction — 2026-10-13 UTC

The [independent PR review](https://github.com/TanTsiChen/autoTQFT/pull/275#issuecomment-6136870225)
and its two inline P1 findings were read together. All three reported issues
are real. Native regression probes reproduce unsafe recursive false acceptance,
name-only axiom acceptance and warning-corrupted declaration parsing on the
original implementation. The first warning fixture had no dependency and did
not emit the relevant warning; the corrected fixture includes a local dependency
and reproduces all four successful stages followed by failed JSON parsing.

The same-cause audit follows build, fresh replay, declaration inspection,
classification and CLI output. It extends coverage to partial declarations,
indirect unsafe definitions, all three familiar standard axiom names, actual
standard-library axioms, safe definition/opaque proof targets, legitimate
nonstandard prelude proofs, missing/malformed safety evidence, and unsuccessful
inspection with otherwise valid JSON. No category, construction or research
host code is changed.

Corrections keep those responsibilities in the existing two owners:

- Lean reports whether a target is unsafe/partial, both outside fresh replay's
  accepted domain. Their proposition types alone cannot establish proof.
- The inspector loads a separate reference environment from the installed
  standard library. Recognized axioms must match its actual declaration,
  defining module and resolved module file; candidate environments are not
  replaced with the reference environment. Custom same-name premises retain
  their types and review obligations. No axiom formula copy, version lock or
  source hash was introduced.
- Python retains stdout and stderr separately for every step. It parses only
  inspector stdout, retains all diagnostics, and never accepts a failed stage
  merely because stdout contains a valid-looking result.

The complete focused rerun passes **19 tests, no skips, 166.134 s**, including
five native tests on Lean 4.32.0 and the two category-independence controls.
All three standard axioms are positively exercised; `sorry`, custom/native
axioms and a deliberately bypassed kernel build retain their adverse outcomes.
Existing formal-generator/environment controls, source inventory and diff
checks also pass. The unchanged exact-certificate campaign was not rerun.

The operator's research-direction correction is part of this delivery:
mechanical evidence constrains automatic proved-claim acceptance and sound
exclusion, not exploration. Literature, informal derivations, numerical
experiments and conjectures may guide research with their uncertainty explicit.
Lean is selected by scientific consequence and total formalization cost; no
proof quota, automatic dispatch, compulsory intermediate-proof stage or rewrite
of an adequate exact certificate is added. The active instructions, README,
design, architecture, operator guide and roadmap agree on that boundary. Source
inspection finds no Lean call added to category or shared-host entrypoints;
the ordinary category controls remain usable without selecting Lean.

Original and corrected evidence remains under the same work root:
`review-reproductions.log`, `review-warning-reproduction.log` and
`review-corrective-native.log`. Disposable projects are fixture-owned and
cleaned after each test. This is author-side corrective qualification, not
independent acceptance, a live-agent behavior measurement or release E2E.

## Research-direction audit — 2026-10-13 UTC

Two independent re-reviews of `f45255eba` report no actionable defects:
[module-system and initializer controls](https://github.com/TanTsiChen/autoTQFT/pull/275#issuecomment-6137303434)
and [axiom-origin and imported-proof controls](https://github.com/TanTsiChen/autoTQFT/pull/275#issuecomment-6137326942).
These qualify the runner's documented scope, not live-agent method selection.

The direction audit follows the operator's concern about expensive formalization.
No default Lean dispatch, category dependency, proof quota or automatic finding
promotion was found. The DSH tool menu and its method-development skill were
not changed by this PR. However, older current-facing project principles and
draft assurance designs called exact results "pending formal verification" and
reserved theory verification for Lean. Those statements could steer research
despite the optional API. This is a guidance risk, not measured agent bias.

The correction aligns the existing principle and assurance owners: adequate
exact evidence completes its selected scientific claim; Lean-formal is a
separate, explicitly selected assurance route, not a default research reward.
Informal reasoning and partial findings remain useful without automatic proof
promotion. Actual Lean-formal proof, input binding and replay obligations stay
unchanged, as do independent exact-check requirements. Historical ADRs remain
historical. No new framework, scheduler, schema or runtime tool is introduced.

On the follow-up tree, **20 focused tests pass without skips**: eight ordinary
category/method-research controls in 3.839 s with the Lean backend import and
Lean executable launches prohibited, plus twelve mocked proof-runner controls
in 0.013 s. The eight cover complete NF/NFR entry, operational nonresults,
reports without category carriers, history reuse without authority, failure and
revision, and index-only listing. The based-ring executable AST is unchanged;
only its module description changes. Logs are `research-direction-controls.log`
and `research-direction-runner.log` in the existing work root. Native Lean
qualification above is reused, not rerun for prose; no live-agent A/B study or
full release E2E is claimed.

## Evidence, storage and receiving

`WORK/theory-proof-check-20261012-VTS5bWEC` retains `structural-check/`, the small
`control/` project, `focused-final.log`, `exact-certificates.log`,
`common-gate.log` and `main-receiving-8d821c60b.log`. `WORK` denotes the
installation's external work root, not a
repository data directory. The selected reusable Lean toolchain is retained;
no full campaign checkout or mathlib copy was created. Disposable adversarial
test projects clean up through their test fixtures. The downloaded toolchain
archive is redundant after extraction and qualification and is removed; the
official release remains available for recovery.

Receiving is complete at the direct-tool boundary recorded below. A new
live-agent episode and confined DSH Lean execution are not qualified here.
A demonstrated need for shared-host exposure belongs to that owner rather
than silently enlarging grants or keeping this completed tool unit open.
Exact or formal evidence remains beside the existing finding; preservation
does not mint a trusted theorem or automatically authorize pruning.

## Merged receiving and issue-scope closeout — 2026-10-13 UTC

The [independent review of the guidance head](https://github.com/TanTsiChen/autoTQFT/pull/275#issuecomment-6137842232)
passes 25 distinct focused controls without skips. Full-chain then receives
`1ad4f53de` on main `426a0c592` as `04ac6d508`, preserving the scientific source
and replaying the five task events through the official writer. Its
[receiving](https://github.com/TanTsiChen/autoTQFT/pull/275#issuecomment-6138040225)
passes 17 proof-runner tests, including five native tests, and eight controls
with Lean unavailable. The [merge](https://github.com/TanTsiChen/autoTQFT/pull/275#issuecomment-6138127812)
is `fc6d0a59d`; its tree equals the tested receiving head and all remote checks
passed. Theory fast-forwards its own worktree to that baseline without moving
other worktrees or running research sources.

Theory's bounded merged-head receiving passes twelve proof-runner Python
controls and eight category/method-research controls with Lean imports and
launches prohibited, with no skips (0.015 s and 3.921 s respectively). The
existing structural-project source is unchanged. Its original direct-call
receipt predates the inspector corrections, so the **actual corrected CLI** is
rerun on the merged source: both `computationOutsideChangedOrbitIsPreserved`
and `skippedEquationRemainsTrue` return `checked`, safe/nonpartial, with no
extra axioms. Runtime/build/fresh replay/inspection all exit zero, taking
0.336/0.124/30.622/5.735 s. The recorded support/disjointness hypotheses remain
necessary; this does not qualify an incremental Julia verifier or prove any
categorical bridge. The original receipt is retained, not overwritten.

The original five exact-certificate cases, 3,308,328 inequalities, 76 branches
and 15 adverse controls remain valid evidence for the unchanged checker; that
mathematics is not repeated merely for baseline receipt. New logs are
`merged-fc6d0a59d-runner.log`, `merged-fc6d0a59d-research.log`,
`merged-fc6d0a59d-direct.log` and `merged-fc6d0a59d-structural-check/`, all in the
existing work root. No new checkout, toolchain or large data copy was made.

All five bounded #273 implementation items now have evidence: current guidance;
a host-independent named-theorem checker and adverse controls; existing exact
certificate use; adjacent statement/premise/check evidence without promotion;
and actual direct-tool qualification plus independent receiving. The issue's
direct-agent/tool requirement is met by actual direct calls, not an assertion
that an autonomous agent preferred or successfully discovered a Lean proof.
Shared-host adaptation was explicitly conditional, not an unimplemented
mandatory sixth item. This closes #273 at its stated scope without requiring a
Lean campaign, accepting informal conclusions as proofs, or adding a runtime.

The separate scientific packet through `d88f5034c`, ongoing discovery, heavy-job
qualification #250 and joint P1-A/P1-R release remain separate. No new complete
category, novelty judgment, universal completion method, release assurance
profile or integrated E2E is established by this closeout.
