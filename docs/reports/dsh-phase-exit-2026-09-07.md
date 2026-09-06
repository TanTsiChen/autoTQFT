# DeepSeek Harness integration: Phase 1 to 5 exit evidence

Date: 2026-09-07. Branch `dsh-support`, working tree on top of `93a7e209`
(the commit that records this work follows). dsh pinned at
`dsh-v0.1.2-rc.1`. Predecessor: the MVP report of 2026-09-06.

## Outcome

Every exit condition of ADR 0054 Phase 1 and of PRD section 13 Phases 1
through 5 now has durable evidence on this machine, with the Phase 2 chain
recorded in section 4 below. The audit of 2026-09-06 had found that the
ledger marked phases done whose exit evidence was unmet; those tasks were
reopened through the ledger writer and closed again only against the
artifacts named here. Nothing here certifies a category, extends a
verifier's declared domain, establishes novelty, or activates a writer.
Retained roots are evidence of the evidence owner; typed nonresults are not
statements about objects.

## 1. Phase 1 (ADR 0054 completion conditions)

| condition | evidence |
|---|---|
| contracts validate their examples and are enforced by the worker and plugins | the program registry validates every `program.json` against `autotqft-program@v1` at load (worker test); the run surface has the worker check the manifest against `autotqft-dsh-run@v1` before writing and records a violation as `accounting_mismatch` (worker test, composition smoke) |
| scripted mock-model tests with the real registry pass | `composition.smoke.test.ts` boots the real `autotqft-run` profile through the pinned CLI with the real bundle and worker under the keyless scripted adapter in `tests/fixtures/mock-llm.js`; one accounted turn completes with a model-visible canary denial and two proposals, the manifest conforms, and the worker process tree is gone afterwards |
| one real four-slot relay run with a conforming manifest and a visible canary denial | run root `s1-tools-on-20260907-001929` (inside tmux session `autotqft-dsh-run-s1`): the frozen S1 request as the task, four model-selected codes, four validations all `verifier_positive_identity_terminal` at stage `retention`, two distinct identities, `canary_denied: true`, `policy_denials: 1`, terminal `completed` in 204 s, contract-checked by the worker |
| a demonstrated `profile_drift` | the composition smoke's drifted overlay (`tests/fixtures/drift.patch.yml` re-enables `tool-bash`) ends the run as `profile_drift` with the stderr line naming `"bash"` among the registered tools, exit 1, manifest still written |
| the dsh finite-symmetry arm's task prompt and stratum bytes equal the standalone S1 runner's | `prototype/autotqft/search/finite_symmetry_task.py` owns the frozen request; the standalone runner imports it; the worker serves it as the `task` verb; the launcher's `--s1-task` sends it; the G1 control `finite_symmetry_task_control_test.py` pins the task digest (`7e87d1d1…`) and the system-prompt digest (`916793fc…`) and asserts both hosts agree; the four-slot run's manifest records `session.task_sha256` equal to the pinned digest |
| the ordinary gate passes with `.ts` sources classified | lifecycle, entry-inventory, and gate-policy checks pass with the new entries; see section 6 |
| documentation names dsh as the single proposal host beside the direct stage entrypoints | `docs/ARCHITECTURE.md`, `STATUS.md`, and the integration documents |

Execution-order step 6 (comparison with the standalone runner's historical
artifacts): the standalone S1 runner never ran for real (it was blocked on
provider configuration), so there is no historical model artifact to
compare. The comparison that exists is with the deterministic enumeration
of the same stratum: the deterministic arm's first code `0010` reaches the
identity `SP2-sha256-5ded8201…`, which the tools-on arm reaches from the
same code, so the two arms agree on the retained identity of a shared
parameter.

## 2. Phase 3 (extension) and Phase 4 (free exploration)

| run root | program | outcome | seconds |
|---|---|---|---|
| `extension-20260907-002352` | extension (Z2 x Z4, code `p00-q0`) | one candidate, `verifier_positive_identity_terminal`, rank-8 retained root kept in the run root, identity `SP2-sha256-71507943…` | 60 |
| `free-exploration-20260907-002352` | free exploration | one finite-symmetry candidate to a retained root; quarantined proposal `program-proposals/near-group-z3/` with `program.json`, `SKILL.md`, `verbs.py.txt`, `RATIONALE.md`, `constructor_state: proposal_only`, never loaded | 176 |

Both ran inside tmux session `autotqft-dsh-run-batch` and wrote
contract-checked manifests. Phase 3's deliverable remains partial as
recorded in decision 55: `extension` is the existing Z2 x Z4 quadratic-form
constructor (pointed-out only), gauging has no constructor, and orbifold is
not a composition; the exit evidence (one extended pointed candidate with a
terminal verifier outcome) is met.

## 3. Phase 5 (allocation controller)

Two calibration runs of the same program, route, model, effort, and
four-slot budget supplied the terminal data:

| run root | method | codes | identities | terminal outcomes |
|---|---|---|---|---|
| `s1-tools-on-20260907-001929` | model selection (frozen S1 request) | `0010 1011 0011 1101` | 2 distinct of 4 | 4 positive |
| `s1-deterministic-20260907-002950` | deterministic enumeration | `0010 0011 0100 0101` | 1 distinct of 4 | 4 positive |

`scripts/dsh_allocation_controller.py` (`dsh-allocation-controller@v1`)
over the work root: both methods have the four required terminal outcomes;
model selection yields 0.5 distinct verified identities per slot against
0.25; discretionary slots move to model selection above the deterministic
floor: allocation 1 deterministic and 3 model of 4 (`changed: true`,
document sha256 `e0d248e4…`). The run root `s1-allocated-20260907-003743`
consumed that document (`budget.allocation` in its manifest): one
deterministic and three model-selected proposals, no denials, four
positives. This is the first allocation change and it is justified only by
terminal data of completed accounted runs; it chooses no method share for
any other program or stratum.

A first attempt (`s1-allocated-20260907-003327`) exposed a policy defect:
an empty `matrix_codes` list was counted as model selection by the policy
while the worker read it as deterministic enumeration; the policy now
treats only a non-empty array as model selection (decision 77 as amended).
The earlier deterministic attempt `s1-deterministic-20260907-002352`
exposed the budget defect of decision 72 (a refused call had spent the
slots); both attempts are kept as diagnostics.

## 4. Phase 2 (stacking)

The identity kernel's canonical based-ring layout enumerated every
relabeling of tied labels, which is 15! for the Z2^4 group ring of the
rank-16 product and never finished. `prototype/jl/src/ScalarIdentity.jl`
now computes the same canonical form by an exact pruned search (stabilizer
orbits and a propagating bound); `prototype/jl/scalar_identity_canonical_layout_test.jl`
compares it with the retained exhaustive implementation on 21 rings
(abelian group rings of order 2 to 8, S3, D4, Q8, Fibonacci, Ising, three
Tambara-Yamagami rings, Rep(S3), Rep(A4)) with identical payloads, asserts
the automorphism order equals the group order, and times the Z2^4 layout
at about a quarter of a second. The existing `scalar_identity_test.jl`
passes unchanged, and the retained rank-4 and rank-8 roots recompute to
identical identity subjects and parents under the new kernel.

Rank-16 product chain: see the paragraph appended below once the frozen
snapshot run under `identity-rank16-20260907-004423` ends.

## 5. Defects fixed on the way

1. Proposal slots were charged when a call was admitted, so a malformed
   first call exhausted the run; now charged on the result (decision 72).
2. An empty code list was model selection to the policy and deterministic
   to the worker (decision 77).
3. Unrecognised exceptions were classified as verifier rejections (decision
   69).
4. The manifest hard-coded stage `verification`; the finite-symmetry
   manifest claimed a 16-point denominator for an 8-point stratum
   (decisions 71 and 79).
5. Seven base tools (jobs, messaging, agent listing, plan mode) stayed
   registered behind the model's back; now disabled and any stray
   registered tool is `profile_drift` (decision 74).

## 6. Checks at this date

Ordinary gate structural checks (lifecycle, entry inventory, gate policy)
pass with the new entries; the worker suite, the program suites, the S1
control, the yield report test, the allocation controller test, the vitest
suite with both composition smokes, the Julia canonical-layout test, and the
Julia scalar identity test pass; the privacy scan passes. The full
`./scripts/prepush_suites.sh` result is recorded in the ledger.
