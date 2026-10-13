# Selected research-proof checking — 2026-10-12

## Scope and state

[Issue #273](https://github.com/TanTsiChen/autoTQFT/issues/273) addresses usable
mechanical checking of mathematical research products, separately from complete
category acceptance. The original local qualification used `d88f5034c`; the
separate delivery is based on reviewed main `8d821c60b` and excludes the later
scientific-receiving commits retained on the research branch. The tool sources
are unchanged between those qualifications. Independent review and consumer
receiving remain pending. No new category or general multiplicity-budget proof
is claimed.

The prior whole-chain review found that research reports correctly remain
untrusted and complete categories already have independent exact verification.
The missing capability was a direct named-theorem check beyond the fixed
based-ring prototype. The repair adds that tool, not a second research system.

## Implementation and boundaries

`prototype/autotqft/backends/lean.py` runs the selected Lake project/module,
Lean's bundled `leanchecker --fresh`, and the small declaration inspector
`prototype/lean/ResearchAudit.lean`. The inspector records each requested
proposition, full type expression and transitive axiom dependencies. Logs and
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
still requires review. `sorryAx`, non-propositions and extra axioms cannot
receive this status. Native evaluation retains its extra compiler/execution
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

## Qualification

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

Remaining receiving is bounded: independently inspect the runner/inspector and
scope handling, rerun affected controls on the actual publication head, and
confirm the intended research consumer can call it in its authorized execution
environment. The direct-tool path is locally tested; a new live-agent episode
and confined DSH Lean execution are not qualified here. A need for shared-host
exposure must be handed to that owner rather than silently enlarging grants.
Exact or formal evidence remains beside the existing finding; preservation
does not mint a trusted theorem or automatically authorize pruning.
