# Method-development loop: implementation, review rounds and first real-model evidence

Date: 2026-09-17. Branch `issue-45-method-development-loop` on top of
`9b0ded9c`. Requirement: GitHub issue 45. Decision: [ADR 0057](../decisions/0057-experimental-execution-and-scoped-reuse-of-generated-methods.md).
Nothing here certifies a category beyond the retained roots named below,
extends a verifier's declared domain, establishes novelty, chooses a method
share, or activates a writer. A qualified method is an operational
availability record for an experimental scope.

## 1. What was built

| piece | owner | role |
|---|---|---|
| presented-scalar passthrough family | `prototype/autotqft/search/presented_scalar.py`; one row in `completion.finite_symmetry.FAMILIES`; one enum entry in the v2 result schema | binds one complete scalar `spec@v3` presentation emitted by an untrusted generated method with its provenance (method id, version id, source and statement digests, origin) and exact input; copies it; the unchanged completion, qualified verifier, SP2 identity and retention decide it; rank is checked before any structural algebra |
| `method-development` program | `prototype/autotqft/search/programs/method_development/` (`program.json`, `verbs.py`, `kit.py`) | `describe`, `propose_method`, `revise_method`, `run_method`, `validate` (the shared verb followed by reconciliation), `feedback`, `qualify_method`, `conclude_method`, `list_methods`, `apply_method` |
| confined execution | reused `autotqft.realization.lattice_research.isolated_python` (macOS Seatbelt) | copied inputs, one declared output file, no network, no child processes, wall-clock and memory limits; the program a version runs (driver, frozen kit, generated source as separate registered modules) is frozen as `program.py.txt` beside `kit.py.txt` |
| bounded admission and ingestion | `verbs.py` | input schema restricted to a bounded JSON Schema subset; strict output decoding; size, rank, table-size and exact-literal bounds and a local-path refusal before coordinate enumeration or any algebra |
| diagnostics | `feedback` re-runs the qualified closed-object verifier once on a counterexample | first failing pentagon or hexagon equation and residue, labelled diagnostic only, CPU recorded separately |
| qualification and revocation | `qualify_method`, `_reconcile` | rule over every validation, retained parameter bound to the exact version and input; a later blocking experiment or validation of the same version revokes in the same request |
| scoped reuse | `--method-roots` / `AUTOTQFT_METHOD_ROOTS` through the launcher and worker | a later session (never the run's own root) recomposes the frozen program, recomputes the rule from the root's worker ledger, reopens the bound evidence and applies the version on inputs it admits as fresh |
| accounting | run contract `autotqft-dsh-run@v1` optional `method_development` section (versions, qualified, revoked, reuses, concluded); candidate rulesets `dsh-generated-method@v1:<name>@v<k>` and `dsh-reused-generated-method@v1:<name>@v<k>`; `slots_charged` in `run_method`/`apply_method` results charged by the policy plugin; `scripts/dsh_yield_report.py` rows per exact generated-method version | every admitted experiment is a proposal slot; yield, failed executions, outcomes, distinct identities, verifier and diagnostic CPU attribute to the exact version |
| skill | `.agents/skills/program-method-development/SKILL.md` | model-facing protocol and nonclaims |

The run root gains `method-experiments/<name>/METHOD.json`,
`v000k/{VERSION.json, STATEMENT.json, method.py.txt, kit.py.txt,
program.py.txt, RATIONALE.md, experiments/NNNN/{input.json, result.json,
stdout.txt, stderr.txt, spec.json, diagnosis.json}, QUALIFICATION.json}`,
`CONCLUSION.json`, `reused/<root>/<name>/v000k/` and `index.json`. Every
version and experiment stays readable after later revisions or a
revocation; retained success lives only under `validations/NNNN` as the
evidence owner's roots, distinct from proposal and progress records.

## 2. Focused controls (G1 entries)

`prototype/autotqft/search/presented_scalar_test.py` (3 tests): exact
parameter contract and the completion-table binding; refusals for
structural invalidity, oversized rank, bad provenance and oversized input
before any candidate exists; one real vertical through the unchanged bridge
(a presented Z2 semion reaches `TERMINAL_COMPLETE_VERIFIED_IDENTITY` and
reopens; a wrong associator is a `DISPROVED` verifier rejection at stage
`verification`, never a nonresult).

`prototype/autotqft/search/programs/method_development_test.py` (10 tests;
the loop tests run on the real backend or, where Seatbelt is unavailable,
through an unconfined test double with the same driver contract; the two
confinement tests run only on the real backend):

- advertisement, roles and the free-exploration union; static proposal
  refusals including the bounded schema subset (`$ref`, `$defs`, `pattern`,
  composition keywords, non-object root, excess depth), a misplaced future
  import, a missing `construct`; the frozen `program.py.txt` equals the
  composition of the frozen source and kit;
- outcome classes over every validation: a `DISPROVED` receipt is the only
  mathematical counterexample; completion refusals and `INPUT_INVALID` are
  `contract_rejection`; neither is displaced by a retry or by a terminal
  identity of the same bytes; strict decoding of null, duplicate keys and
  over-deep nesting;
- natural loop: proposal, two confined executions charged as two slots, two
  real terminal identities, worker qualification, refusal of a second
  qualification; the run's own root is excluded even when named; a second
  session sees nothing without an authorized root, then lists, refuses a
  qualified input as not fresh, applies on a fresh input (`n = 3, k = 2`)
  and validates it to a terminal identity whose retained parameter binds
  the version id and the origin `reused-generated-method`; the same input is
  not applied twice; feedback through the method root; an out-of-domain
  input is `unsupported_input` before execution; a tampered source, a
  consistently recomputed replacement source, a replaced program file and
  damaged retained evidence each make the version unavailable;
- labelled controlled failure injection: a wrong associator is a
  `verifier_rejection`; feedback classifies it `mathematical_counterexample`
  and reports the first failing hexagon residue from the verifier kernel
  (`fusion` `PROVED`, `braided` `DISPROVED`); qualification is refused; the
  revision executes, validates and qualifies; version 1 stays readable;
- revocation: a version qualified on `n = 2` produces a pentagon
  counterexample on `n = 3` (`fusion` `DISPROVED`); the program's `validate`
  verb revokes in the same request, the record keeps history, a later
  session lists the version as unavailable even when the on-disk record and
  ledger revocation are stripped (the rule is recomputed from the ledger's
  validations), re-qualification is refused, and a narrowed revision
  qualifies separately;
- typed nonresults: incomplete F/R (`invalid_output` with the missing key
  counts), a null return, a raising implementation (`implementation_failure`
  with `method.py` in the traceback and the home path scrubbed from the
  reason and the retained stream), an out-of-domain input, an infinite loop
  under a 2 s limit (`resource_stop`), an output above the declared
  `max_rank` (`unsupported_output`), an unavailable backend
  (`execution_unavailable`), a worker-side ingestion failure retained as
  `ingestion_failure` and blocking qualification, an oversized exact literal
  and a presentation carrying a local path (both `invalid_output` before any
  algebra), an ordinary dataclass source that executes; experiment ordinals
  come from the directory; an empty `method_root` means a method of this
  run;
- exhausted budgets under `AUTOTQFT_METHOD_MAX_VERSIONS=2`: sixteen
  out-of-domain inputs are charged as sixteen slots and exhaust the version's
  experiment budget, the third version is `budget_exhausted`, an explicit
  `unresolved` conclusion refuses every later verb, and a malformed budget
  variable is refused;
- confinement (real backend only): generated code trying to write the worker
  ledger, the run root, the checkout and a sibling directory is denied (no
  file appears, every attempt prints `DENIED`); a network connection, a child
  process, a read of the checkout and a read of the worker ledger are each
  denied with `PermissionError`; no verb mints a validation or a
  qualification.

`prototype/autotqft/dshworker_test.py` advertises the program and its union
membership in free exploration. `scripts/dsh_yield_report_test.py` covers the
per-version attribution, including two runs with different implementations
under one name staying separate rows. The bundle's policy test charges
`slots_charged` for experiments that wrote no candidate. The three
structural inventories pass with the new entries; the ordinary gate passes
(`DEVELOPMENT PUSH GATE PASS`); vitest passes 57 of 58 (the one failure is
the pre-existing numerical composition smoke on this machine).

## 3. Review rounds (gpt-6-astra, reasoning effort `xhigh`, read-only)

The change set was reviewed three times by Codex with `gpt-6-astra` at
`xhigh`; each round ran over the full staged diff.

Round one (13 findings, "do not ship") found: proposer-supplied JSON
Schemas evaluated with reference retrieval in the trusted worker;
qualification that never checked the retained parameter's method or input
binding; a permanent qualification that a later counterexample could not
revoke, with only the latest validation considered; coordinate enumeration
before the rank check; failed executions charged nothing; every verifier
rejection mapped to a counterexample; null outputs and pre-append exceptions
escaping history; the kit embedded from the current checkout rather than
frozen, and sources with a leading future import rejected; the run's own
root accepted as a method root and freshness not enforced; no feedback for
reused methods; personal paths in retained streams and `REUSE.json`; no
per-method yield attribution; a status claim ahead of the report.

Round two (nine new items after the first fixes, "do not ship") found: a
replaced `program.py.txt` still accepted when its recorded digest was
updated; exact-literal validation (an irreducibility check) unbounded on a
small output; `ingestion_failure` letting an over-deep output evade the
blockers; a terminal identity masking a contract rejection of the same
bytes; the manifest publishing a stale qualification when the run ended right
after a counterexample; yield rows merged across different implementations of
one name; the generated module not registered in `sys.modules` (dataclass
sources failed); the e2e accepting an unavailable diagnosis; a presentation
carrying the home path reaching evidence.

Every item of both rounds is addressed in the code described in section 1
and controlled in section 2 (ADR 0057 D2 to D6; decisions 87 to 93). Round
three is recorded in section 6 with its verdict.

## 4. Real-model sessions (interactive e2e, `gpt-6-astra`, `relay-openai`, effort `high`)

Four e2e invocations ran on this date. The first (pre-review code) passed
all three sessions and is kept as history only. The second, on the code
after round one, passed the natural session; its injected session lost its
diagnosis because the model filled the optional `method_root` parameter
with `""` (now treated as absent), and its reuse session failed on a relay
overload before any tool call. The third, on the code after round two,
passed the injected session (section 4.2) while its natural session failed
on the same relay overload after the method was proposed. The fourth, on
the same code, passed the natural and reuse sessions (sections 4.1 and
4.3). The round-three fixes that followed (section 3) change no path these
sessions exercised except the e2e's own expectations, which were
re-evaluated offline against the kept ledgers: the stricter
`method_qualified` (an active, unrevoked qualification of a version with a
terminal identity), `method_revised_after_rejection` (one lineage with a
bound diagnosis) and `method_reused` rules all hold.

### 4.1 Natural development session (research evidence)

Fourth invocation, session key `method-development-natural`; passed in
193 s with two approvals. The request asked for one new method for the
complete pointed braided N/F/R presentation of a cyclic group with a
quadratic form, `n` from 2 to 4, with the associator and braiding derived
by the model. The model proposed `cyclic-quadratic-carry`: statement
subject "complete pointed braided scalar N/F/R presentation for Z_n with
quadratic trace `q(a) = exp(2πi·t·a²/(2n))`, `t = k` for even `n` and
`t = 2k` for odd `n`", five assumptions (representatives, addition modulo
`n`, possibly degenerate form with no nondegeneracy or novelty claim, the
parity condition that lets `q` descend to Z_n, implicit unit legs), four
derivation notes as theorem dependencies (no classification or precomputed
category data; braiding `R(a,b) = x^{ab}`; the carry associator
`F(a,b,c) = x^{n·a·C(b,c)}` supplying the multiplicativity defect; the
carry identity reducing the pentagon defect to a power of `x^{n²} = 1`),
domain `n ∈ {2, 3, 4}`, `0 ≤ k ≤ 7`, `max_rank` 4. The 40-line source uses
only `root_of_unity`, `fkey`, `rkey` and `presentation` from the kit and
emits every coordinate itself. Version 1 executed on `(n, k) = (2, 1)` and
`(3, 1)` (0.23 s and 0.19 s), both candidates validated to
`verifier_positive_identity_terminal` with identities
`SP2-sha256-ba272d07…` and `SP2-sha256-e5a37712…` (first observed in the
run), feedback reported two terminal outcomes, and the worker qualified
version 1 for the declared domain with no limitations. Origin recorded:
`relay-openai`, `gpt-6-astra`, effort `high`, `source_blind`, no external
records supplied. The retained roots reopened through the evidence owner.

### 4.2 Controlled failure injection (operator-labelled; mechanism evidence only)

Third invocation, session key `method-development-injected`, labelled
`controlled_failure_injection`; passed in 253 s with two approvals. The
model proposed `injected-z-two-fourth-root` (Z_2 with `q(1) = i`,
singleton domain `{"n": 2}`, `max_rank` 2) whose version 1 states the
injected assumption "every associator coordinate is 1" explicitly in its
statement and rationale. Version 1 executed (`v0001/0001`,
`candidate_written`, 0.33 s), validation 1 was `verifier_rejection` at
stage `verification` (receipt `DISPROVED`), feedback classified it
`mathematical_counterexample`, and the diagnostic re-run reported
`fusion PROVED`, `braided DISPROVED`, first failing equation
`(a,b,c,d,e,g)=(1,1,1,1,0,0): residue=-2` (diagnostic CPU 0.018 s). The
model's version-2 rationale solves that hexagon in the described
convention (`i·x·i = x²`, hence `x = -1`), replaces the single explicit
associator by `-1`, retracts the injected assumption and links the revision
to `v0001/0001`. Version 2 executed, validation 2 was
`verifier_positive_identity_terminal` with identity
`SP2-sha256-ba272d07…` (first observed in the run), and the worker qualified
version 2 with no limitations; version 1 stays readable and unqualified,
nothing was revoked, and the e2e's lineage rule (one method, the rejected
experiment diagnosed with a bound first failing equation, a descendant
version qualified) held. This session shows the mechanism only; it is not
research evidence about any category.

### 4.3 Reuse session on a fresh input

Fourth invocation, session key `method-development-reuse`, launched with
`--method-roots` naming the kept root of the natural session (its
`method-experiments`, `validations` and `worker` directories); passed in
109 s with one approval. The model called `list_methods` (one available
version: `cyclic-quadratic-carry` v1 with qualified inputs `(2, 1)` and
`(3, 1)`, listed only after the worker recomposed the frozen program,
recomputed the rule from the root's ledger and reopened both bound retained
roots), applied it on the fresh input `{n: 4, k: 1}` (charged as one slot;
the e2e independently checked the input against the qualification records
of the authorized roots), and validated the written candidate to
`verifier_positive_identity_terminal` with identity `SP2-sha256-1a5f326c…`,
first observed in that run; its retained parameter carries the origin
`reused-generated-method`, the version id
`method-version-sha256-eac7cba6…` and the exact input. No method was
proposed in the session, nothing was copied into trusted source, and the
reuse record names the root by name and qualification digest only.

## 5. Evaluation against a deterministic baseline

Two accounted runs (`--mode run`) on this date, same route, model and
effort, read by `scripts/dsh_yield_report.py`:

| run | program | ruleset | slots used | candidates | terminal positive | distinct identities | duplicates | failed executions | wall s | verifier CPU s |
|---|---|---|---|---|---|---|---|---|---|---|
| deterministic baseline | `finite-symmetry` | `deterministic-v4-bicharacter-enumeration@v1` | 4 of 4 | 4 | 4 | 1 | 3 | 0 | 69.8 | 0.0 |
| method development (final code) | `method-development` | `dsh-generated-method@v1:cyclic-quadratic-carry@v1` | 3 of 6 | 3 | 3 | 3 | 0 | 0 | 270.1 | 0.0 |

The method-development run proposed one method (`cyclic-quadratic-carry`:
pointed braided Z_n from a quadratic form with the carry associator, domain
`2 <= n <= 4`, `0 <= k <= 7`), executed it on `n = 2, 3, 4` with `k = 1`,
validated all three candidates to terminal identities
(`SP2-sha256-ba272d07…`, `SP2-sha256-e5a37712…`, `SP2-sha256-1a5f326c…`,
all first observed in the run) and was qualified by the worker for that
domain with no limitations and no revocation. The baseline's four V4
bicharacter candidates all validate but collapse to one identity. The
verifier CPU is reported as zero because these rank-at-most-4 pointed
presentations run in the Python exact domain inside the worker process;
wall time is dominated by model turns. Rows are not comparable across
method labels; this is one observation, not a share decision, a coverage
claim or a novelty claim (the three identities are distinct within the
scanned runs only).

## 6. Environment on this machine

Interpreter: the conda environment `instrMCPdev` (CPython 3.11) with
`python-flint==0.9.0` and `python-sat` added; the repository's 3.12 pins are
not all matched and `check_environment.py core` reports that, while every
G1 suite named here passes. Julia 1.12.6 through juliaup with the pinned
`prototype/jl` manifest instantiated; the exact-core gate passes. Pinned
dsh CLI `0.1.2-rc.1`; bundle built; the vitest suite passes 57 of 58 with
`PYTHONPATH=prototype` exported (the one failure is the pre-existing
numerical `collect` composition smoke on this machine, unchanged by this
work). The relay behind `relay-openai` returned "servers are currently
overloaded" twice during the afternoon; such a turn ends a session without
any tool call and is reported by the e2e as `model_idle_without_outcome`.

Round three review verdict: "ship after the listed small fixes" (six P2
items: a sibling program's validate verb bypassing reconciliation in free
exploration, the raw presentation persisted before the local-path refusal,
reused rows merged across roots in the yield report, the yield report's
outcome precedence, the natural e2e accepting a revoked qualification, and
the status paragraph ahead of this report). All six are applied (decision
94 and this report); the focused suites, structural checks, the ordinary
gate and vitest were re-run afterwards.

## 7. Artifacts (machine-local work storage, not committed)

- e2e report roots under `$AUTOTQFT_WORK/dsh-runs/e2e-reports/`:
  `issue45-20260917-143030` (pre-review code, 3 of 3 passed),
  `issue45-r2-20260917-151729` (natural passed), `issue45-r3-20260917-153642`
  (injected passed, section 4.2; natural relay overload),
  `issue45-r4-20260917-154515` (natural and reuse passed, sections 4.1 and
  4.3; kept method root under `method-roots/method-development-natural`);
  each holds `e2e-report.json`, the worker ledgers by session key and the
  screenshots.
- accounted runs under `$AUTOTQFT_WORK/dsh-runs/`:
  `issue45-baseline-deterministic-20260917-143505` (baseline),
  `issue45-method-development-20260917-144059` (pre-review code, 3 terminal
  identities, qualified), `issue45-method-development-r2-20260917-151852`
  (final code, section 5).
- review transcripts: the three Codex outputs were kept in the session's
  temporary directory only; their findings are summarized in section 3 and
  the decision log.

## 8. Nonclaims

The method the model wrote is research material inside its run root. Its
qualified version is available only to sessions that name that root. No
family coverage, novelty, general correctness or efficiency claim follows
from the retained identities; a counterexample refutes the method on one
input only; unresolved, unsupported, contract-rejection, ingestion and
resource outcomes are not mathematical statements.

## 9. Bound original negative feedback — 2026-09-19

The synthetic control retained with the independent-coordinate review exposes
a scope error in feedback, not category acceptance. A structurally valid
DISPROVED receipt for another subject is correctly refused by the finite-
symmetry verifier wrapper, but the worker and method feedback parse its human
error text as a mathematical counterexample to the current input. No actual
historical research run is shown to have encountered this injected condition.

Implementation `0c1d11bd` separates receipt integrity, role, scope, subject,
proposition and route from a matching exact outcome. Only the latter can carry
the original execution through the failure path. The existing closed-object
writer preserves that execution before rejection; no new schema, duplicate
verification, cache or current-code lock is added. The worker reports the
typed outcome and receipt only after reopening this attempt's evidence and
checking it against the rejected execution. Failed, missing or substituted
negative evidence remains unresolved. DISPROVED, INPUT_INVALID and operational
nonresults retain different meanings. Positive category/identity behavior and
all mathematical implementations remain unchanged.

Method feedback reads the original kernel's first failure, using the existing
completion presentation-reference function and selected validation ordinal.
It does not recompute the category. The diagnostic summary remains non-proof
material and identifies the original verification root. The initial new read
controls expose the old diagnostic's hand-built presentation ID: it happened
to work for a new verifier call but did not name the completion's original
subject. Reusing the public reference function fixes the binding; no comparison
is relaxed. Historical experiments without the new negative evidence use
their producing revision, without invented attachments or DB rewriting.

All **104 worker, method, category-input and handoff tests pass in 15.68 s**,
RSS **160,612,352 bytes**, zero swaps. Added controls distinguish valid bound
negatives from wrong subject/profile/route, malformed role/scope/nonclaims,
message-only errors and operational outcomes. Real complete negative evidence
survives read-only feedback with verifier/subprocess entrypoints poisoned.
A rank-two negative cannot refute the rank-three candidate; failed and no-op
evidence writers cannot supply mathematical feedback. Original files remain
unchanged, a true later pentagon failure revokes the method qualification, and
the corrected method still qualifies on the complete positive output.

A separate matched full loop uses actual confinement and a scripted proposer:
positive category, qualification, later pentagon failure, revocation and
feedback. Frozen `e531c8dd` and `0c1d11bd` preserve all **10,075 scientific
comparison bytes**, including complete positive/negative inputs and kernels,
positive identity output, dispositions and exact failure details. Verifier
calls decrease **3 to 2**. Whole-process times are **0.84 /0.90 s**, peak RSS
**95,862,784 /97,140,736 bytes**, zero swaps; feedback itself takes about
**0.009835 /0.009178 s**. This pair does not establish a full-path speedup:
retaining original negative evidence is an additional scientific obligation.
It is not a model-usefulness experiment or an independent-verifier claim.

Full **G0/G1 passes in 329.21 s**, RSS **2,733,408,256 bytes**, zero swaps,
on the same frozen candidate. Its single expanded checkout was reused
sequentially and is now removed after terminal/process/open-file checks,
recovering approximately **109 MiB**. The worker and sole watcher are closed;
both source revisions remain reachable in Git. The shared environment and
completed DBs are unchanged. `WORK/theory-negative-feedback.65Cax7J8` retains
**696 KiB** of complete comparisons, drivers, logs and a lightweight baseline
for the next source-reference review. Disposable episode directories clean up
on exit. The next baseline checks all 3,848 policy assignments in 0.32 s; it
does not independently authenticate external sources or prove categories.

Self-review: this correctness repair adds **117 executable lines**, including
**74 test lines**, and no files. Census is **526 /237,564** (181 live /73,591;
344 claim-scoped /163,856; one historical /117). It is not P1-R contraction or
whole P1-A completion. Actual receiver `cd240642` is not modified or declared
to have accepted this repair; its five existing public-category receiving
scopes remain pending. Next review the complete source-native reference input
consumer, preserving source semantics and all record/rank/N denominators.

## 10. One typed outcome rule for method reporting — 2026-09-19

Implementation `1072871c` closes a downstream omission from section 9. The
yield report still parsed `DISPROVED` from human rejection prose: changing a
real negative's wording lost its counterexample classification, while typed
invalidity or missing original receipt/root references could be counted as
counterexamples. The actual worker's scripted positive, qualification, later
pentagon failure, revocation and feedback episode reproduces four such
disagreements. Its host manifest is a labelled test fixture, not a real model
observation or a TypeScript-host E2E. No historical-run misclassification is
claimed.

One public `method_development.candidate_outcome` now serves feedback, method
qualification/reuse and reporting. It preserves the worker's rule across all
validations; an exact rejection is not displaced by a retry or positive
identity. Reporting only maps the existing classes to column names. The prose
regex and second classifier are removed, without a compatibility wrapper,
new schema, source lock or repeated verifier. Recorded outcomes remain
operational accounting, not a fresh mathematical verdict. The report also
distinguishes current original-evidence diagnostic reads from historical
re-verification CPU. Documented commands use the existing project environment.

New regression controls fail eleven assertions before the correction, then
pass while preserving experiments, failures, method versions, identities and
cost. All **65** affected report/allocation/worker/method tests pass in
**8.428 s** (8.72 s whole process), RSS **133,693,440 bytes**, zero swaps. The
first combined test invocation omitted `scripts` from its module search path;
the resulting thirteen import errors disappear with the correct launch
environment. No production behavior or assertion was weakened to fix that
test invocation.

The matched full episode on `a463f278` and `1072871c` preserves **10,075
scientific bytes**, including full inputs, positive/negative verifier kernels,
positive identity and failure details. All six report cases agree with the
worker after the repair, and every case preserves its two experiments and
one positive identity. Reporting changes none of the **45** original proof
files or the selected ledger bytes and succeeds with verifier/process creation
forbidden. Both runs make exactly **two verifier calls**. Whole-process costs
are **0.89 /0.83 s**, RSS **98,500,608 /98,582,528 bytes**, zero swaps; these
short measurements establish no general speedup. Confinement is actually
available. All completion, verification, identity, backend/native and fixture
source outside the classification owner remains byte-identical.

Frozen `1072871c` passes full **G0/G1 in 311.72 s**, RSS **2,819,768,320 bytes**,
zero swaps. The source was reused from the preceding refinement unit; after
terminal, clean-tree and open-file checks its **109 MiB** checkout and empty
staging are removed. Both source revisions remain Git-reachable. Compute and
the sole watcher are closed; shared environment and original DBs are unchanged.
`WORK/theory-method-yield.8O0XeJAA` retains **668 KiB** of complete comparisons,
drivers, metrics, red/failing-launch evidence and full logs; the preceding
refinement unit retains **436 KiB** after releasing the shared source. Neither
unit has an outstanding receiver dependency on a temporary path.

Self-review: production shrinks **15 lines**, tests add **26**, so this repair
adds **11 executable lines /zero files** overall. Census is **520 /234,797**
(181 live /73,576; 338 claim-scoped /161,104; one historical /117), still far
above **300 /120,000**. Matrix polynomial reconstruction and canonical-SAT
proof replay remain genuine independent capabilities, not deletion targets
inferred from size or call counts. Next review the complete generic scalar
producer/witness/verification responsibility for obsolete strategy plumbing
and justified language boundaries, preserving all equations, strata and
certificate premises. This does not restart closed R4 or model experiments.
Receiving owner `cd240642` and the five pending public deliveries are unchanged;
method qualification, actual receiving and publication remain separate.

## 11. Complete selected manifest intake — 2026-09-19

Implementation `74f51c34` corrects the shared run discovery used by yield
reporting and allocation. The old parent-depth limit silently omitted deeper
selected runs; overlapping/repeated roots and symbolic aliases could count one
physical run more than once. A controlled two-run comparison reproduces five
failing cases before the repair. This is a demonstrated selection/accounting
defect, not a claim that a historical model experiment was misreported.

The existing finder now traverses the selected tree without a depth cutoff,
resolves manifest paths, and returns their sorted set. A manifest still marks
a run boundary: its artifact subdirectories are not additional runs. An
explicit nested run root may select that run separately. Distinct copied
directories are not deduplicated by content or record identity. No manifest,
ledger, verifier, worker, constructor, scientific output or original evidence
is rewritten; no identity/hash lock or new launch framework is introduced.

The regression compares complete reports, allocation metrics/decisions and
skipped records for parent-only, overlapping, repeated, aliased and reordered
roots. One run is five directories below the selected parent. The deterministic
arm has four occurrences of one identity; the model arm has four different
identities, so omission or duplication can change the allocation. Boundary
pruning and explicit nested selection have their own control. Every original
JSON byte remains unchanged. An intermediate implementation found all runs
but changed report record order; canonical path ordering fixes that mismatch
without excluding output fields from comparison.

All **67** affected report/allocation/actual-worker/method tests pass in
**9.108 s** (9.41 s whole process), RSS **138,985,472 bytes**, zero swaps.
These include actual confined method execution, not a new model experiment or
a TypeScript-host E2E. Combined with the C4 contraction, frozen `74f51c34`
passes full **G0/G1 in 315.16 s**, RSS **2,732,883,968 bytes**, zero swaps.
This repair adds **45 executable lines /zero files**, including 42 test lines.
The combined census and completed source/staging cleanup are recorded in the
[C4 qualification](theory-execution-owner-contraction-2026-09-15.md#retire-the-historical-c4-strategy-portfolio--2026-09-19).
The retained `WORK/theory-c4-strategies.E7PSifO5` includes the initial failing
controls and focused-test metrics; it has no outstanding temporary dependency.

Scope remains manifest-based. A launch interrupted before its terminal
manifest, a malformed/unreadable record, distinct copied run directories and
whole provider/research cost are not resolved by deeper traversal. The existing
host writes `launch.json` before the accounted task and its run manifest last;
the next intake review should use those actual boundaries and keep missing
accounting explicit, not invent zero cost or start a new supervisor. No new
scientific verdict, model advantage, family coverage or receiver acceptance
follows from this repair.

## 12. Account for recorded launches before their terminal — 2026-09-19

Implementation `d821ec61` extends the preceding intake through the host's
existing `launch.json` boundary. The real host records launch before execution
and writes the terminal manifest last. Discovery previously omitted a selected
launch with no terminal, and reporting skipped unreadable manifests. Such an
omission could make allocation appear favorable. Five controlled failing
subcases reproduce the defect; this is not a finding about a historical model
experiment or proof that an unfinished launch has crashed.

The shared finder now returns expected manifest paths for both recorded
launches and terminals. Either file marks a run boundary; explicit nested
selection remains possible. Known web-only launches without a terminal are
not one-shot observations. For allocation, a valid launch naming another
program is unrelated; malformed or unknown launch metadata remains an explicit
gap, not a reason to discard the observation. Missing selected root directories
are errors. Existing depth/alias handling and deterministic ordering remain.

Reports expose selected-run count, terminal-intake completeness and unaccounted
paths/reasons alongside the existing groups. Allocation with a relevant gap
stays in calibration rather than using a favorable incomplete comparison.
Missing cost is unknown, not zero. No manifest is synthesized, and no original
launch, worker ledger, scientific result or database is rewritten. No live
job query, supervisor, version lock or additional run-record protocol is added.
Terminal-intake completeness is not worker success, whole-cost availability
or scientific completeness; a launch leaving no record is still undiscoverable.
Physically copied directories are not deduplicated by content.

All **70** report/allocation/actual-worker/method controls pass in **8.427 s**
(**8.72 s** whole process), RSS **138,870,784 bytes**, zero swaps. They cover a
previously model-favorable comparison, missing/malformed launch metadata,
unrelated programs, web runs, nested staging, explicit nested roots, missing
input roots and complete JSON/text reporting. Original bytes remain unchanged.
The actual confined worker executes in these controls; no TypeScript-host E2E
or model experiment ran. The test root is canonicalized for the platform's
temporary-directory alias, matching the existing public path contract.

This repair adds **107 executable lines /zero files**: 36 production and 71
test lines. It does not close whole provider/research cost accounting or prove
model usefulness. Combined-source qualification, work-unit storage disposition
and the full-repository self-review are recorded in the
[witness qualification](theory-execution-owner-contraction-2026-09-15.md#lift-known-targets-without-a-second-discovery-basis--2026-09-19).
The original failing controls, full focused log and metrics remain at
`WORK/theory-launch-accounting.vgsAyl0V`.

## 13. One complete read per selected method result — 2026-09-19

Implementation `38fcdd0f` follows a whole-consumer review from proposed source
and confined execution through validation, feedback, qualification, revocation,
conclusion and authorized fresh-input reuse. Generated code remains untrusted;
every new emitted candidate still crosses ordinary exact verification and
identity. No constructor, equation, verifier, identity domain, confinement or
proposal-budget rule changes. This is a scripted qualification, not a model
experiment or a claim of new categories or general method correctness.

Three avoidable operational costs were found:

- Method qualification called both public `reopen` and `inspect_retained_result`
  for the same retained root. Inspection already performs the full fresh
  evidence transaction; the earlier summary is only a comparison hint.
- Applying one named version first checked every qualified version in its
  authorized root. It now selects that method/version before proof reads.
  Listing still checks every advertised version; the selected version still
  rechecks all its experiments and bound original evidence on each request.
- `METHOD.json`, the method index and `CONCLUSION.json` duplicated mutable
  worker-ledger state. Production reporting, the manifest and reuse consume
  the ledger, frozen versions and qualification evidence, not these mirrors.
  Their writes are removed. Source/kit/program bytes, statements, rationale,
  full experiments, `QUALIFICATION.json`, conclusion prose and reuse evidence
  remain. Old mirror files are neither read nor rewritten.

The qualification digest now uses the same captured bytes that were parsed,
not a second path read. This binds the observed operational record; it adds no
current-code lock or persistent checked-result cache. Exact method/input
binding and all existing damaged-source/record/evidence refusals remain.

The complete comparison drives eight methods through sixteen frozen versions,
sixteen initial positive outputs, a later bound pentagon counterexample and
qualification revocation, an explicit conclusion, complete listing and a
second session's two fresh outputs. Repeated inputs, revoked and missing
versions are refused; an out-of-domain input remains a charged typed nonresult.
All public responses, complete category data, method/input bindings and ledger
state agree over **568,979 comparison bytes**, excluding only six measured
operational cost fields. The **18 complete N/F/R occurrences** include repeats;
they are not eighteen distinct categories or a model-yield observation.

| Complete phase | Evidence transactions before / after | Seconds before / after |
| --- | --- | --- |
| Development, validation, qualification, revocation and conclusion | 892 /454 | 11.220 /6.834 |
| Full listing | 30 /15 | 0.313 /0.167 |
| Selected reuse, both validations and feedback | 32 /3 | 0.734 /0.419 |
| Complete refusal/unsupported-input sequence | 120 /2 | 1.268 /0.025 |

Whole process cost is **14.15 /8.05 s**, peak RSS **103,989,248 /103,235,584
bytes**, zero swaps. The two reused outputs still incur their ordinary positive
validation reads; the saved transactions concern redundant or unrelated
evidence. The fixture writes ten fewer status files (**1,107 /1,097**, before
comparison/metric files). This is an operational full-path gain, not an algebraic
speedup or a general timing guarantee.

All **56** affected actual-worker, presented-scalar, method-loop and yield-report
tests pass in **9.297 s** (9.62 s whole process), including real confinement,
source/record remint attacks, typed execution failures and original negative
feedback. The first focused run exposed one stale test reading the removed
index; it now checks the same revocation in the persisted worker ledger.
That failed run is retained, not labelled passing. A separate public read of
the original sixteen versions agrees completely, with fifteen available and
one revoked, while subprocesses, method execution and category reconstruction
are prohibited. All **1,109 original test files /18,027,350 bytes** remain
unchanged; the read takes **0.206 s**. Existing databases are untouched.

The test-inclusive executable delta is only **three lines removed /zero files**:
fourteen production lines removed and eleven test lines added. This qualifies
a named P1-A consumer-cost repair and retires redundant operational state; it
earns no material whole-repository P1-R contraction claim. The source census is
**509 files /228,691 lines** (181 live-core /73,202; 327 claim-scoped /155,372;
one historical /117), far above the 300 /120,000 ceilings.

Frozen `38fcdd0f` passes full **G0/G1 in 320.12 s**, RSS **2,905,440,256
bytes**, zero swaps. The original public method read passes again in **0.201 s**
with the same complete output and unchanged bytes. All owned computation and
observation is closed. The clean 112-MiB expanded checkout, both ended
20-MiB-on-disk short-test trees and the empty gate staging directory are removed
after terminal, source-cleanliness, open-file and receiver-dependency review.
The original 1,109-file evidence is preserved byte-for-byte in
`original-test-evidence.tar.gz` (**4,146,801 bytes**), checked against every
original file before cleanup; the duplicate new-run evidence is not retained.
This is one recoverable test-evidence set, not a new category database.

`WORK/theory-method-consumer.CiRHli1p` retains **4.8 MiB** of necessary original
test evidence, complete comparison, metrics, drivers and passing/failing logs.
The archive includes the full original comparison and before metrics; after
metrics remain beside it. Extract it into a fresh temporary directory to use
`reopen.py`; reproduction uses the retained `compare.py` and Git-reachable
baseline `dcf0ab7b` or implementation `38fcdd0f`. The qualified environment is
reused, not copied. No receiver depends on removed paths. Existing databases,
original research proofs and other-owner work remain untouched. No model,
inherited R4 task, subagent, receiver mutation or remote operation was started.

Self-review keeps the whole P1-A/P1-R goal active. The current method cost gap
is closed, but its tiny source delta cannot substitute for whole-owner
contraction. The next review covers three-source provenance/intake and its
actual consumers, while required P1-A receiving remains pending. Read-only
receiver observation at `f359dda8` still lists all five theory interface scopes
as unaccepted; unrelated numerical changes do not accept this delivery.

## 14. Full supported proposer review and explicit selection refusal — 2026-09-20

The review follows the actual program/skill declarations through parameter
selection, shared completion, complete exact verification, SP2 identity,
original evidence and public category input. It reuses the qualified category
and model experiments rather than allocating another exposed model question.
The finite constructor registry and completion dispatch agree on all eleven
advertised families:

| Public family | Parameter denominator |
| --- | ---: |
| Pointed bicharacter V4 | 8 |
| Pointed quadratic V4 | 32 |
| Pointed quadratic Z2 x Z4 | 64 |
| Pointed quadratic Z3 x Z3 | 27 |
| Braided TY V4 | 64 |
| Braided TY E3 | 896 |
| Dihedral representations, rotation order 3 through 12 | 10 |
| Fixed untwisted S3 double | 1 |
| Two S4 tensor constructions | 2 |
| A1/WZW levels 1 through 4 | 4 |
| Fixed SO(5)2 | 1 |

These are **1,109 parameter points**, not distinct categories, newly verified
outputs or a complete family census. Every successful ordinary validation
still requires complete N/F/R, the qualified verifier and identity. Whole
products, full subcategories, direct tensor-closed product selections and
generated methods use that same terminal boundary. Optional construction
groups/modules and double-braiding information do not assert physical symmetry
or a qualified ribbon/unitary/TQFT interpretation. The five already-recorded
actual receiving scopes remain pending; this sender review does not accept
them on the receiving owner's behalf.

The review finds one concrete input-semantics defect. Explicit null selection
fields could silently become omitted selections: for example,
`stacking.propose(subcategories=null)` proposed a default whole product, while
`finite-symmetry.propose(parameters=null)` proposed the first deterministic
point. Ordinary category verification was not bypassed, but the request's
method and failure accounting could be replaced by a different proposal.

Local implementation `a10e93ef` rejects non-list selection fields at the two
existing verb boundaries, before reading retained parents or writing a
candidate. It introduces no schema, adapter, cache or second validation
framework. Existing omitted/empty-list deterministic conventions and valid
explicit choices are unchanged. The public worker retains invalid-request
errors without creating candidate or validation rows.

The new regression first fails on all four serving programs on the original
implementation. After the correction, **60 malformed requests** (null, empty
string, object and Boolean across the advertised selection fields) are typed
refusals. All **35 worker tests pass in 3.422 s**; whole process **3.54 s**,
peak RSS **129,318,912 bytes**, zero swaps. A separate differential loads the
two original proposal functions from Git `cdeaf23f` against the unchanged
shared dependencies. All responses, full ledger and candidate/parameter files
for **75 valid proposal occurrences** agree over **213,443 bytes**, with no
excluded fields. It covers every family and program alias, omitted/empty
selection, repeated first/last source points and the three composition choices.
Its **0.46 s** is qualification cost, not a claimed performance improvement.
Mock permitted parents in that proposal-only differential are not new category
proofs; ordinary complete verification remains separately qualified.

Frozen `a10e93ef` passes the complete ordinary **G0/G1 in 354.45 s**, peak
RSS **2,793,766,912 bytes**, zero swaps, including ordinary complete categories,
method execution, matrix equivalence and native C4. This is a gate result,
not a new scientific milestone or proof of general method usefulness.

Evidence is in `WORK/theory-proposer-review.KDVLyPVD` (**448 KiB**): the
differential and gate drivers, original passing controls, expected pre-fix
failures and corrected/final logs. Temporary proposal trees are removed on
exit. After the worker returned, its one passive observer closed; clean-source,
open-file and receiver-dependency checks preceded removal of the **113-MiB**
expanded Git checkout and empty staging directory. Both actual source commits
remain Git-reachable, and the qualified environment was reused, not copied.
No receiver depends on removed material. No model, old R4 computation,
subagent, receiver edit, database rewrite or remote operation is involved.

Self-review: the executable change adds **27 lines /zero files**, leaving
**508 files /227,724 lines** (181 live /73,250; 326 claim-scoped /154,357;
one historical /117). It fixes scientific request accounting, not mathematical
capability or material P1-R contraction. The whole goal remains active. The
next owned P1-R review concerns the whole generic-completion mathematical
consumer, not another input helper or another replay of closed model questions.

## 15. Direct complete-data versus formula — 2026-09-20

Predeclared plan, prompts and complete evidence:
`WORK/theory-complete-data-study.GJx7yk`; executable source `1a4bccdb`.
The finite question fixes labels `1,x`, `x*x=1+x`, and the two exact phases
`R(x,x;1)=exp(2*pi*i*nu/5)`, `nu=2,3`. Every candidate must contain all
**5 N /5 F /2 R** coordinates under the existing strict-unit convention.

Independent local-login `gpt-6-astra/max` sessions use the existing
method-development program, with six total execution/validation slots and
three versions available per arm. They receive the same scientific question
and normal kit/conventions, only their own feedback and pretrained knowledge;
no source records, retained parents, previous methods or cross-arm answers.
This familiar family is not held out from training. The strong operator floor
freshly generates A1 level three, restricts the full parent to labels 0,2 and
uses opposite braiding for the other phase. Its constructor access differs
from the model arms; no equal-information causal comparison is claimed.

| Arm | Complete targets / distinct identities | Versions / execution slots used | Whole process |
| --- | --- | --- | --- |
| Direct complete literal tables | 2/2; two identities | 1 /2 | 243.93 s |
| Fully specified formula/program | 2/2; two identities | 1 /2 | 233.16 s |
| Fresh deterministic floor | 2/2; the same two identities | operator construction | 32.98 s |

Both model arms have no failed candidate, repair, duplicate or unresolved
result. Source inspection confirms the literal arm stores two complete exact
dictionaries and only selects/deep-copies them; its 2,713 source bytes and
literal outputs agree. The 1,321-byte formula arm specifies the same F
radicals, with braiding `zeta5^nu` and `zeta10^(5-4*nu)`; the kit expands
these determined values. Neither calls a coherence solver or fills an unknown
coefficient. All branch/root choices are explicit. Neither run requests the
separate reusable-method qualification, so both qualification flags remain
false; complete-category validity does not imply a qualified general method.

Each episode records twelve model requests. After deduplicating session usage
by turn/step, direct-data reports 23,636 noncached input, 88,576 cache-read and
5,442 output tokens (117,654 total); formula reports 33,766, 68,864 and 4,527
(107,157 total). These are provider-reported counts, not hardware compute or
billed cost. Driver spans are 236.395/226.308 s; complete validation spans use
29.802/29.229 CPU seconds. The manifest's historical `verifier_cpu_seconds`
field measures child CPU across validation, including identity/retention
children: it is not a pure pentagon/hexagon timing. Whole peak RSS is
1,364,148,224/1,365,966,848 bytes, versus 1,366,425,600 for the floor; zero swaps.
All tool calls, including the expected denied policy canary, remain recorded.
These tools-on loop times do not measure the minimum possible cost of a
single tool-free literal-data response. No model superiority follows.

The floor's initial harness invocation passed an absolute candidate path to
an API requiring a relative name. It failed before verification in **3.15 s**;
its inputs, log and failed driver remain. The corrected attempt uses a fresh
root and includes a fresh constructor call. This harness failure is neither a
model failure nor a mathematical negative, and its cost is not discarded.

All six complete presentations match their required fusion rule/phase and
same-phase floor identity. Independent native C6 checks **six F /seven R**
occurrences, including one intentionally zero R. Every positive proves and
the bound negative is **DISPROVED**. Independent work takes **6.687 s**; whole
comparison/public-read process **7.80 s**, peak RSS **1,033,256,960 bytes**, zero
swaps. The actual lattice-task preparation and worker read agree with the full
public export for all six inputs, with process creation forbidden during reads.
All **78 original files /259,028 bytes** are unchanged. This sender-side check
does not claim receiving-owner acceptance or microscopic realization.

No new runtime code, family, agent framework, current-code lock, API key or
source/environment copy is added. The existing inactive checkout and a
lockfile-matching environment are reused. All workers and their one-to-one
observers close. Twelve temporary task/receiver directories are removed after
process/dependency checks; original category data, input/code, complete model
records, independent evidence and failures remain in the **8.1-MiB** work
root. The checkout is temporarily reusable, not a permanent second repository.

Self-review: this closes the finite direct-data question with positive
feasibility and no demonstrated speed/yield advantage. It does not change the
**502-file /226,443-line** census or close whole P1-A/P1-R. Default allocation
retains the deterministic floor and only justified new model questions;
there is no repeat of these exposed inputs to seek a better score. Next
owned implementation returns to whole-responsibility P1-R contraction and
outstanding actual receiving, not a new toy family or another small metadata
repair. The approximately 32-GB time-first mathematical/performance review
continues on complete paths; these small inputs establish no general cost bound.

## Bounded research results without a category carrier — 2026-09-21

Over `1b5b756d`, the existing method-development statement can declare
`untrusted-research-report` and omit the category-only `max_rank`. Its same
confined `construct(parameters)` entrypoint returns one bounded JSON object.
The existing collector validates finite JSON and privacy, retains only
`report.json`, and records its size as `research_report`. No candidate, proof,
identity, category-method qualification or qualified cross-session reuse is
created. Revision and repeated in-run research use the existing verbs.
Feedback loads a single explicitly selected report; default feedback exposes
metadata rather than every body. Unavailable/corrupt data remain diagnostic
nonresults, and even a report's `claimed_verdict` stays inside an explicitly
untrusted payload. No new runner, evidence schema, current-code lock, extra
source checkout or output collector is introduced.

The selected Python calculation counts the full nonunit associator-coordinate
workload of the rank-11/multiplicity-9 affine fusion tensor. Its result agrees
with the existing complete matrix-coordinate owner; it is a workload study,
not category construction or a verifier replacement. Exact data, timings,
malformed/null/private/non-finite/oversized output, bounded original reads,
qualification refusal and absence of candidates are exercised. A native
Nemo polynomial-GCD calculation uses the same report consumer under the
existing Julia grant. Neither study calls a model or claims new mathematics.
The yield consumer counts returned analyses separately: no category yield and
no false failed-execution count. All 24 yield/allocation controls pass. Their
first invocation as package tests lacked the standalone scripts' import path;
rerunning their actual entrypoints passes without a source workaround.

The runtime skill is updated in place with both certificate and report
choices. Its supplied quick validator cannot import PyYAML in the selected
environments; the existing Ruby YAML parser validates the frontmatter, and
manual semantic review checks the actual advertised verbs, limits and
non-authority boundaries. No dependency is installed for this document check.
All **19 method/confinement/native tests pass in 582.85 s**, peak RSS
**1,915,043,840 B**, zero swaps, including existing complete matrix proofs,
selected equivalence, qualification/revocation and fresh-session reuse. The
source/environment in `WORK/theory-primary-owner.4lMDO0` were reused;
`research-output-qualification.log` retains the result. The ended compute and
observer are closed, and temporary method roots self-clean. Final manifest
description changes do not alter the protocol and receive focused advertisement
checks: all five pass. The first expanded description exceeded the existing
manifest length limit; shortening it fixes the refusal without widening that
limit. The selected remote main remains `909131bb`, already contained.
No remote publication, formal receiving or model advantage is claimed.

Self-review: this is the planned research-result consumer, not a new research
framework or physical contraction. It adds 144 executable lines, no files:
**471 /219,503**. A location-based census counts about **138,700 implementation
lines before tests**; tests alone cannot explain or solve the P1-R gap.
This is not a proof that all current source must remain. No long identical
Python implementation functions were found by a bounded structural scan;
semantic duplication and obsolete responsibilities still require whole-owner
review. Keep the approved ceilings and actual downstream receiving open;
do not delete unique mathematics or independence merely to meet the census.

## Launch-scoped complete high-multiplicity intake — 2026-09-26

Source `405f7b59` closes a demonstrated method-interface gap, not an optional
new case or a new verifier. The original complete near-group rank-18,
maximum-multiplicity-17 N/F has **341 N /118,101 F /0 R**, occupying
**63,509,155 bytes**. Its exact values reach polynomial degree **128** and
integer width **393 bits**. Even with adequate existing output-byte allocation,
the method's fixed degree-64/256-bit preprocessing refused this supported data
before candidate admission. The default 1-MiB output allocation also needs
an explicit increase; these are separate resource checks, not invalidity of
the category.

The existing launch-owned `AUTOTQFT_METHOD_EXECUTION` now optionally declares
positive integer `max_literal_degree` and `max_literal_bits`; omission keeps
the original 64/256 defaults. One intake owner applies the selected values to
F/R, splitting bases, coefficient coordinates and near-group source inputs.
`describe.limits` exposes the effective values and the exact-literal guidance
no longer advertises the defaults as permanent capability ceilings. Method
source, a tool call or reuse from another run cannot raise the launch grant.
The complete canonical-value, coordinate, verification and retention owners
are unchanged. No wrapper, schema, second verifier, cache or source lock is
added. Input bounds are not a wall-time guarantee for exact algebra.

Twelve focused controls pass in **0.661 s**, including actual confined Python
execution of Vec(Z3) in a rational basis with coefficients wider than 256 bits.
Default intake refuses it; the selected grant reaches ordinary complete
verification, SP2 identity, retained proof and public category export. A
reducible degree-200 polynomial still fails canonical intake under a degree-256
grant. Later source reuse under default limits is refused, rather than
inheriting the producer's allocation. The first development fixture passed a
`Fraction` to an integer-only helper and failed in generated execution; the
corrected fixture supplies numerator/denominator. No runtime workaround or
scientific acceptance rule changed for that fixture failure.

The actual large-input control runs from one immutable source checkout with
the qualified environment. It reads the original proved category through the
authorized retained-root interface, executes a confined pass-through method,
and admits its complete output using degree 128, 512 bits and 96 MiB per-file
output. This is an explicitly known-input transport control, not an LLM study,
construction discovery or fresh proof of the same category.

| Measured stage | Wall time |
| --- | ---: |
| Selected literal/rank bounds on the complete input | 0.264 s |
| Original retained input, confined method, complete parameter and candidate admission | 8.980 s |
| Ordinary complete-parameter passthrough | 5.138 s |
| Complete canonical serialization | 0.291 s |
| Original public category export | 0.396 s |
| Actual lattice-task preparation | 1.267 s |

The confined generation itself takes **0.826 s**, sampled RSS **281,165,824 B**;
the observing parent reaches **1,062,436,864 B** during task preparation.
These are stage/observation costs, not a new whole-proof timing or peak bound.
Every generated complete value equals the original; the actual task/worker
read agrees with the full public export. All **seven original proof files**
stay byte-identical, identity remains uncomputed and no R or physical claim
is added. Temporary input, candidate and task copies self-clean. The unchanged
[original complete proof](source-question-admission-audit-2026-09-11.md#complete-normal-gauge-field-image-binding)
is reused, not reminted: its recorded 695.98-second cost is separate from
this intake qualification.

The full affected method regression passes **42 tests in 1,032.749 s** on
fixed `405f7b59`, including native complete proofs, pair comparison, feedback
and reuse. The separate presented-input/public-category suites pass **62 tests
in 70.492 s**. This is sender qualification, not a full development gate or
independent receiving. The large original's proof is not rerun.

Self-review: this removes a real obstacle to the supported high-multiplicity
research interface. It does not justify another native proof or a sequence
of parser micro-optimizations; the measured intake is small beside the existing
full proof cost. The new source/tests add **100 executable lines**, no files;
this is capability work, not physical P1-R contraction. The coupled storage
responsibility below closes the remaining demonstrated repetition in this
unit. Whole P1-A/P1-R remains open.

### One owner for admitted method output

Source `966cd525` removes the extra experimental `spec.json` for admitted
outputs. The candidate already retains all generated data; a completed proof
owns the exact subject and negative witness. Feedback now reopens that proof,
checking its selected attempt, receipt, profile and outcome, instead of also
requiring a mutable experiment copy. Failed intake keeps its bounded,
nonprivate original output, including auxiliary inputs. No original completed
data, stored experiment or proof is rewritten, and no compatibility path is
added. The native predicates and verifier are unchanged.

Six focused complete-path controls pass in **5.708 s**, covering successful
revision, typed failures, large exact coordinates, selected parent/report
inputs, source reuse and original negative history. Wrong receipt selection
still refuses diagnosis. Malformed auxiliary data are retained for diagnosis
when safe; private output is not retained.

On fixed `966cd525`, the same rank-18/multiplicity-17 transport has identical
complete values and no experimental spec copy. The predecessor's encoding of
that removed copy is **65,368,514 bytes**; this is a source-backed storage
calculation, not a fresh baseline timing. Admission takes **8.887 s**, complete
passthrough **4.901 s**, serialization **0.287 s**, public export **0.380 s**,
and task preparation **1.243 s**. Observed parent RSS reaches **1,179,959,296 B**;
these single measurements do not establish a speedup. All seven original
files and the actual task/worker values remain unchanged.

A fresh complete rank-four/multiplicity-two positive and a whole-F-zero
negative return **PROVED /DISPROVED** through the ordinary method worker in
**40.382 s**, with child peak RSS **2,126,512,128 B**. Both omit experimental
copies. Feedback obtains the original exact negative, public export preserves
the positive complete input and unknown identity, and all **17 completed
proof/result files** remain unchanged. Reads run with subprocess creation
disabled. This is a scoped native follow-through after the storage change,
not a repeat of the 42-test module on the later head.

This successor removes four production lines and adds 23 test lines: net
**+19**, no files. The combined census is **454 /213,788**. Single ownership
improves the chain, but these changes do not deliver material physical P1-R
contraction. Conclude this unit rather than extend it into parser tuning or a
new proof-format project. Later scope needs its own concrete benefit and
receiving. Drivers, results and logs remain at
`WORK/theory-matrix-intake.y3HbuH8r`; temporary inputs/results self-clean, both
workers and observers ended, and the sole clean 92-MiB checkout was removed
after consumers finished. Both actual source commits remain recoverable in
Git. No category DB or original scientific evidence was removed.

## Cross-program matrix research comparison — 2026-09-26

Source `10e7d17c` removes a concrete coupling obstruction in free-exploration:
the shared `compare_matrix` verb required both candidates to have the caller's
proposal-program label, even after full validation. A dispatch-only control
reproduced rejection before the original proof reader. The successor uses the
existing scientific criterion: two same-run complete positive matrix proofs
with the requested N/F or N/F/R profile and intact original construction joins.

The whole path was checked, not only the refusal. Fresh validation stays with
each producer, including method experiment/feedback accounting. Pair admission
and the recorded partition reader accept complete proofs whether identity is
unresolved or already terminal; `_matrix_parent` still rejects scalar/wrong-
profile or mismatched evidence. The existing C7, witness replay, total deadline
and original readers are unchanged. Method feedback reports touching cross-
program comparisons but keeps its own method/version partition denominator and
experiment counts. No new comparator, copied parent proof, origin conversion,
foreign-run authority, schema or identity service is introduced.

Thirteen bounded controls pass in **0.646 s**, including both calling program
names, synthetic positive metadata without proof, unknown/unproved candidates
and producer-owned validation. An initial test-fixture omission of its ordinal
was corrected; it was not a production failure. The two updated runtime skills
preserve their metadata and match the served contract. The optional skill
format validator could not run because the local Python environments lack
PyYAML; no shared environment was changed.

The complete native qualification on fixed `10e7d17c` **passes both NF and
NFR profiles**, in one test taking **592.543 s**, maximum RSS **2,307,407,872
bytes**, zero swaps. Besides the existing A4/GL(2), distinct-pair, supplied-
witness, timeout, damaged-evidence and profile controls, it constructs and
validates a deterministic full subcategory and compares it with a generated
nonabelian-basis presentation. The new cross-program pair is `EQUIVALENT` at
each profile, with complete certificate replay. Recorded pair and finite
partition reads run with subprocess creation disabled; original proof bytes,
candidate/validation rows and method experiment counts remain unchanged.
Fresh validation through the wrong producer and comparison before proof are
refused. This is a multiplicity-two consumer qualification, not a new large-
rank benchmark, independent mathematical implementation or model discovery.

`WORK/theory-cross-program.RZ5ylF/qualification.log` and `exit.status=0` retain
the terminal result. The worker and sole observer are closed. After confirming
terminal status, no remaining consumers and a clean source tree, the 92-MiB
checkout was removed; source is recoverable at `10e7d17c`. About 400 KiB of
launchers/logs remain. Ordinary test outputs self-clean; no original scientific
DB was copied or removed. Later main-worktree changes clarify one accounting
comment and skill wording only; executable behavior is unchanged.

The physical census is **454 files /213,954 lines**, a net **+59 source/test
lines** (two production lines and 57 controls), not physical P1-R contraction.
The unchanged ceiling gap is **154 /93,954**. Whole-owner contraction planning,
actual receiving and the remaining release obligations stay open.

Decision: conclude this capability unit and hand off the bounded delta. Do not
extend it into a new comparison service, global identity project or serial
pair-kernel tuning. Next reconcile the still-unreceived increments and actual
whole-owner replacement plans. The observed numerical documentation head
`c42e8c4b` describes its own qualification/scope; it does not supply a whole-
repository P1-R replacement budget or constitute theory receiving.

## Retained mathematical inputs reach method research — 2026-09-26

Source `30b7e307` over `60100789` fixes a demonstrated research-interface gap:
selecting the original rank-18/multiplicity-17 proof supplied its complete
63,509,155-byte spec but omitted its retained exact coefficient coordinates
and near-group source. The verifier could already consume those inputs, but
the confined method could not select them from that parent.

`input_files` now supplies the existing complete-output shape, `{spec, ...}`,
with directly recorded `splitting_basis`, `coefficient_coordinates` and
`near_group_source` where present. Proof-only inputs use the already reopened
execution; full results use the evidence owner's checked proposal values,
including a constructed basis actually selected by the recorded proof.
Neither path reconstructs absent data, exposes runtime/verdict authority or
changes a completed result. Every new output still receives full verification.
Changed coordinates/gauges require adapting or discarding inapplicable inputs.
The retained false-splitting control also preserves its original invalid basis:
the positive category was proved by the generic path, not by that basis.

This is a deliberate replacement of the earlier bare-spec method-input shape,
not an alias or new schema. Current consumers and instructions are updated;
saved methods expecting the old shape need explicit source adaptation before
fresh execution. Their historical records remain readable. Category exports,
stored result formats, reports and the lattice-input contract are unchanged.

Thirteen advertisement/refusal controls pass in 0.334 s and three retained-read
controls in 0.207 s; the finite-symmetry evidence module passes. The two affected
complete worker tests pass in **350.284 s**, maximum RSS **2,329,051,136 bytes**,
zero swaps. They cover NF/NFR, both retained storage forms, coefficient images,
valid/inapplicable splitting inputs, run/apply, altered F/R rejection, feedback
and actual public consumers. The final instruction clarification preserves all
executable branches; its 12 advertisement controls pass again in 0.214 s.

The original rank-18/multiplicity-17 control preserves all **341 N /118,101 F
/0 R** entries plus the exact near-group source and coefficient coordinates
through real confined execution, complete parameter admission and ordinary
completion. It takes **14.63 s** as a whole process, maximum RSS
**1,123,532,800 bytes**, zero swaps; confined execution is 0.774 s with sampled
RSS 283,590,656 bytes. Seven original files remain unchanged; temporary input
and candidate copies self-clean. These are transport costs, not fresh proof
times or a comparison establishing speedup.

Records are at `WORK/theory-method-input.fkBdHm`. The outer launcher's final
consumer command omitted its data-root argument and exits one after the native
tests and original-input control passed. The corrected consumer invocation on
the same frozen source passed independently; no proof was repeated and the
failed launcher/log remain recorded. Initial ad-hoc N-layout/test-class probe
errors were corrected before qualification, without a runtime workaround.
Five original high-multiplicity category/task/worker reads pass in 7.209 s,
with all 35 original files unchanged and no native execution or source lookup.
No new coherence proof for the large original, model trial, discovery,
performance speedup, independent receiving or full gate is claimed.

The compute and sole watcher are closed; the clean 92-MiB snapshot was removed
after terminal/process/open-file checks. Source `30b7e307` is Git-recoverable;
the log, drivers and results remain, without another category DB copy.

The unit adds 43 executable lines and no executable file: **454 /213,857**.
It improves reusable scientific input access, not physical P1-R contraction;
the whole **154-file /93,857-line** gap and owner-coordinated plan remain open.
The method skill's frontmatter is unchanged and its instructions were reviewed
against the actual consumer. The optional helper still cannot run without
PyYAML; no dependency was installed
or validator pass claimed. Lifecycle, privacy and 73 reference bindings pass.

## Complete method-input publication — 2026-09-26

Source `7c57e174` repairs a reproduced research-loop blocker, not a mathematical
kernel. A failed first write previously left a registered method at version
zero; revision and reuse could leave partial directories that blocked retries.
All six Python/Julia proposal, revision and reuse combinations fail the new
control on `05ac699b`. One small owner-local directory-publication boundary now
stages complete inputs and renames them into place before registration. Failed
publication leaves neither an occupied version nor incomplete method metadata;
existing source, versions and outcomes remain unchanged. There is no new
schema, source lock, generic transaction service or attempt-resume mechanism.
This does not promise crash recovery of an executing method or all filesystem
failures; it fixes publication of method definitions and copies.

Qualification:

- **17 focused controls, 0.718 s**, including all six failure/retry combinations
  and complete scalar/matrix coordinate controls.
- **Eight actual method-loop controls, 1.448 s**: failure/revision, authorized
  reuse, malformed/missing inputs, accounting, expanded experiment numbers,
  conclusions and launch-owned native grants.
- **One real native method-loop control, 97.167 s** (97.47 s total process wall,
  maximum RSS 2,176,270,336 bytes, zero swaps). It performs Julia failure and
  revision, complete multiplicity-two N/F verification, fresh-run reuse and
  verification, immutable producer reads and an exact research-report return.
  The known Rep(A4) input is a qualification control, not model research or a
  discovered category. Unchanged high-multiplicity proof qualification is reused.

The frozen-source compute exits zero. The passive watcher reads the canonical
category events but rejects noncanonical standalone method diagnostic JSON;
the original log retains those native events. Do not mistake that observation
limitation for a computation failure or a passed general watcher qualification.
After terminal, process and open-file checks, the compute and watcher were
closed and their clean 92-MiB checkout removed. Source remains recoverable from
Git; `WORK/theory-method-publication.GFuEtK55` retains 36 KiB of log, drivers and
exit status, with no extra category DB. No full gate or independent receiving
is claimed. The repair adds 87 source/test lines: **454 /213,944**, not a
physical contraction or whole P1-A/P1-R closeout.

## Complete coordinate feedback — 2026-09-26

Source `c8180fc2` closes a concrete high-multiplicity research-loop gap. On
`5b55612a`, incomplete scalar N/F and matrix N/F or N/F/R outputs had no missing
channel diagnostic. Scalar N/F/R alone rebuilt a second expected-key universe.
The focused worker regression reproduces these three absent diagnostics on
that baseline. An inadmissible scalar key was already available in its separate
unexpected-coordinate feedback; moving that key into the owning error message
is a protocol simplification, not a fourth previously missing capability.

The existing category-contract owner now supplies full missing counts and at
most eight missing examples per table. Method intake passes that typed error
through to ordinary feedback. Successful inputs still use full block counts,
without diagnostic enumeration. Inadmissible keys fail their actual bound or
support check; equal table sizes cannot conceal a wrong channel. Explicit
units and required zeros retain their existing semantics. Only diagnostic
display is bounded, never acceptance or the coordinate denominator.

The scalar-only diagnostic, its expected-universe builder, an extra exception
wrapper and the unused diagnostic slot in the resource preflight are removed.
The optional untrusted method kit remains a construction aid. The general
independent dense-coordinate oracle replaces the retired builder's exclusive
test and now checks missing examples for both indexings and both profiles.
No new tool, category format, hash, compatibility path or proof authority is
introduced. Missing-coordinate records contain counts and examples. Invalid
keys instead identify their failed support/index check; the old scalar-only
missing/unexpected set-difference fields are retired. Missing counts are not
computed for an otherwise malformed table before its invalid keys are repaired.

Qualification on the actual changed source:

- 21 focused controls pass in **3.737 s**, including real scalar execution,
  typed failures, reuse, explicit units and actual worker feedback. Transport
  doubles in the bounded matrix intake controls supply no mathematical verdict.
- The contract suite passes **96 independent complete coordinate oracles** and
  **115 off-contract cases**. An empty block requiring `10^32` F and `10^16` R
  entries preserves those full missing counts and streams eight examples;
  it does not materialize a multiplicity-sized iterator pool.
- The real native complete matrix worker control passes in **324.365 s**
  (**324.69 s** process wall, maximum RSS **2,319,106,048 bytes**, zero swaps).
  It includes incomplete NF/NFR feedback, source revision, complete proofs,
  F/R counterexamples, valid/inapplicable splitting inputs, original-evidence
  feedback, fresh method reuse and actual category/task/worker receiving.
- Original rank-18/multiplicity-17 complete input and mathematical attachments
  traverse confined method intake in **14.52 s** process wall, without a new
  proof. A separate process-free check removes the first, last and a required
  zero F entry from that original 118,101-coordinate table in memory; all three
  yield the exact missing coordinate/count in **15.659 s**, leaving source data
  unchanged.
- Five original high-multiplicity result roots pass actual category/task/worker
  readers in **6.62 s** process wall. All **35 original files** remain unchanged;
  reconstruction, proof execution and current-source checks are forbidden in
  that control. Lifecycle, 73 reference bindings and privacy checks pass.

The single frozen native job exits zero. After process/open-file checks, its
watcher and dead compute session are closed; the clean **92 MiB** checkout and
empty scratch directory are removed. `WORK/theory-coordinate-feedback.Wbs3dBUr`
retains about **472 KiB** of drivers, logs, results and exit status; source is
recoverable at `c8180fc2`. There is no extra category DB, new model study,
novel-category claim, full development gate or independent receiving.

Non-test implementation shrinks by seven lines, while stronger tests add 55:
the test-inclusive census is **454 /213,992**, a net increase of 48 lines.
This is a coupled capability/ownership correction, not the still-missing
**154-file /93,992-line** whole-repository replacement plan. Conclude this
diagnostic unit; do not default to further local diagnostic optimizations.

## Recorded nonresult feedback — 2026-09-26

`b3f9f1f8` repairs a different research capability: the existing diagnosis was
restricted to `DISPROVED` outcomes in both `feedback` and `read_method`.
Retained `INPUT_INVALID`, `INPUT_INCOMPLETE`, `UNRESOLVED`, `UNSUPPORTED` and
`IMPLEMENTATION_FAILURE` records consequently lost their exact-stage details
at these interfaces. All five omissions reproduce on `db322412`. This is not
a new verifier or a local arithmetic optimization.

The original receipt/kernel remains the diagnostic source. One shared selector
matches the recorded experiment and validation occurrence; the existing receipt
owner reads the kernel. Current feedback can inspect any retained nonpositive
outcome, and authorized later research reads the recorded diagnosis. Missing
historical diagnostics are not recomputed. No new tool, schema, hash, permission,
acceptance rule or native mathematics is introduced. Only `DISPROVED` can remain
a mathematical counterexample; an unavailable diagnostic changes no verdict.

Qualification:

- The five-outcome injected transport control fails before the repair and
  passes afterward. It exercises real confined proposal execution, receipt
  retention, feedback and an authorized later method reader; the injected
  stages are explicitly not mathematical evidence.
- **22 focused tests pass in 1.528 s**, including the above control, scalar and
  matrix coordinate helpers, ordinary scalar counterexample/revision, recorded
  evidence binding, runtime classification, free-exploration and worker manifest
  handling. Public reads forbid subprocesses and preserve original proof files.
- One native **rank-four/multiplicity-two** method control passes in **35.504 s**
  (**35.82 s** process wall, **2,176,745,472 bytes** maximum RSS, zero swaps).
  A complete known N/F presentation with an inapplicable near-group-source
  artifact returns `UNRESOLVED`. Feedback delivers the original message that
  the source theorem premises did not bind and no generic fallback occurred.
  The scripted proposer explicitly revises its method to omit that auxiliary
  input; ordinary full verification then returns `PROVED`. The old nonresult
  and its original bytes stay unchanged. This is a controlled research-loop
  repair, not a model experiment, new category or new high-rank qualification.
- Lifecycle, the 73 registered reference bindings, 20 privacy self-tests,
  changed-file privacy and diff checks pass. The full gate was not rerun.

The frozen job exits zero and its sole passive observer is closed. The observer
renders the native stages; it also warns about the separate unprefixed method
execution JSON in the mixed log. That display limitation does not change the
native result or its evidence and is not silently counted as a fixed behavior.
After process/open-file checks, the **92 MiB** source copy and empty scratch
are removed. `WORK/theory-nonresult-feedback.1fsJvYwL` retains about **72 KiB** of
launcher, logs and exit status; source is recoverable at `b3f9f1f8`. No extra DB
or active computation remains. Temporary test artifacts have no independent
research claim and are cleaned by the tests.

Non-test implementation has zero net line growth; the two new controls add 69
lines. The test-inclusive census is **454 /214,061**, not P1-R contraction or
whole closeout. Independent receiving and the sufficient whole-owner
replacement plan remain open. Conclude this scoped feedback repair; do not
make another diagnostic optimization or a fresh model study its automatic
successor.

## Generated exact witnesses through the existing comparison — 2026-09-26

The next whole-consumer check reproduced a missing connection: a confined
method could produce an exact gauge as a research report, but `compare_matrix`
accepted only an inline object. Using that output therefore required the model
to read and retransmit every matrix. Source `cab301b2` lets the existing
`supplied_witness` parameter select a report experiment from this run. Its
existing reader supplies the same exact object to the same pair owner; no
new comparator, proof format, artifact store, hash lock or agent role is added.

The report selection must be recorded in this run, readable under its existing
size/privacy contract and exact JSON. Wrong targets, malformed/approximate
data and unavailable reports are input refusals before pair registration.
Both original complete parents, explicit NF/NFR scope, all gauge equations
and certificate replay remain required. A failed witness is unresolved, never
DISTINCT; timeout and runtime failure remain nonresults. Reading the selected
input counts toward the comparison's elapsed budget.

The return-chain review found the full witness repeated in comparison,
feedback and ledger tool responses. Source `4d964adc` uses one response
projection at those three consumers. It preserves outcomes, scope, costs and
proof references; the on-disk ledger retains the actual supplied witness.
There is no new on-disk format or loss of proof data. Completed comparison
reading does not depend on the current contents of the untrusted report.

Qualification:

- Before the change, the report-selection control fails with `WorkerRefused`
  before parent reading. On `4d964adc`, 21 coordinate, admission, report,
  reuse and diagnostic controls pass in **1.482 s**. These include both
  advertised input shapes, exact input refusal, expired input-read budget,
  no authority from synthetic parent metadata and actual ledger projection.
- On frozen `cab301b2`, the existing complete NF/NFR matrix comparison test
  passes in **611.255 s** (611.62 s process wall), maximum RSS
  **1,961,164,800 bytes**, zero swaps. It reuses the complete A4/multiplicity-two
  parents, known fusion-basis change, distinct control, cross-program consumer,
  timeouts and 19 semantic forgery controls. A confined method derives gauges
  from retained N through `input_files`; direct NF and report-selected NFR
  witnesses pass. Noninvertible gauges remain unresolved. Mutating the report after
  comparison does not change the original proof read.
- Current-source `4d964adc` then reads the actual complete NFR supplied-witness
  result through the projected comparison, feedback and ledger consumers,
  with process creation disabled. All **31 original files** are unchanged.
  This qualifies the later response-only change, not a claim that the entire
  native suite or G0/G1 was rerun on that head.

One compute window and one passive observer are closed after exit zero. The
clean, unused **92-MiB** source checkout and empty scratch are removed;
`WORK/theory-generated-witness.PAfK2y` retains **44 KiB** of compressed logs,
status, launcher and the read-only qualification script. Source remains in
Git, the existing environment is unchanged and ordinary tests removed their
temporary categories. No original DB or other session was changed.

This is a reusable program-to-verifier research path, not new category data,
an LLM-yield result or a performance benchmark. The code/test delta adds **122
lines** across existing owners; the census is **454 /214,295**. Whole P1-R's
physical gap and independent receiving remain open. End this capability unit;
do not turn it into a new identity service or automatic pair-search campaign.

## Fixed-NF braiding consumer cost decision — 2026-09-27

The proposed method-level R-on-proved-NF extension is assessed against the
two [actual completion studies](theory-high-multiplicity-receiving-2026-09-25.md#f-actual-completion-research-and-independent-run-accounting),
not a new toy timing or model campaign. Read-only inspection of their original
`worker.log`, `worker/ledger.json` and second-run result under
`WORK/matrix-research-receiving-ui7r2d4v` gives:

| Original run | Full pentagon phase | F invertibility phase | Complete validation call |
| --- | ---: | ---: | ---: |
| `completion-agent-01` | 0.094736 s | 0.088935 s | 32.689 s |
| `completion-agent-02` | 0.090317 s | 0.094404 s | 32.812 s |

Both runs check all 1,846 pentagon entries (including 595 strict-unit
identities), 94 associator blocks and 356 hexagon entries for the same
rank-4/multiplicity-2 input. Each produces one complete positive N/F/R, not a
repeated-many-child search. The second complete research driver takes
408.804 s. The shared coefficient-home observations reach about 8.4 s, but
their nested cumulative events must not be summed as separate phase costs.
They also do not identify work removable by a dependent-R call.

These are historical phase observations, not a current-head benchmark,
complete attribution of every N/F cost or a bound on high-rank verification.
In particular, startup/compilation, uninstrumented work, field preparation
and parent reopening cannot simply be assigned to repeated pentagons.
Even the entire second validation call is only about 8% of that study; its
observed pentagon phase alone is below 0.03%. No material whole-research
benefit from another method interface is demonstrated by these inputs.

Decision: **defer the extension**, retaining the existing qualified dependent
R verifier and full method-output route. Reconsider only for an actual useful
many-child or expensive-N/F workload, or a demonstrated missing scientific
consumer. Such a successor must preserve the exact proved parent/gauge and
complete R checks; changed N/F needs full fresh proof. Do not open a new
coefficient-field optimization from this observation. No implementation,
original evidence, execution grant, model study or receiving state changes.
This closes the conditional cost-selection question at these inputs, not
P1-A/P1-R; current delivery and whole-responsibility replacement retain priority.

## Ledger-owned method attempts — 2026-09-27

The complete attempt consumer on `10c47bdb` has a reproducible accounting
defect: a two-input reuse that retains its first experiment but fails to write
the second input leaves `reuses[].inputs=0` beside one recorded experiment.
The real worker checkpoints that inconsistent state after a verb error. A
separate baseline reproduction fails the second result-metadata write after
candidate publication: two candidates remain beside only one experiment and
zero reused inputs. These are research-accounting failures, not demonstrated
false category proofs.

The repair removes the redundant `input.json`/`result.json` metadata pair.
Current feedback, prior-method reads, yield reports and DSH manifest assembly
already consume the worker ledger, not these files. That existing owner now
records input, typed outcome and reuse count together, for local and reused
methods. Directory, selected-codec and output-ingestion failures return
accounted `ingestion_failure` results through the ordinary tool protocol;
the policy can charge their actual attempted inputs. Invalid requests before
admission still create no experiment or reuse. One per-call ordinal scan uses
both retained attempts and existing directories, avoiding aliasing after a
failed directory creation without adding a resume service.

Actual method/report output, failed supplied data, diagnostic streams, native
dependency descriptions and complete category proofs remain with their
existing owners. No schema, verification predicate, identity, hash lock or
completed-DB format changes. Earlier sidecars need neither conversion nor
deletion because maintained readers already select the original ledger.

Qualification covers the actual worker request/error/checkpoint path, not just
a counter helper. Fourteen table-driven controls cover local/reused methods,
first/later directory or report-write failure, candidate-publication failure,
native-codec read failure, removal of metadata writes, explicit retry, fresh
ordinals, preserved producer files and read-only feedback. The old source
cannot complete these controls; the new source passes all fourteen. The
original direct two-input reproduction separately establishes the zero-count
defect without a metadata-write veto.

- 25 focused method/coordinate/publication/typed-failure/revision tests pass
  in 5.493 s, including ordinary complete scalar verification.
- 23 yield-report/browser-driver controls pass in 3.983 s.
- Five selected policy and real DSH composition tests pass in 8.22 s. The
  keyless scripted model reuses two actual reports: two ledger experiments,
  two charged slots, `inputs=2`, a conforming final manifest, no redundant
  metadata files and no category/proof claim. Missing-input and unreadable-
  helper refusals still record zero admitted attempts. Other tests in those
  files were not selected.
- The real confined Julia method/revision/reuse control passes in 108.246 s
  (108.57 s process wall, 1,807,728,640-byte maximum RSS, zero swaps). It
  preserves the controlled failed method, two complete multiplicity-2 Rep(A4)
  N/F verifications, original producer bytes, denied ungranted execution and
  the native exact-polynomial research report. Each complete N/F proof still
  checks all 123 nonunit F coordinates, 94 associator blocks and 1,846
  pentagon entries, including 595 strict-unit identities. No NFR or high-rank
  reconstruction was newly claimed by this selected control.

The initial `pnpm exec` wrapper requested a dependency reinstall and refused
before running a test. Direct invocation of the existing Vitest installation
passed; no dependency purge, reinstall or environment replacement was made.
All selected tests are terminal; their temporary results and the empty DSH
scratch root are removed. No checkout or environment copy was created and no
completed database or other owner's task was changed. Reproduction uses the
committed tests and shared qualified environment; no full gate or model
research campaign is implied.

This ends the selected accounting/persistence responsibility repair; it does
not establish whole P1-R contraction, downstream acceptance or M3 readiness.
The executable census is 452 files /214,317 lines, a net **123-line increase**
for the repaired boundary and its discriminating controls. Removing two
redundant files per experiment is not a claim to close the repository's
152-file /94,317-line gap. The independent AnyonWiki semantic parsers reviewed
before this selection are retained; their already-closed projection cut is
not repeated or re-counted.

## Recorded construction bases reach method research — 2026-09-27

Against `376c2676`, the original current-format rank-14/multiplicity-2 D(A4)
result retains complete module dimensions and fusion splittings, but its old
ordinary proof selected no auxiliary input. Method `input_files` consequently
delivered the complete N/F/R without the available construction basis. A
research program could not reuse those recorded mathematical coordinates
through this input boundary. Fixing that missing capability takes priority over
another storage/bookkeeping cut; this is not a claim of a faster verifier.

The existing construction-to-splitting projection now has one explicit public
boundary used by fresh verification, original-proof joining and retained
method input selection. The retained research view is called
`mathematical_inputs`, not `proof_inputs`: a full result may supply a recorded
basis that its proof never used. Explicit proof inputs retain precedence,
including an inapplicable basis; a near-group source excludes the alternative
basis. Proof-only roots expose only their recorded auxiliary inputs. No modules,
missing bases or current-constructor outputs are regenerated. The original
proof and its exact selected-input join are unchanged.

This reuses the current `{spec, optional auxiliary inputs}` output shape,
ordinary confined execution, admission and fresh exact verification. There is
no new schema, result store, hash lock, compatibility wrapper or certificate
authority. The old private projection and narrowly named internal research
option are replaced, not retained as aliases. Current method instructions,
operating and retention guidance explain that coordinates do not certify their
own premises, and changed F/gauge may require changing or discarding the basis.

Qualification:

- Four retained-selection/routing tests pass in **0.103 s**, including explicit
  invalid-basis precedence, source exclusivity, projective data preservation,
  no absent-data reconstruction and no mutation of old proof-input selections.
  The evidence-owner suite and all **18** method advertisement/coordinate
  controls pass; the latter take **1.287 s**.
- The original D(A4) comparison reproduces the omission on `376c2676` and
  restores the exact recorded basis. Actual Seatbelt-confined execution rejects
  one missing F coordinate, then accepts the complete revision and fresh-session
  method reuse as **unverified candidates**. All **497 N /62,317 F /539 R** and
  supplied splitting data agree. Each complete run/ingestion takes about
  **4.1 s**; this is transport/admission, not a new D(A4) coherence proof.
  The seven original files /5,557,339 bytes remain unchanged.
- Three older twisted-double archives lacking recorded bases remain without
  them. The read-only check takes **7.503 s**, preserves all **22 original files
  /72,976,316 bytes**, and executes no constructor or proof.
- A complete rank-4/multiplicity-2 N/F control has **19 N /123 F**. Its correct
  basis proves all pentagons through **94 triple blocks /1,728 scalar equalities**
  in **37.018 s**. An empty/inapplicable basis falls back to generic pentagons
  and still proves the unchanged category (**24.326 s**). A changed nonunit F
  coordinate is **DISPROVED** by a pentagon (**35.288 s**), not accepted through
  the parent's basis. All three receipts reopen in memory. Total process
  **98.04 s**, maximum RSS **1,967,194,112 bytes**, zero swaps. These exercise
  unchanged qualified native predicates, not a new proof-reduction theorem.

`WORK/theory-recorded-basis.V0QAwPC5` retains the small consumer/native drivers,
their summaries and compressed native log. Temporary method/candidate inputs
were removed on exit; no new checkout, environment, completed-category copy or
other-owner edit remains. No live-model trial, large original reproof, full gate,
downstream acceptance or remote publication is claimed.

The test-inclusive executable net is **64 lines added /zero files**, giving
**450 /212,572**. This is a scientific input-access and ownership correction,
not physical contraction or whole P1-R completion. End this unit at the actual
consumer and receiving handoff, not another basis optimization. The sufficient
whole-responsibility replacement plan, later independent receiving and joint
release duties remain open.

## Standard group modules through confined research — 2026-09-27

Against `cbdb2add`, a bounded inquiry tests whether exact modules from a
standard group tool can reach complete category verification without another
fixed-family repository constructor. The alternative was more local tuning
of the already delivered splitting-basis interface. This is disclosed,
scripted developer research, not a live-model or source-blind yield study.

GAP supplies A5 irreducibles of dimensions **1,4,5,3,3**, over the recorded
standard cyclotomic embedding. Its
[irreducible-representation interface](https://gap-system.github.io/gap/doc/ref/chap71_mj.html)
and [exact cyclotomic arithmetic](https://gap-system.github.io/gap/doc/ref/chap18_mj.html)
are proposal tools, not category acceptance. The existing optional Oscar/GAP
environment is reused; GAP is not added to the ordinary runtime or method
permissions. Module acquisition remains the disclosed developer-side step.

The Python reference uses existing tensor mathematics. A separate untrusted
Julia/Nemo method, using only the already allowed exact packages/codecs,
checks the full group/module laws, character denominator, Reynolds Hom bases,
binary decompositions and all tensor-tree changes. It emits every N/F/R
coordinate, including zeros, plus candidate injection bases. The existing
canonical verifier independently checks complete category validity and all
auxiliary premises; no constructor verdict or extra acceptance path is added.

Qualification and observed costs:

- A5 has **rank 5 /maximum multiplicity 2**, **65 N /3,458 F /68 R**.
  The complete braided proof is `PROVED`; the splitting certificate covers
  **489 triple blocks /216,000 scalar equalities**, with requested braiding
  checks retained. Every N/F/R value, label and indexing convention agrees
  exactly between the two constructions. This is not a generic equivalence
  solver result or a novelty claim.
- GAP generation/export takes **2.680 s**, **16.70 s** including cold process
  startup, peak RSS **2,019,262,464 bytes**. Python construction takes
  **92.652 s**; construction/proof/read process **139.87 s**, peak
  **2,666,758,144 bytes**. Its final operational-summary writer initially
  rejects floating timing values; the positive proof was already persisted
  and is recovered by read-only reopen, not repeated algebra.
- The actual confined method takes **49.830 s** including native startup;
  shared completion/verification/retention takes **39.856 s**. Whole worker
  process **91.19 s**, peak **2,592,112,640 bytes**, zero swaps. These are
  selected end-to-end observations, not a general language-speed claim.
  Two earlier Nemo API mistakes remain recorded as implementation failures
  (**23.521 /23.446 s**), without candidates or false mathematical negatives.
- An authorized new session reuses the unchanged method on different A4
  modules: complete multiplicity-two N/F/R is proved (**28.871 s** execution,
  **34.346 s** validation). A corrupted unit module produces an implementation
  failure (**25.415 s**), not a category counterexample. Removing one zero F
  coordinate gives `INPUT_INCOMPLETE` (**23.030 s**); changing R gives
  `DISPROVED` (**39.351 s**). Both original negative receipts reopen.
- The real category/task/lattice-worker path reads all **14 resources /439
  pages** in **0.258 s**, without construction or a backend launch. All seven
  original result files /908,415 bytes remain unchanged. Identity stays
  `not_computed`. Sender consumer qualification is not independent receiving.

This yields a reusable **research method**, not an A5 production adapter,
autonomous GAP access, general finite-group performance qualification, a new
category, UMTC or microscopic realization. Method source and failed attempts,
complete positive/negative evidence, exact module inputs and compact summaries
remain in `WORK/theory-group-modules.PhF18G`; the qualified method is
`method-qualified/group-modules@1`, reusable through the existing method-root
contract. The producing repository source is recoverable at `cbdb2add`, and
the optional environment remains `WORK/theory-library-probe.eWudmEom` plus
the existing shared exact-verifier/Python environments. The temporary frozen
checkout and temporary downstream task/worker copies are removed after use.

Conclude this unit here: no larger alternating-group sweep or further local
timing work follows automatically. No production executable is added, moved
out of the census or removed: **450 files /212,572 lines remains unchanged**.
Useful extensibility does not supply the still-missing sufficient whole-owner
P1-R replacement plan. Independent receiving, that structural work and joint
first-release duties remain open.

## Direct GAP research through the existing confined method — 2026-09-27

This closes a missing consumer of the preceding study, not another group
census: the research method itself obtains exact modules from the installed
CAS instead of receiving a developer-exported table. It is a scripted,
source-informed qualification, not a live-LLM experiment or category discovery.
The implementation is `cc15852b` over `3188e219`.

The actual worker exposed two different execution failures before producing
science. The original confinement allowed only named output files; ordinary
Julia `Downloads` loading calls `mktemp`, so Oscar failed before GAP ran
(5.883 s). `backends.confined` now owns one disposable private temporary area
for both languages, rather than Julia preparing an unwritable directory and
Python pointing temporary work into the result directory. The existing
output-byte grant also bounds sampled temporary disk use, charging at least
4 KiB per entry and never following directory symlinks. Resource exhaustion
is a nonresult; only declared outputs are returned. Installed/source inputs,
host files, network and child processes remain protected. No hash lock,
package-specific permission, new execution backend or scientific predicate
was added.

With that repair, loading all of Oscar still attempted a Singular `libparse`
child and failed after 172.084 s. This is not a reason to permit children.
The same selected installed dependency environment, exposed by a small
GAP/JSON/Nemo project, runs the actual needed GAP library directly. It reuses
the existing manifest and depot; nothing is installed, the prior environment
is unchanged, and ordinary verification returns to its existing exact project.
The new method declares the failed one as its predecessor through the existing
research interface. Missing optional dependencies also remain recorded
implementation failures, with no candidate or mathematical rejection.

The first complete path on `cc15852b` used GAP for module acquisition and
the existing exact project for construction/verification. It establishes the
data path, not yet a single-configuration runtime launch:

1. Confined GAP generates the order-60 A5 multiplication/action data and
   dimensions 1,4,5,3,3 over conductor 15: **32.640 s**, of which the reported
   group/module work is **1.841 s**. Every supplied module coordinate agrees
   with the earlier standard-tool input. Sampled RSS is **1,464,598,528 bytes**;
   sampled temporary disk charge is **1,212,416 bytes**, below the selected
   8-MiB limit.
2. The unchanged authorized `group-modules@1` method consumes that untrusted
   report and constructs full rank-5/multiplicity-2 data in **50.788 s**.
   All **65 N /3,458 F /68 R** values, labels, unit and indexing match the
   earlier independent Python reference, including the zero coordinates.
3. Shared complete verification and retention take **41.516 s** and return
   **`PROVED`**. Identity remains `not_computed`; the overall research outcome
   still reports the unresolved identity rather than claiming a new class.
4. Actual category/task/lattice-worker reads consume **14 resources /439
   pages**, with construction, subprocesses and fresh verification prohibited
   during reading. All **7 original result files /908,470 bytes** remain exact.

The complete successful process takes **126.71 s**, maximum RSS
**2,584,559,616 bytes**, zero swaps. The prior developer-exported path's costs
remain in the preceding section; this is a capability improvement, not a
claimed speedup over that path or a general finite-group performance result.
Failed attempts are not hidden in the successful elapsed time. Complete
category acceptance is still separate from the untrusted CAS report and
experimental constructor.

Closeout review identified the driver-side project switch as an unnecessary
operator dependency. The final `run-unified` uses **one project for the entire
chain**, with the ordinary verifier's Hecke/JSON/Nemo/Singular dependencies
plus GAP, all from the already installed optional manifest. It reuses both
recorded methods unchanged; there is no new per-stage environment interface.
Module acquisition takes **33.969 s**, construction **53.702 s**, and complete
verification/retention **41.436 s**. All module and N/F/R coordinates still
agree with the independent reference. The positive path, including actual
14-resource/439-page reads, takes **129.691 s**, preserving all **7 files
/908,485 bytes**. Removing a zero F gives `INPUT_INCOMPLETE` (**23.629 s**);
changing R gives `DISPROVED` (**40.260 s**). Both negative receipts reopen.
The whole process including those controls takes **194.90 s**, maximum RSS
**2,621,718,528 bytes**, zero swaps. This qualifies the selected consumer on
that single environment, not every optional-package algorithm or all verifier
domains on a new global default.

Focused controls cover temporary writes/cleanup and total-resource stops,
ordinary and symlink/hardlink input protection, undeclared outputs, Python
and Julia host/network/child restrictions, selected manifest provenance and
the standard-library load that reproduced the original fault. All pass.
The broader method advertisement/loop and actual binary-input lattice
consumer regression passes **40 tests in 1,091.142 s**. It exercised existing
native verification and comparison, not another GAP search. Its frozen-source
execution used a continuous terminal rather than tmux; future equivalent
known-long runs must follow the documented tmux rule. Do not repeat this whole
suite as a routine temporary-file check. Lifecycle, 74 scientific references,
scoped privacy and the 20 privacy self-tests also pass.
The existing exact-codec, mathematical verification and original-format
boundaries are unchanged. No full G0/G1 or independent receiving is claimed.

`WORK/theory-confined-gap.nOK0b3` retains the actual method programs, actual
method attempts, complete proof/result, failed alternatives, cost summaries
and the small project pointing to the reused environment. The tensor method
and independent controls remain at `WORK/theory-group-modules.PhF18G`.
All owned workers and the observer are closed. The clean 92-MiB source checkout
and empty temporary directory were removed; actual source is recoverable from
Git at `cc15852b`. Compressing the completed logs leaves about **11 MiB** of
necessary results, controls, programs and launch evidence. No original category
or shared environment was removed. Test-inclusive source is **450 /212,492**,
a **109-line increase** over `3188e219`, not a contraction success.
No GAP production constructor, model share, generic completion theorem,
novelty, UMTC or microscopic realization follows. Stop this unit without
another alternating-group sweep or package-cache optimization. Whole P1-R,
receiving and joint release obligations remain open.

### Runtime preparation shares the research deadline

Follow-through `3278507d` over `9b8726dc` fixes a reproduced execution-boundary
defect, not a mathematical or GAP algorithm change. A one-second call whose
runtime probe slept for two seconds returned only after **2.031 s**, then
raised `KeyError` on its empty observation. The probe's separate ten-second
timeout ignored the smaller total grant. The confined launch could also start
after preparation had already exhausted that grant; memory sampling had its
own two-second wait.

The probe now uses the existing process-group capture/deadline owner, with
the earlier of the probe timeout and remaining execution budget. The shared
Python/Julia confined runner refuses expired launches and bounds monitoring
waits by the same deadline. Empty/wrong-type runtime observations are execution
unavailability, not an uncaught ingestion error or category rejection. No new
deadline service, fallback backend or runtime version lock is added.

Seven focused controls pass (**2.198 +5.658 s**), including actual worker
accounting for the stalled/malformed probe, Python deadline and no-launch
controls, private-storage cleanup and host/input/network/child boundaries.
The actual Julia one-second execution stops at **1.005 s** including cleanup.
Existing Julia command/probe/process-group controls, real standard-library
loading and the verifier-attestation deadline controls also pass. The earlier
40-test result belongs to `cc15852b`; it was not rerun for this bounded change.
No scientific proof, original result, shared environment or other-owner source
changed. Test-inclusive source grows another **65 lines**, to **450 /212,557**.
Independent shared-consumer receiving is still due.

## Assembly delegates complete admission — 2026-09-27

Against `0cc95b51`, the generated-method helper repeated full coordinate
enumeration/set comparison before the existing complete-input owner. It also
refused explicitly supplied unit blocks that the canonical input permits.
Real confined worker controls reproduce four missing-data cases (scalar/matrix,
N/F and N/F/R) as `implementation_failure`, before useful coordinate feedback,
and a complete multiplicity-two input fails on its valid unit entries.

Source `ee24a578` removes that assembler-side admission responsibility.
`presentation` only assembles supplied data, preserving zero N rows, explicit
zero F/R, unit entries and malformed values for the owning boundary. The
optional coordinate generator remains available when a method needs it.
`category_contract.validate_complete_spec_v3` retains complete accounting and
missing-coordinate diagnostics; the exact verifier still checks every required
mathematical predicate and supplied unit value. No coherence test, independent
implementation, receipt format, identity rule or original result is changed.
New method versions use the current helper; recorded versions retain their
actual program inputs, without a compatibility layer or source lock.

The analogous intake review finds one further duplicate privacy scan: the
entire output, including auxiliaries, is checked before unpacking, then the
same spec was checked again inside resource bounds. The follow-through removes
only the second traversal. Existing direct/auxiliary privacy, malformed output,
resource and operational controls still pass; this is not relaxed privacy or
scientific admission.

Qualification:

- **33 focused tests pass in 2.063 s**, including actual helper execution,
  incomplete/forbidden coordinates, explicit units, invalid/zero/duplicate N,
  shared completion and original-result reads. The two follow-through intake
  controls pass in **4.059 s**. The missing-data control replaces mocked output
  transport with actual generated helper/source execution on this host.
- Original **D(A4), rank 14/max-2**, preserves every **497 N /62,317 F /539 R**
  entry; the original **affine rank 11/max-9** preserves every
  **131 N /12,520 F /190 R** entry through retained selection, confinement,
  shared admission and candidate writing. Old/new complete-input-to-candidate
  observations are **3.495/3.389 s** and **0.563/0.546 s**. These single paired
  observations are not a general speedup claim. All **35 original files
  /6,939,668 bytes** remain unchanged, with fresh large-category proof forbidden.
- Actual multiplicity-two worker N/F and N/F/R inputs with explicit diagonal
  and off-diagonal unit entries are `PROVED`. Wrong F and R unit entries are
  `INPUT_INVALID` with `contract_rejection` feedback, never category
  nonexistence. All four original receipts reopen; both positive complete
  results preserve the supplied tables and unresolved identity.
- The frozen consumer process takes **138.25 s**, maximum child RSS
  **2,394,718,208 bytes**, zero swaps. No model, new-category, general completion,
  full gate or independent receiving claim is made.

`WORK/theory-method-assembly.0p0kOg` retains about **3.2 MiB** of drivers,
compressed log, summary and four actual proof/feedback paths. The worker and
watcher are closed; temporary large-input runs, the **92-MiB** source snapshot
and empty scratch are removed. Actual source is recoverable at `ee24a578`;
the selected environment is reused, not copied.

The production implementation loses **25 lines**, while discriminating tests
add **32**: the test-inclusive census is **450 /212,564**, not a physical
contraction. Conclude this whole boundary replacement; it improves direct
data flow and feedback but does not supply the still-missing sufficient whole
P1-R plan. Do not turn its small timing difference into another tuning campaign.

## Matrix-comparison failure feedback — 2026-09-28

Against `92d67539`, a native `REPLAY_REJECTED` explanation such as
`serialized target-basis gauge is malformed` reproducibly becomes only
`native matrix certificate did not replay completely` at the Python boundary.
The method worker then discards the remaining typed explanation as well.
Nonterminal decision kernels similarly lose their `detail` in feedback;
native exception catches retain a generic stage but drop the cause. These
are research-revision defects, not demonstrated false mathematical verdicts.

The repair follows the existing native decision/replay, pair evidence and
worker owners. One bounded native cause formatter, moved from the primary
verification driver, serves verification and comparison. Decision/replay
failures retain their cause; Python distinguishes malformed output from a
well-formed failed replay; the worker preserves the native diagnostic and
uses its existing owner-typed exception projection. Method feedback and the
ledger view consume that same row. No new result format, logging service,
hash/version lock or acceptance route is introduced.

Timeouts, capability/implementation failures and failed supplied witnesses
remain nonresults. Neither a failed certificate nor an unreadable parent
refutes either category or establishes inequivalence. Interrupt/OOM propagation,
explicit total deadlines, live native progress and complete mathematical
predicates are unchanged. Foreign Python exceptions still contribute only
their type; native causes omit paths, credential assignments and tracebacks.

The targeted replay assertion fails before and passes after the repair.
All **28** advertisement/presented-input Python tests pass in **1.820 s**.
Read-only current-format D(A4), rank **14 /maximum multiplicity 2**, retains all
**497 N /62,317 F /539 R** entries, complete N/F/R and unknown identity with
backend launch forbidden. Its **seven files /5,557,339 bytes** are unchanged;
the read takes **0.880 s**.

Frozen qualification passes **186** native parent/field/witness assertions
in **90.39 s** and **100** persisted-certificate assertions in **268.03 s**.
The actual worker's complete N/F and N/F/R pair comparisons, supplied-witness
failures, exact selected partitions, timeout controls, original-proof reads
and optional-coordinate failure/revision controls pass in **725.91 s**
(two tests, no skips). The whole process takes **1,085.67 s**, maximum RSS
**2,110,816,256 bytes**, zero swaps. The primary verifier's shared-exception
poisoning and bounded diagnostic controls also pass after formatter relocation.
An initial launcher-only argument error is corrected before native work; its
short failure record is retained, not counted as scientific qualification.

`WORK/theory-pair-feedback.93BCa5` retains compressed logs, summaries, small
drivers and the exact source base/patch. The compute and passive watcher are
closed; the **92-MiB** temporary source is moved recoverably to local trash.
The existing environment is reused. Lifecycle, 74 registered references,
20 privacy controls, the scoped privacy scan and diff checks pass.

The test-inclusive source delta is **+49 lines /zero files**, not a physical
P1-R contraction. It centralizes existing failure formatting without
claiming new mathematics, high-rank speedup, model advantage, a full gate or
independent receiving. Whole P1-R and its unchanged physical ceilings remain
open.

## One method-record owner and readable stops — 2026-09-28

Against `343c8f1f`, `VERSION.json` repeats the worker ledger's version and
lineage record, while `diagnosis.json` repeats its recorded diagnosis and has
no production reader. Proposal, revision, selected history, predecessor checks
and reuse now use that existing ledger. Both sidecar writers retire. Source,
helpers, per-version statements/rationale and actual experiment outputs remain;
there is no new index, format, hash lock or historical-data conversion. Recorded
diagnoses still come from the original verifier evidence, not method claims.

The same consumer review finds that `CONCLUSION.md` contains a unique reasoned
stop but `read_method` returns only its outcome/version. That file is not a
duplicate. The reader now exposes `conclusion_rationale` and its optional
unavailability separately, through the same note-reading path as the revision
rationale. An older selected version still identifies the method's later stop
with `at_version`; missing explanatory text cannot erase withdrawal or grant
execution. Reading prior native research grants no native capability. No
constructor, verifier predicate, proof receipt or mathematical result changes.

The complete write/read review also reproduces premature stop registration:
if writing the reason fails, the old order changes the in-memory method first,
so the service's failure checkpoint persists an uncompleted stop and refuses
retry. The writer now records the reason before changing ledger state, matching
version publication's existing order. A failing-before/passing-after control
checks the actual checkpoint and successful retry, without a new transaction
framework or altered mathematical outcome.

All **17** final admission/affected-reader tests pass in **1.070 s**. They
cover own and foreign stops, earlier versions, missing notes, write failure,
retry, non-execution and the unchanged execution restriction. All **seven**
yield/accounting controls also pass. A read-only differential against the base
covers **14 versions in eight original runs**: every prior returned field
agrees, the two added note fields match the retained originals, and all
**181 files /1,166,016 bytes** are unchanged with **zero backend launches**.
The originals include the full-chain PR #96 actual-agent run and Python/Julia
research histories. No old sidecar needs rewriting or deleting.

The complete Worker/method regression passes **100 tests with no skips** in
**1,865.649 s**; whole-process time is **1,866.83 s**, maximum RSS
**2,375,499,776 bytes**, zero swaps. Its frozen source contains the metadata
replacement, not the later stop-note reader/write-order changes; the final
focused checks and historical differential above cover the latter. This is
affected qualification, not a full G0/G1 or independent receiving claim.

`WORK/theory-method-record-owner.ldeicU` retains compressed full regression,
final focused results, the original-read driver/result and source patches.
After all consumers exited, the reused **92-MiB** source moved recoverably to
local trash; the passive observer and empty temporary directory are closed.
The existing environment is reused. Lifecycle, 74 registered references,
20 privacy controls and diff checks pass; no original run or proof is changed.

The test-inclusive source delta is **+21 lines /zero files**, giving
**448 /212,158**, not physical contraction. Production loses two lines and
discriminating controls add 23. This concludes the selected
record-ownership design, not the still-open whole P1-R plan, independent
receiving, high-rank discovery or M3 qualification. Do not renew this unit as a
general campaign to remove small metadata fields.

## Completed research units survive later-input interruption — 2026-09-28

Source `638b46fd` fixes a research-record ownership defect reproduced against
`b971698a`: a method batch persisted its ledger only after every input returned.
Interrupting a later input hid earlier complete reports, candidates and typed
failures from disk readers. Six local/reused-method controls reproduce the
loss. Whole-chain review finds the same boundary in structured and stacking
proposal batches, reproduced in four positive/off-domain controls. Verification
and pair-comparison already publish their in-flight/completed records through
their existing owners; those paths are unchanged.

The shared method executor now checkpoints after the whole output, experiment
and reuse accounting agree; its two callers no longer repeat that publication.
Both proposal owners checkpoint after each completed slot. This reuses the
existing atomic ledger, not a second metadata store, supervisor or resume
protocol. An unfinished input stays unfinished, an emitted candidate still
needs complete verification, and a completed prefix is not a completed batch.
There is no promise of recovering process state or surviving storage failure.

The ten interruption controls pass, including original-artifact readability,
unchanged earlier records, matching reuse counts and an explicit later call
that does not reuse an interrupted experiment directory. The 26-test method
selection and 10-test adjacent-entry selection pass in **2.850 s** and
**1.754 s**, respectively (three controls overlap). A separate real confined
JSON-RPC process exposes its first completed report while its second input is
still running. A new authorized reader reads that report with process launches
forbidden; final accounting has both inputs and an unchanged first record.
This bounded check takes **2.133 s** and cleans all temporary inputs on exit.

On frozen `638b46fd`, the two actual matrix/native regression groups pass
without skips in **211.334 s** (whole process **212.26 s**, maximum RSS
**2,381,594,624 bytes**, zero swaps). They cover complete multiplicity-two
NF/NFR, invertible wrong-F/wrong-R coherence failures, original feedback and
task/worker reads, plus native failure/revision/reuse and research reports.
No mathematical acceptance predicate changed. The ordinary gate now selects
the two new cheap interruption controls; a full G0/G1 is not rerun for this
increment and the earlier combined-source gate retains its `cb964840` scope.

`WORK/theory-attempt-publication.7kp454DT` retains **204 KiB** of log, exit status
and launcher. After terminal and open-file checks, the sole worker/observer and
clean **93-MiB** source checkout are closed; Git retains the producing source.
No environment or completed DB is copied or changed. The test-inclusive net
change is **+121 lines /zero sources**, giving **449 /212,028**. This improves
research continuity, not physical contraction or whole P1-R completion.

This fixes research continuity, not completion mathematics or a category
discovery. The alternative optional A2 lightweight-field extension supplied no
missing first-release claim. The affected matrix/native qualification closes
this unit locally; receiving remains separate. Do not turn it into a recovery framework or
repeat the whole-responsibility census. Pending receiving limits only dependent
integration claims, not unrelated P1-A/P1-R work.

## Recorded representation modules reach confined research — 2026-09-28

Source `8f4bdd54` closes a usable-input gap on `c3a66ed6`: the retained reader
and stacking already exposed recorded `representation_data`, but an isolated
method could select only the complete spec/proof inputs or an in-run report.
Group actions and graded modules were inaccessible through that method input.
The new local/reuse control fails on the old selector and passes after extending
the same `input_files` owner. Select a separate file with
`{"result_id": ID, "component": "representation_data"}`. Default inputs and
complete output shapes are unchanged. There is no new store, constructor,
hash lock, filesystem permission or verifier predicate.

The substantive consumer uses original `a4_control` in
`WORK/theory-current-storage.osMhZNP0/categories`: complete rank 14/maximum
multiplicity 2 D(A4), 497 fusion channels, 62,317 F and 539 R coordinates.
The confined Python method checks all 14 group representations and grade
covariance, then computes every nonunit braiding from the grade action followed
by exchange and changes to the full recorded binary bases. It checks all
cross-simple/off-diagonal coefficients, not a sampled column. The mathematical
source is the existing [EGNO graded-double dependency](../SCIENTIFIC_REFERENCES.md#egno_graded_group_doubletensor_categories_2015_examples_8_5_4_8_5_6),
[Examples 8.5.4/8.5.6](https://math.mit.edu/~etingof/egnobookfinal.pdf).
The parent R table is discarded before computation; all 539 rebuilt coordinates
agree exactly with the original. This is a known-case tool qualification,
not a new category, braiding classification or live-model advantage study.

Both complete outputs cross the ordinary verifier afresh. The positive is
`PROVED`; scaling an entire nonunit multiplicity-two R block by two keeps it
invertible but is `DISPROVED` at
`matrix hexR (0:3,0:3,0:3,0:1) entry (1,1)`. Feedback preserves that reason.
The existing sufficient splitting proof checks 10,100 triple blocks and
2,985,984 scalar equalities; every requested braiding predicate remains.
Actual category export, lattice-task preparation and matrix worker reads pass
with process launches forbidden. Original parent bytes remain unchanged;
unknown identity and unsupported physical interpretation are not promoted.

The method calls take **2.727/2.684 s**; complete positive/negative validation
and retention take **37.821/37.514 s**. The whole qualification takes
**91.64 s**, maximum RSS **2,746,023,936 bytes**, zero swaps. Twenty-four focused
unit controls pass. Separate process-forbidden reads preserve all seven files
of the untwisted parent and seven of the twisted control: absent ordinary
representation data refuse selection while the twisted complete input remains
readable. Missing/malformed selections make no method attempt; unchanged reuse
uses the same reader. No full G0/G1 or new general performance claim is made.

An initial scalar C2 probe lacked the method's required raw matrix injections;
the representative multiplicity-two pilot passes positive/changed-R controls.
An initial full-run driver passed bytes to a text-only parser and exited before
method execution; its failure log is retained, and the corrected run passes.
`WORK/theory-module-input.OzOEhVuy` retains **33 MiB** of method records/source,
fresh positive/negative proofs, feedback, drivers and logs. Its worker and
observer are closed; the clean **93-MiB** temporary checkout is removed, with
source recoverable at `8f4bdd54`. Disposable task/input staging is cleaned.

Net executable change is **+79 lines /zero sources**, giving **449 /212,107**.
This improves practical method access and reuses one data owner; it is not
physical contraction or whole P1-R completion. Conclude this unit without a
new fixed-family constructor or automatic double sweep. Deliver it with the
method-research consumer; independent receiving and joint release remain open.

## Shared tensor recoupling reaches confined research — 2026-09-28

Implementation `28b9a501` extracts existing tensor-tree mathematics from the
family constructor into `completion.tensor_basis`. Constructors retain their
module/cyclicity premises, encoding and complete-spec assembly. The existing
Python helper freezes this same pure source; `tensor_basis()` loads it only
when requested, and later reuse keeps the recorded helper. No new permission,
plugin registry, proof protocol or constructor catalogue is added.

The benefit is mathematical reuse and clear ownership: Python research need
not reimplement tree changes after obtaining splitting maps. Independent Julia
research methods remain. The alternative near-group braiding-obstruction
question already has its theorem and executable controls; another known-family
sweep is not selected. This kernel covers supplied finite-dimensional tensor
bases, not arbitrary-N completion or all nonintegral categories. Returned data
are untrusted, and the exact verifier remains independent. Full vector
equations are the default; cyclic evaluation needs its separate premises.

Qualification:

- Eight complete old/new constructor outputs and progress sequences agree:
  dihedral scalar, A4 injection/projection gauges, A4 nontrivial-associator
  N/F, both S4 constructions, S3 double and cyclic-twisted A4 double, including
  selected construction/basis metadata. Differential **19.21 s**,
  maximum RSS **172,621,824 bytes**, zero swaps.
- **21 focused method/advertisement controls** pass, including sparse/dense
  fusion, all zero/multiplicity coordinates, confinement and reuse with current
  helper access unavailable. Full basis-change adverse controls still check
  non-pivot rows and reject dependent bases. A whole-identifier review catches
  and repairs one stale function-reference consumer in the independent
  Reynolds control; its full matrix, noncyclic, complex-gauge, grading and
  constructor comparisons pass. That follow-through changes no production math.
- A confined method discards the parent F/R, checks the recorded group and
  graded-module laws and all **497 N** against channel dimensions, then
  reconstructs **62,317 F /539 R** of the original **rank-14
  /maximum-multiplicity-2 D(A4)** exactly from its injection bases. All complete
  data match the original. It uses full vector equations, not an unproved cyclic shortcut.
  Fresh complete N/F/R verification, including the complete splitting-basis
  premises and requested hexagons, returns **PROVED**.
- Scaling one nonunit multiplicity-two self-R block preserves invertibility
  but gives **DISPROVED** at a hexagon, exposed by ordinary feedback. Actual
  category export, prepared lattice task and lattice-worker matrix reads pass
  with subprocess creation forbidden. Unknown identity and unsupported physical
  interpretation remain unchanged; all **seven original files** are preserved.

Method executions take **182.402 /180.277 s**; full positive/negative validation
and retention **39.299 /38.409 s**. Whole worker study **451.33 s**, maximum
RSS **2,865,266,688 bytes**, zero swaps. Internal group/module, associator-row
and braiding-pair progress reaches its complete denominators. These full-vector
costs are not those of the unchanged optimized constructor, and no acceleration,
new category, full G0/G1, live-model study or independent receiving is claimed.

`WORK/theory-tensor-basis.TE72fbzj` retains **33 MiB** of methods, fresh
positive/negative proofs, consumer evidence, drivers and logs. Its worker and
observer are closed. After clean-tree/process/open-file checks the temporary
**93-MiB** checkout is removed, recoverable at `28b9a501`; baseline source
comes from Git `e588db51`. Temporary task/input staging is cleaned; shared
environments and original categories remain unchanged.
The Python environment remains `WORK/theory-ring-automorphism.rK3DtN/environment`;
native receipts retain their configured runtime observation. No environment copy
or new dependency is introduced.

Net executable change is **+1 source /114 lines**, now **450 /212,221**.
This is useful modularization, not physical contraction or whole P1-R closure:
the joint **150-file /92,221-line** gap and actual receiving remain open.
Receive kernel, constructor consumers, helper lifecycle, instructions and
controls coherently. Conclude this unit without an automatic larger-double
sweep or optional-kernel tuning queue.

## Explicit group-induced braided symmetry — 2026-09-29

The selected question is whether recorded group/modules/bases can yield an
explicit nontrivial braided autoequivalence of the **original rank-14/max-2
untwisted D(A4)**, including every multiplicity-space map. This is a structural
research use of the existing tools, not another parameter-size trial or kernel
tuning exercise. Existence and full-group classification are already known:
[Nikshych--Riepel, arXiv:1309.5026, section 8.3](https://arxiv.org/pdf/1309.5026)
identifies the braided autoequivalence group as dihedral of order 12.
[Davydov, arXiv:1312.7466, section 2.4](https://arxiv.org/pdf/1312.7466)
describes the group-automorphism-induced construction. This study computes
one such map in the recorded category's actual gauge; it does not recompute
that classification or claim novelty.

Baseline source is `84860dc4`; the original complete parent is
`WORK/theory-current-storage.osMhZNP0/categories/a4_control`.
`WORK/theory-double-symmetry.f1pYIbGf/method.py` is an untrusted, confined
Python research method, not a production family constructor or live-model
run. It reads the original group/module and complete-category inputs and
uses the existing shared tensor-basis helper. It checks the group table,
selected automorphism, every representation law and grading, then uses graded
characters to select object images. Explicit invertible intertwiners verify
all action/grade equations; character agreement alone is not acceptance.
Reynolds-averaged matrix units produce the intertwiners. Full vector basis
equations transport all recorded binary injections to the image channels;
the resulting basis changes are transposed for the existing gauge convention.
This experimental implementation uses the selected field Q(sqrt(-3)); it does
not advertise a general finite-group/number-field constructor.

Conjugation by `(01)` in S4 gives the chosen outer automorphism of A4.
The complete object permutation exchanges `0:1p`/`0:1pp`, `1:i`/`2:i` for
`i=0,1,2`, and `3:2`/`3:3`; it fixes the other four simples. All **497**
fusion-space gauge blocks are supplied, including **23** two-dimensional
blocks and the fixed unit channels. The existing exact matrix checker returns
**EQUIVALENT**, with `EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH`, checking every
required F/R equation against complete **62,317 F /539 R** data. An independent
finite check confirms the selected group automorphism is not inner.
The supplied-witness path avoids ring-map enumeration and nonlinear gauge
solving; it does not skip the full exact witness equations.

The current pair interface uses two separately named complete subjects.
`presentations.py` emits the original and a pure object relabelling, preserving
every N/F/R value, multiplicity index and the matching splitting-basis labels;
both cross ordinary fresh complete verification. The exact pair witness,
together with that explicit relabelling identification, is an autoequivalence
of the original category. Complete read controls verify the relabelling of
every coordinate, not a sample. This records the present preparation cost;
no second self-symmetry API or acceptance path is introduced.

Three report inputs exercise invalid group data, the positive map, and a
wrong but invertible gauge. Invalid automorphism data produce a method
`implementation_failure`, not a category refutation. Scaling five diagonal
multiplicity-two blocks by two gives `INDETERMINATE`/`WITNESS_REPLAY_FAILED`:
failure of this witness proves neither inequivalence nor an invalid parent.
The positive result does not establish a coherent C2 action, complete symmetry
group, gauging, a new category or physical realization.

### Research feedback repair

The negative control exposed a real feedback gap: both the fresh comparison
adapter and saved-witness replay replaced the exact checker's failed-equation
cause with a generic message. The dual-basis checker, Python pair owner,
Worker ledger and feedback already preserve the cause. The repair therefore
changes just the two swallowing return strings, without adding a formatter,
protocol, wrapper or extra verification. Predicates, positive evidence and
nonresult classifications remain unchanged.

With `84860dc4` plus retained `repair.patch`, the actual D(A4) control reports
`exact gauge witness rejected (DISPROVED): matrix gauge witness F equation
failed on (0:3,0:3,0:3;0:3)` through ordinary feedback. Both complete parent
outcomes remain positive/identity-unresolved; the word `DISPROVED` refers only
to the supplied gauge witness. The unchanged positive map still passes.
Earlier comparison rows and original scientific files are not rewritten.

The native parent/pair suite passes **209 assertions in 82.03 s**, including
singular/unit/wrong-F causes under NF/NFR and a conditional-kernel wrong-R
control; positive witnesses cover both directions. Persisted certificate
replay passes **109 assertions in
41.20 s**, including the corresponding saved-witness rejection causes.
Maximum RSS is **2,235,809,792 bytes**, zero swaps. Fourteen focused Python
advertisement/feedback controls and the three selected Python parent, pair
contract and replay-boundary groups also pass. The final actual Worker
comparison regression passes both NF/NFR subtests in **462.128 s**,
**463.04 s** whole process, maximum RSS **2,387,755,008 bytes**, zero swaps.
This includes exact positive/negative comparison, supplied/report witnesses,
failure feedback, scoped partition, retained-parent and original-result reads.

Its first run failed only the new diagnostic assertion in both profile
subtests: a reverse witness is inverted before canonical-target replay, so a
singular matrix already returns `Singular matrix in inv`, not the direct
checker's `singular on` text. The full native cause reaches feedback correctly.
The assertion now checks that the singular cause survives, case-insensitively,
while preserving kernel/detail equality and the unresolved verdict assertions.
No production behavior changes for this correction. The failed run is retained
in `repair.log` (**379.825 s** test, **380.79 s** process, maximum RSS
**2,380,857,344 bytes**, zero swaps); only this affected Worker test is rerun.

### Costs, evidence and ending condition

The baseline confined method calls take **1.009 /1.067 /1.065 s**; positive
and negative full comparisons take **23.719 /20.194 s**. Fresh verification
of the two named complete subjects takes **37.374 /37.166 s**. Initial whole
qualification takes **85.52 s**, maximum RSS **3,034,742,784 bytes**; the
comparison/consumer continuation takes **49.89 s**, maximum RSS
**2,206,859,264 bytes**. These are process segments, not an end-to-end speedup
claim. All record zero swaps. Patched-source positive/negative comparisons
take **23.823 /20.650 s**; their complete feedback/read control takes **48.42 s**,
maximum RSS **2,220,441,600 bytes**, zero swaps.

Two driver mistakes are retained: feedback was first given a report path
instead of its documented reference, and the final diagnostic summary tried
to serialize timing floats through the exact-scientific JSON writer. Neither
invalidated completed mathematics. Continuation reused only completed,
reopened proofs and reports from the existing ledger, not partial algebra;
the diagnostic summary uses ordinary JSON. No resume mechanism was added.
Actual category export, task preparation and worker R reads pass with process
creation forbidden. Proof/comparison reopening also passes without reading
the mutable report; all seven original parent files remain unchanged.

Evidence lives in `WORK/theory-double-symmetry.f1pYIbGf`: original method and
driver sources, complete parent/comparison proofs, positive/negative reports,
`summary.json`, `read-controls.json`, `feedback-controls.json`, source patch
and success/failure logs. The configured Python environment is reused from
`WORK/theory-ring-automorphism.rK3DtN/environment`; no environment copy or new
dependency is introduced. Retained evidence occupies **55 MiB**. After terminal
exit and exact source/patch/open-file checks, the **93-MiB** temporary checkout
is removed, recoverable from Git `84860dc4` and the retained patch. The owned
compute/observer are closed; original categories and other owners are unchanged.
`repair.patch` records the first qualification source; `final-repair.patch`
differs only in that corrected Python assertion. Neither replaces a completed
scientific artifact or the initial failure record.

This completes the selected map question, not whole P1-A/P1-R. The executable
delta is **zero files /30 added test lines**; the two production diagnostics
replace existing lines. The **450 /212,253** census is not contraction.
Independent receiving, the sufficient joint P1-R plan and the existing M3
obligations remain open. The experimental method stays reusable research
source, not a new fixed-family production module. Reassess the next scientific
gap instead of automatically classifying the full symmetry group, increasing
rank or repeating the completed release gate. Full G0/G1, live-agent evaluation
and independent downstream receiving were not rerun for this unit.

## Original-proof matrix comparison across research runs — 2026-09-29

The selected capability gap on `a779bb70` is not another category example:
`compare_matrix` accepted only current-run candidates. Comparing a new method
output with an already proved parent therefore required re-proposing and
verifying that parent in this run. The previous D(A4) study measured about
37 seconds per full parent, separately from about 24 seconds for its C7 pair.
This unit instead connects existing original proofs to the existing comparator;
it is chosen over extending the already completed symmetry case or repeating
the ordinary gate.

The current tool selects two `presentation_ids`, each a same-run candidate ID
or original receipt ID from permitted retained proof roots. Its witness names
`target_presentation_id` with unchanged target-basis conventions. One parent
selection function serves execution and recorded reading. The retained owner
can return its checked complete execution instead of discarding it; no second
proof reader, verifier, category format, runtime identity or archive is added.
Current-run candidate/construction/proof joins remain required. Old completed
comparison records remain readable without modifying their scientific bytes;
new tool calls use the current selector names, without a legacy-request adapter.

A complete result summary is not a missing proof closure. The original proof
root must remain available under the existing permitted-root configuration;
tool inputs and ledgers cannot introduce arbitrary host paths. Missing,
damaged, wrong-profile and operational inputs produce no pair conclusion.
Restoring an authorized complete input allows reading again. C7 still checks
the exact pair and every required witness equation/certificate; fresh category
outputs still require full verification. Retained endpoints do not create
candidate/validation occurrences, copy parent archives or widen method-local
partition denominators. Ordinary mixed-pair feedback remains visible.

The complete matrix worker control passes at both NF/NFR profiles, together
with fourteen existing admission/advertisement controls: **576.888 s** test
time, **577.83 s** process time, **2,382,299,136-byte** maximum RSS, zero swaps.
It covers mixed and all-retained positive/negative comparisons, complete
non-diagonal multiplicity-two gauges, failed witnesses, missing/damaged and
restored proof inputs, profile mismatch, unchanged candidate/validation counts,
method-local partition boundaries, and original reads with process launch
forbidden. The first source is Git `a779bb70` plus `source.patch`.

The final code adds refusal of a missing run root before comparison accounting,
migrates one stacking RPC fixture and refines the advertised description; the
comparison mathematics is unchanged. This unit's initial retained-endpoint
implementation reproduced a missing-root `TypeError` with one phantom comparison;
the guard fixes it before accounting. All fifteen admission controls,
recorded-module input/reuse and seven adjacent retained-input controls pass.
One adjacent listing control also invokes native verification (the four-control
group takes **79.978 s**); its source stayed unchanged through execution. It is
not merely a fast JSON-reader test. The final source is Git `a779bb70` plus
`final-source.patch`; the sole expanded checkout is reused only after the first
worker exits, never patched while consumed.

On that final source, the original rank-14/max-2 D(A4) parents and the already
computed symmetry witnesses pass the actual new worker interface. The correct
witness is `EQUIVALENT` in **22.075 s**; the invertible wrong witness stays
`unresolved /WITNESS_REPLAY_FAILED` in **18.975 s**, retaining the exact failed
F equation. The whole control takes **44.56 s**, maximum RSS
**2,203,484,160 bytes**, zero swaps. It checks all 62,317 F and 539 R coordinates
through the existing C7 owner. No fresh category proof, candidate occurrence or
parent archive copy is created. New and pre-change comparison evidence reopen
with process creation forbidden; **67 original files** remain unchanged. This
is proof reuse, not a new category or an acceleration claim for C7 itself.

The final stacking RPC/complete-subcategory control and fifteen admission
controls pass in **194.471 s** test time /**195.42 s** process time, maximum RSS
**2,328,870,912 bytes**, zero swaps. Actual serialized calls use the new field;
complete NF/NFR child construction, proof, receiving, same-presentation comparison
and damaged-parent controls retain their existing scope. No C7/native predicate,
category-input format or numerical implementation changes.

`WORK/theory-retained-pair.xPX9N3v1` retains **1.0 MiB** of new comparison
evidence, the actual driver/launchers, both source patches and qualification logs.
Its dependency remains the original complete proofs in
`WORK/theory-double-symmetry.f1pYIbGf/worker/verification`; they are not copied.
The configured environment is reused from
`WORK/theory-ring-automorphism.rK3DtN/environment`. After both terminal exits,
source-recovery and open-file checks, the **93-MiB** expanded checkout and empty
temporary directory are removed. Git `a779bb70` plus the recorded patches
recovers the actual qualification sources. The one owned compute/observer
session is closed; original DBs and other owners remain unchanged.
After cleanup, three new and two original positive comparisons reopen with
process launch and current implementation lookup forbidden. The unchanged
yield reporter does not depend on endpoint shape; its seven controls pass.

The selected reusable-capability unit is complete. Net executable change is
**zero files /111 added lines** (35 production, 76 controls), bringing the
test-inclusive census to **450 /212,364**; this is not physical contraction.
Lifecycle, 75 scientific references, active-document links, privacy and diff
checks pass. Current interface instructions and the existing receiving packet
identify the coherent delta. Full G0/G1, live-model evaluation and independent
downstream receiving were not rerun. The sufficient joint P1-R plan and other
M3 obligations remain open. Choose the next useful science/release or structural
gap against alternatives; do not automatically extend comparison features,
grow the D(A4) study or repeat this qualification.

## Typed outcomes through the complete research chain — 2026-09-29

The selected gap on `26168873` concerns research feedback, not another category
example. A bound verifier receipt with `UNSUPPORTED` was reported by the worker
as `unresolved`. Construction-domain and stage classifications also depended
on diagnostic phrases: an ordinary failure saying "is unsupported" could be
classified as a domain limitation, while arbitrary wording containing outcome
tokens could change a typed parameter refusal. These cases did not grant a
positive category proof, but did blur what the research agent should repair,
retry or address with a different mathematical method.

The affected chain is construction, complete proof, worker accounting,
feedback/diagnosis and recorded method reads. The repair uses the existing
checked receipt outcome and the evidence owner's actual execution stage.
`completion.ConstructionUnsupported` is the explicit nonresult for the
currently scoped parent-gauge and exact-root construction limitations; it is
not a mathematical rejection. Other runtime failures remain unresolved.
Message regular expressions and class-name stage matching are removed.
The evidence owner's existing try/cleanup boundary now also includes input
loading, completion and output preparation, so those failures retain their
actual stage rather than requiring worker-side guesses. No second execution
owner, error envelope, verifier, hash/version lock or evidence format is added.

Only a complete bound `DISPROVED` receipt supports a mathematical
counterexample. `INPUT_INVALID`, parameter rejection and incomplete data keep
their different non-proof meanings. The worker still independently reopens
the just-produced execution; unavailable or changed proof is not adopted.
Existing method histories keep their recorded outcomes on read, rather than
being silently reclassified under the new mapping. Constructor domains,
complete predicates, matrix indexing and identity scope are unchanged.

The same semantic review found two stale runtime instructions limiting
comparison to same-run parents. The method-development and stacking skills
now describe the already implemented `presentation_ids`, original receipt
dependencies and `target_presentation_id`. A RESULT summary alone cannot
replace a complete original proof. Method-local selected partitions and
same-run report selection remain unchanged; this is no new comparison feature.
The troubleshooting guide no longer presents a binding error's text as an
unsupported-domain verdict.

Qualification source and terminal evidence are retained at
`WORK/theory-typed-feedback.17ya9ON1`. The first frozen source is Git
`26168873` plus `source.patch`; the final source uses `final-source.patch`,
including the complete stage boundary and its four added fault controls.
The earlier source's 21 selected tests pass in **160.216 s** (whole process
**161.28 s**, maximum RSS **2,390,097,920 bytes**, zero swaps). The evidence
script also passes in **6.27 s**. These results do not qualify the subsequent
stage-boundary edit.

On the final source, all **21 tests pass in 164.978 s** (whole process
**166.06 s**, maximum RSS **2,355,576,832 bytes**, zero swaps). They cover
complete scalar/matrix NF/NFR, genuine multiplicity, coherence-sensitive
counterexamples, auxiliary-theorem failure/revision, constructor failure,
typed receipt outcomes, feedback and history, unchanged original evidence and
actual public category input. This is not a fresh qualification at every high
rank. The evidence script then passes in **6.35 s**, maximum RSS
**123,092,992 bytes**, zero swaps, including three real complete scalar paths
and fault controls at input loading, completion, verification, identity,
output admission, staging and retention. Earlier draft-test selection errors
were test-author mistakes corrected before these final runs, not regressions
in category acceptance. No full G0/G1 or new live-model campaign is claimed.

The original high-multiplicity research read checks both named D(A4) complete
parents and the symmetry method's failure/two reports. Their two complete
category inputs and recorded history reopen with process creation and current
implementation lookup forbidden; all **67 original files** are unchanged.
This is original evidence consumption, not new high-rank verification, identity
or novelty. No original parent, environment or database is copied or rewritten.

The final source repeats that original-read check successfully, as does the
post-cleanup current-source reader. The unchanged yield reporter's seven
controls pass in **0.045 s**. Lifecycle, 75 scientific references, the
120-active-document link check, privacy self-controls/scans and whitespace
checks pass. These are affected qualification, not independent receiving.
Both actual compute invocations finish with exit zero. The sole passive
observer is closed after terminal and open-file/source-recovery checks; the
**93-MiB** source and empty temporary/reader directories are removed. Git
`26168873` and the two patches recover the qualification sources. About
**852 KiB** of logs, exit records, patches and drivers remain in the work root;
the qualified environment is reused from
`WORK/theory-ring-automorphism.rK3DtN/environment`. No other-owner task changes.

Net executable change is **zero files /79 added lines**: four production lines
and 75 controls. The test-inclusive census is **450 /212,443**, not a claimed
physical contraction or whole-P1-R completion. This finishes the selected
feedback responsibility instead of expanding an error-management framework.
Independent receiving, the sufficient joint structural/scale plan and the
remaining release obligations stay open; a further known-case expansion or
repeated gate does not automatically become the next task.

## Coherent C2 action in original D(A4) coordinates — 2026-09-29

This bounded question adds the group-action coherence data that the earlier
[single autoequivalence study](#explicit-group-induced-braided-symmetry--2026-09-29)
explicitly did not establish. The complete parent has rank **14**, maximum
multiplicity **2**, and **497** fusion channels, including **23** two-dimensional
channels. Existence is known from the group-induced center construction in
[Davydov, section 2.4](https://arxiv.org/pdf/1312.7466); the question here is
executable data in this retained category's actual gauge, not new existence,
classification or a new category. Compared with repeating the closed A2
algebra/local-module study or another documentation correction, this has a
distinct structural output and a finite exact denominator.

Source is `0cfdd1ac`. The original parent remains
`WORK/theory-current-storage.osMhZNP0/categories/a4_control`; the original
complete F/R witness remains under `WORK/theory-double-symmetry.f1pYIbGf`.
Public readers reopen both with subprocess execution forbidden. The new
producer returns exactly the original 497 witness blocks and object map;
it does not mint another parent, reprove its category or reinterpret a report
as an equivalence receipt. A final read-only join matches the current exact
parent to the source proof and every N/F/R coordinate of the relabelled target
proof (**62,317 F /539 R**), not merely their category names or summaries.

### Exact question and checks

Let p be the object involution and C(a,b;c) the column-coordinate map on
fusion injections (the transpose of the recorded witness gauge). If M(a)
is the graded-module intertwiner, M(p(a)) M(a) is a nonzero scalar s(a) on
each simple. The proposed natural isomorphism eta: T^2 -> Id has component
eta(a)=1/s(a). For this recorded gauge all fourteen components equal one.
[EGNO, Definitions 2.4.8 and 2.7.1](https://math.mit.edu/~etingof/egnobookfinal.pdf#page=48)
separate monoidal naturality from coherence of the group action. Here the
normalized, C-linear C2 data require

```text
eta(a) eta(b) C(p(a),p(b);p(c)) C(a,b;c) = eta(c) I
eta(p(a)) = eta(a),   eta(unit) = 1.
```

All fusion multiplicities and matrix entries are checked, including unit
channels. An independent expression-matrix program, without the producer's
domain matrices or recoupling helper, checks **566 scalar naturality equations**
and explicitly all **112** group-associativity components (eight group triples
times fourteen simples). A separate direct-vector check verifies **144**
entries of the squared module maps. Parent validity and the exact braided
functor equations remain supplied by the reopened original proofs.

Discriminating controls keep different failures separate:

- Doubling a nonunit eta component fails monoidal naturality while leaving
  the complete category and its proved autoequivalence unchanged.
- Removing a multiplicity-two block is incomplete action input, not a category
  refutation or a silently reduced equation set.
- Multiplying eta by a nontrivial linear group character preserves every
  monoidal naturality equation, but fails at the C2 triple (1,1,1). A square
  isomorphism alone therefore does not establish a coherent action.
- Rescaling the simple intertwiners gives a second positive with eta=1/3 on
  the exchanged one-dimensional pair and eta=1/4 on the selected fixed
  three-dimensional object. All 566/112 equations still hold. Inverting these
  eta components fails, discriminating the direction of the natural map.
  This control uses the complete object-rescaling relation, not a new
  equivalence receipt or changed parent F/R.

### Existing research chain, cost and closeout

The ordinary confined method loop produces and consumes the reports. The first
worker has six report experiments; a fresh worker reuses the unchanged check
method on the character-twisted negative. Actual feedback exposes its failed
group-action equation and keeps the report explicitly untrusted. No candidate,
category validation row, new schema, trusted action verifier, runner or method
store is introduced. These are developer-authored experimental programs, not
a live-LLM trial or evidence of a model advantage.

The three initial data calls take **1.096 /0.989 /1.038 s**; the corresponding
checks take **0.772 /0.752 /0.752 s**. That process takes **12.10 s**, maximum
RSS **637,026,304 bytes**, zero swaps, but exits nonzero at its final summary
write: the driver incorrectly sends floating-point timing metadata to the
exact-JSON encoder. All six scientific records and read checks had completed.
The follow-through reads those records without rerunning them, adds the
character control and authorized method reuse (**1.019 /0.823 s**), and writes
ordinary finite JSON metadata. It passes in **6.89 s**, maximum RSS
**512,458,752 bytes**, zero swaps. The object-rescaling control passes in
**1.08 s**, maximum RSS **150,372,352 bytes**. Its first driver mistakenly
required unchanged algebraic module entries to be rational; preserving those
unchanged values resolves that control-author error. Neither error changes
production behavior or mathematical predicates.

Evidence and both driver-error explanations remain at
`WORK/theory-double-action.TNzggIhj`, about **448 KiB**, with all actual method
versions, inputs' original references, equations, results and launchers.
The seven original parent files, 67 previous symmetry-worker files and 27
completed first-worker files remain unchanged through follow-through. No
source checkout, environment or database copy is created; no new owned
background process remains. Production source and the **450 /212,443** census
are unchanged. This demonstrates practical extension through existing tools,
not physical repository contraction or whole P1-R completion.

Conclude this question with one explicit coherent braided C2 action and its
scope-limited evidence. It is not all actions, a G-crossed extension, gauging,
a new category, physical symmetry/realization or independent receiving. Do
not automatically continue to another group or gauging calculation. The fixed
receiving implementation remains `2263c376`; joint structure/scale resolution,
actual receiving and the remaining M3 obligations stay open.

## Ordinary failure stage preservation — 2026-09-29

Reviewing theory-to-lattice guidance on `1ac27377` found an obsolete consumer
fixture: it used `FiniteSymmetryVerifiedCategoryRejected` with the word
"unsupported" instead of the existing `ConstructionUnsupported` type. The
first 18 selected controls have 17 passes and that one failure (**2.335 s**).
Production correctly refuses to derive a domain verdict from diagnostic text.

Moving fault injection inside the actual evidence chain then reproduces a
distinct implementation defect. A completion-stage `MemoryError` remains
`unresolved`, but the bridge's selective exception list omits it. The worker
therefore falls back to `verification` instead of the actual `completion`
stage. Two newly discriminating worker/consumer checks fail before the repair.
The same omission affects ordinary arithmetic errors and later identity or
retention failures. It does not accept an invalid category, refute a candidate
or invalidate an existing complete proof, but misdirects research feedback.

The single `run_real` execution owner now annotates every ordinary `Exception`
with its actual stage and preserves the cause. Existing typed receipt/domain
classification remains unchanged. `KeyboardInterrupt` and `SystemExit` still
propagate as process interruptions; the existing cleanup remains responsible
for unpublished staging. No new exception hierarchy, protocol, recovery
service, source lock or verifier is introduced. Same-cause inspection includes
completion, bound receipt classification, method feedback, worker retries and
actual lattice receiving. Other message-bearing fixtures deliberately test
that wording has no authority and remain intact.

Qualification on the repaired source:

- **35 unit tests pass, 2.996 s**; whole process **3.94 s**, maximum RSS
  **163,577,856 bytes**, zero swaps. This includes the complete category-handoff
  module, actual valid/uninterpreted input, proof-only and resource readers,
  changed-target/corruption refusals, scalar/nonpointed and matrix navigation,
  constructor failures, typed receipt/feedback and all four worker stage faults.
  After identity/retention failure, the newly completed proof remains readable;
  a failed retry never borrows an earlier terminal, and subsequent success
  preserves the original category and scoped identity.
- The complete evidence-boundary script passes in **5.97 s**, maximum RSS
  **123,813,888 bytes**, zero swaps. Its existing three complete scalar
  production paths and unchanged original-result reads remain qualified.
  Seven stage entrypoints each exercise their earlier error, `MemoryError`
  and `ArithmeticError`; all 21 remain unresolved at the correct stage.
  Both process-interruption controls propagate unchanged and leave no
  unpublished staging. Synthetic proof controls remain explicitly synthetic.

The linked [shared-guide review](active-documentation-inventory-2026-09-24.md#theory-to-physical-research-boundary--2026-09-29)
corrects research-entry and available-resource guidance without changing
physical assumptions. Net executable change is **zero files /22 added lines**,
21 of them controls. There is no new scientific predicate, exact format,
category, live-model experiment, numerical implementation or heavy computation.
Tests clean their own disposable roots; no retained source/environment/data
copy or background process is created. Ordinary G0/G1 is not rerun here, and
the earlier `2263c376` gate is not claimed for this later change.

Conclude this bounded defect. Receive this explicitly scoped correction with
the existing fixed candidate before closing its feedback/consumer acceptance;
it does not silently advance that candidate to the whole development HEAD.
Independent receiving, the joint structural/scale decision and whole M3
closeout remain open. Do not expand exception management or repeat unrelated
mathematical cases to compensate for this feedback repair.

### Gate consumer correction

The subsequent ordinary G0/G1 on frozen `df0eb29d` stops with two failures
in the 15-test `presented_test` module: **516.94 s**, exit **1**, maximum RSS
**2,147,139,584 bytes**, zero swaps. Both are the F/R decoder control's old
assertion that a resource exception leaves the outer evidence bridge unchanged.
The bridge now correctly preserves it as the cause of the stage-bearing error.
This is a missed qualification-consumer migration, not a changed mathematical
verdict; neither failure is omitted from the run record.

Review of the direct bridge callers, worker classification, closed-object
scalar boundary and adjacent fault controls finds no additional raw-memory
exception dependency. The lower verifier still propagates allocation failure
without fabricating a receipt; ordinary arithmetic/runtime predicate failure
can retain an `IMPLEMENTATION_FAILURE` receipt. Both remain unresolved at the
outer verification stage. Existing direct bounded-search/batch resource tests
exercise different owners and keep their original exception semantics.

The presented control now checks the single existing bridge contract, original
resource cause, actual stage, absent invented receipt and staging cleanup. It
also covers arithmetic failures at both F and R. All 21 existing evidence-stage
faults now explicitly check that the original exception/cause survives; the
two process-interruption controls remain unchanged. No production code,
exception layer, mathematical predicate or data format changes.

Focused qualification passes: all **15 presented tests** in **0.762 s**
(whole **1.64 s**, RSS **115,736,576 bytes**), **20 worker/handoff tests** in
**1.140 s** (whole **2.11 s**, RSS **128,991,232 bytes**), the existing method
outcome-feedback control, and the complete evidence script in **5.94 s**
(RSS **124,649,472 bytes**). All measured processes have zero swaps.
The executable delta is seven control lines, no new source file. The failed
gate and focused logs remain at `WORK/theory-stage-gate.s1r94PQB`; its observer
is closed. The repaired-source ordinary gate was still due at that checkpoint.

### Qualified follow-through

Ordinary **G0/G1 passes on frozen `6dd38bbc`**, including the control migration:
**797.70 s**, exit **0**, maximum RSS **3,023,847,424 bytes**, zero swaps.
The command is `scripts/prepush_suites.sh`, without `--theory-regressions`,
using the existing qualified environment and one thread per numerical library.
All 15 presented controls, 37 common Worker/method controls (**139.911 s**),
29 shared category/physical/numerical joins (**10.649 s**) and the final fixed
native scientific kernel pass. This is qualification cost, not a controlled
performance gain, all specialized theory assurance or a new category proof.

The passing log, exit and launcher remain at
`WORK/theory-stage-followthrough.JuTj6ot1` (**716 KiB**); the first failed gate
and focused logs remain at `WORK/theory-stage-gate.s1r94PQB` (**504 KiB**).
The second run reused the same source worktree only after the first process
ended, with a fresh output root. After final terminal, clean-source and open-file
checks, both observers and empty temporary directories are closed and the
**93 MiB** source worktree is removed. The actual sources remain recoverable
from `df0eb29d` and `6dd38bbc`; the shared environment, original scientific
data and other owners' work are unchanged.

Conclude this failure-boundary qualification. Receive `df0eb29d` together with
the test-consumer follow-through `6dd38bbc` as the explicit correction to the
fixed candidate, not a moving branch-head requirement. The separate
[measured-constraint design co-review](active-documentation-inventory-2026-09-24.md#measured-constraint-category-hypotheses--theory-co-review-2026-09-29)
does not implement an inverse route or add a release gate. Actual receiving,
shared semantic review and the sufficient joint P1-R structural/scale plan
remain open; this passing gate does not close M3 or authorize publication.

## Complete causal failure accounting — 2026-09-29

A bounded research-chain review after `554e6747` found a correctness defect
in the shared validation owner, not a reason to add another error protocol.
Its cause reader stopped after twelve exceptions. Controlled deep-chain
inputs reproduce both wrong directions: a nested operational/domain failure
under an outer parameter error becomes `verifier_rejection`, while a valid
deep typed parameter rejection becomes `unresolved`. The same truncation can
lose the evidence owner's recorded stage. These are fault-injection results,
not a claim that an original campaign encountered that chain depth.

The affected responsibility is shared by outcome classification, stage
attribution, saved-execution extraction and pair-failure diagnostics in
`search/programs/validate.py`. Review of the proposal/completion/verification/
identity/evidence/backend stages found no second general cause walker to
replace. Method ingestion's immediate typed incomplete-input cause has a
different owning contract; backend result classes and receipt predicates
remain unchanged.

The existing walker now reads the complete selected cause/context chain and
ends cycles by object identity. There is no arbitrary depth cutoff, recursive
walk, new exception envelope or parallel classifier. Operational failures and
domain limitations retain their current precedence; a diagnostic message
still cannot create a mathematical verdict. Exact receipt binding and fresh
proof requirements are unchanged.

The new regression first fails on the old source. After repair, it and the
existing bound-receipt/outcome controls pass (two tests, 0.119 seconds).
Coverage includes explicit and implicit causes beyond the old cutoff, cycles,
all four recorded stages, and actual worker candidate/attempt/ledger reads
without a fabricated negative proof. Three additional method outcome,
backend-feedback and retained nonresult-reader controls pass in 0.454 seconds.
An initial supplementary invocation had an invalid module name; the corrected
explicit selection passes. The complete native-enabled worker module then
passes all 49 tests in 483.610 seconds, including ordinary matrix N/F and N/F/R,
subcategories/products, original reads and failed-retry accounting. This is
52 distinct worker/method controls, not a full release gate. Lifecycle,
20 privacy self-tests, scoped privacy, ledger and diff checks also pass.

The test-inclusive source delta is +56 lines /zero files: 54 regression lines
and two net production lines. The current census is 451 /215,277. No source
contraction, performance gain or general architecture completion is claimed.
The test process is closed and its ordinary temporary roots are disposed of;
there is no new frozen checkout or persistent research archive for this repair.

This is a scoped P0 correction within the existing P1-A/P1-R owners, not
completion of the whole structural plan. It changes neither mathematical
predicates nor schemas, creates no source/environment/evidence copy, and does
not automatically extend the fixed receiving cutoff. Receive this correction
explicitly with its affected failure-feedback consumers; source synchronization
alone is not independent acceptance. No full release gate or publication is
claimed here.

## Paged method history without changing research accounting — 2026-09-29

A scripted 1,000-experiment control against `bff8b11b` returned 2,195,984
JSON bytes from `feedback` and 2,213,475 from `read_method`. Feedback also
visited every available retained failure, independently of which experiment
the researcher needed. This is a research-usability gap after experiment
quotas were removed, not a slow coherence kernel or a need for another memory
system. The control contains recorded operational failures, not new categories.

The existing method owner now shares scoped history selection and report reads
between current feedback and authorized prior-method inspection. These views,
matrix-comparison rows and method indexes use one small paging implementation:
one-based `start`, default `limit=16`, maximum 32, exact totals and next positions.
Counts and candidate membership still cover the complete selected method/version;
an explicitly requested partition is not narrowed to the displayed page.
An explicit report reference selects that one experiment even off-page.
Only returned failures are diagnosed; prior reads reuse recorded diagnoses
without executing or reopening proofs. There is no persisted format migration,
cache, new permission, scientific cap, source lock or changed verdict rule.

On the same control the default responses are 36,299 and 53,690 bytes, respectively,
while both still count all 1,000 outcomes. This measures view size, not verifier
acceleration or a fixed byte bound for explicitly selected reports/source.
The host's complete final-accounting ledger remains unchanged: its callers are
the run surface, not a paged scientific-history view. The shared category-resource
reader's separate key-pagination defect remains with full-chain; this change
does not replace that repair or touch its dirty worktree.

The original model-generated affine rank-11/max-multiplicity-9 method at
`WORK/theory-affine-method.6FOS17Nj/worker-01` has also been read through both
versions. Joining the new pages gives exactly the old source/helpers/statement,
notes and experiment/validation values. Its complete verified category remains
identity-unresolved. Python-level mutation/process hooks refuse writes and
execution during those reads; this is read-only control evidence, not an OS
sandbox claim. Original proofs and source are not copied or recomputed.

All 18 advertisement/boundary tests pass, including three new pagination
controls. The old source fails the default-view and off-page-diagnostic controls.
Tests cover full traversal, empty/invalid pages, off-page report selection,
unchanged originals, prior-version reads, index-only listing, withdrawal state
and full-scope partition membership. Seven existing yield-report controls also
pass, confirming that the complete final accounting remains unchanged.

The frozen `3e316ed4` source then passes all 11 selected native-enabled method
regressions: complete matrix N/F and N/F/R, scoped C7 comparisons/partitions,
typed negative/nonresult feedback, historical failure inspection, explicit
revision, original reads and Python/Julia reuse. The actual 17-experiment local
and reused methods retain complete counts across two pages without requiring
another method or version. Test time is **803.172 seconds**, whole process
**804.08 seconds**, maximum RSS **2,353,479,680 bytes**, zero swaps, exit zero.
This is **36 distinct focused tests**, not a new full gate, model study,
independent reproof of the native algorithms, receiver acceptance or M3.
Lifecycle, task ledger, 20 privacy controls, scoped privacy and diff checks pass.
The skill's generic validator could not run because the configured and default
Python environments lack PyYAML. Its unchanged two-field frontmatter passes
the available Ruby YAML parser; the changed instructions were reviewed directly.

Reproduction is `WORK/theory-history-view.xdIRFF5a/probe.py` with `probe.json`.
After terminal and open-file checks, the clean **93 MiB** frozen source, empty
temporary directory and one passive observer are removed. The source remains
recoverable from `3e316ed4`; the launcher, complete compressed log, exit/time
markers and read/cost probe are retained. Original research evidence and the
shared environment are untouched; no task or watcher from this unit remains.
The production delta is +36 lines and regression delta +127, with no new source
file; the test-inclusive census is 451 /215,440. The gain is one consistent,
usable read path, not source-count contraction or completion of the joint
P1-R structure/scale plan. Receive the code and paging instructions together;
the earlier fixed receiving cutoff is not silently enlarged.

## Cocycle-induced braided symmetry in original D(A4) coordinates — 2026-09-29

**Question and outcome.** Can the existing method/report/verification chain
construct a braided symmetry beyond group-automorphism pullbacks, on the
original complete rank-14/max-multiplicity-2 D(A4)? Yes: an untrusted Python
method produces a full witness with **497 fusion-channel maps**, including
all **23 two-dimensional channels** and units. The existing exact C7 owner
accepts it against the original **62,317 F /539 R coordinates**. No production
source, trusted mathematical predicate, schema or research framework is added.

The construction uses a sign-valued normalized two-cocycle obtained from
explicit lifts of A4 to SL(2,3). The literature motivation is the center
transport of a tensorator in [Davydov, Section 2.4, pp. 7–9](https://arxiv.org/pdf/1312.7466v3)
(`scientific-ref:Davydov_center_tensorator_transport@arxiv_1312_7466v3`).
[Nikshych–Riepel, Section 8.3](https://arxiv.org/pdf/1309.5026v1) supplies the
known A4 classification context
(`scientific-ref:Nikshych_Riepel_A4_symmetry_context@arxiv_1309_5026v1`), not
authority for the computed witness. This is a newly executable known-case
construction in the repository, **not a new category or mathematical novelty**.

For an input grade x, the local convention transports the action by
`rho'(g)|x = beta(g,x) / beta(g*x*g^-1,g) * rho(g)|x`. Exact graded intertwiners
and the tensorator then transport every original binary splitting basis;
the existing matrix witness checker sees complete F/R, not character data
or a family name. The result fixes all electric simple objects and swaps
`3:0 <-> 3:1` and `3:2 <-> 3:3`. Its object permutation is involutive; a
coherent C2 action for this new witness is **not** claimed.

Three confined method experiments exercise the actual Worker interface:

- A malformed cochain yields `implementation_failure`, with no candidate
  or negative category proof.
- The full valid report yields `EQUIVALENT` through C7 in **25.150 s**.
- Scaling selected multiplicity-two witness blocks by two preserves their
  invertibility but breaks an F equation. C7 returns `unresolved` with
  `WITNESS_REPLAY_FAILED` and the specific failed equation. This rejects
  the supplied witness, not the category or the existence of another witness.
  The comparison takes **20.389 s**.

Method times are **0.996 /1.138 /1.132 s**; the whole qualification process
takes **53.77 s**, maximum RSS **2,211,610,624 bytes**, zero swaps. These are
complete-path observations, not a speedup benchmark. Feedback still labels
reports untrusted; the worker creates no new category or validation record.

An independent finite-integer driver checks all **144 cochain values**, 24
unit conditions, and all **1,728 equations each** for the two-cocycle, action
law and tensorator equivariance. An asymmetric commuting pair proves this
cochain is not a coboundary. Substituting the commuting-pair shortcut
`beta(g,x)/beta(x,g)` into the full noncommuting action instead fails **672**
action equations. This is a local convention/adaptation check, not an
external-paper error claim or independent reproof of the entire category.

A second finite check tries all **144 images of a verified generating pair**,
obtains all **24 group automorphisms**, and checks their complete multiplication
tables. Original exact graded traces give only **two group-induced object
permutations**; neither is the new permutation. A concrete trace mismatch
is retained for every automorphism. This exclusion takes **1.42 s** and
**151,633,920-byte RSS**, with zero swaps. It does not enumerate all braided
autoequivalences or construct their coherence data.

The original complete source and relabelled-target proofs are reopened, not
recomputed or copied. A separate read-only join checks that the source is
exactly the retained parent and that every target N/F/R value is its stated
relabeling. Final positive-pair and nonterminal-diagnostic reads run with
subprocess creation refused. An initial post-cleanup probe omitted the retained
roots and then selected the positive-proof reader for a failed witness; both
were correctly refused. The corrected probe uses the existing authorized
roots and failure view, without changing production readers or proof rules.
All **74 original files** remain byte-identical. The ordinary finite report,
typed-failure and pair-evidence paths suffice; experimental checks cannot
approve themselves or relax acceptance.

Conclude this finite question. Its gain over another scalar micro-optimization
or repeated finite partition is an executable cohomological construction on
genuine multiplicities through existing tools. It does not make full D(A4)
symmetry classification, gauging this action, larger parameters or another
model trial the next release prerequisite. The current source census remains
**451 /215,421**, and the source-backed joint P1-R gaps remain open. There is
no new receiving commit: full-chain is reviewing numerical increments, so
the answered coordination question does not block independent theory work.
The fixed theory receiving cutoff remains unchanged.

Evidence and experiment source are under `WORK/theory-cocycle-symmetry.jyum3NMn`:
`summary.json`, `cocycle-check.json`, `automorphism-check.json`,
`evidence-join.json`, `closeout-read.json`, the registered method, controls and
complete C7 records. After terminal and open-file checks, the owned **93 MiB**
expanded source, empty temporary directory and passive observer were removed;
**432 KiB** remains. The final read passes after that cleanup. Scientific
reference validation (**77 dependencies**), **20 privacy controls**, scoped
privacy, task-ledger and diff checks pass; the new local report links were
reviewed against their actual targets.

The production source is recoverable from `fbe5d855`; the original proofs
remain at their existing locations. No remote publication, full G0/G1,
independent receiving, whole P1-A/P1-R or M3 completion is claimed.

## Original-proof tensor autoequivalences — 2026-09-29

### Scientific selection and finite result

After the original S16 metric unit, the next selected question was whether
object conjugation `(a,b) -> (b,a)` on the complete nonintegral A2 level-5
triality-neutral parent has an explicit tensorator in its stored gauge.
This rank-7/max-2 input uses genuine multiplicity and categorical data alone,
unlike the earlier group/module-derived witnesses. It was selected over
another S16 follow-through or a new optional unitarity interface. The finite
first ansatz was a diagonal sign on every fusion-space basis vector, with
canonical units; no general existence or classification claim was assumed.

The existing confined Julia method receives the original proved parent through
`input_files`, without re-completion or re-verification. Its exact coefficient
comparison and GF(2) constraints return `research_report`, not a candidate or
verification. The ansatz fails after 197 nonzero F constraints and 13 unit
constraints, in **21.254 s**, sampled peak RSS **731,807,744 bytes**. The complete
method driver takes **22.51 s**, maximum RSS **732,250,112 bytes**, zero swaps.

The precise obstruction is the F coordinate
`0,3|0,3|1,1|2,2|2,2|0,3|1|1|1|1` and its object-conjugate coordinate
`3,0|3,0|1,1|2,2|2,2|3,0|1|1|1|1`.
Their original exact literals are respectively roots of

```text
p(x) = 7x^4 - 6x^2 + 1
q(x) = 14x^4 - 16x^2 + 1.
```

An independent rational-polynomial check, without the method's QQBar root
arithmetic, verifies the Bezout identity

```text
((78 - 56x^2)/47) p(x) + ((28x^2 - 31)/47) q(x) = 1.
```

Both polynomials are even. Their selected roots therefore cannot agree up to
sign, as the diagonal-sign F equation would require. An equal-polynomial
control does not produce this obstruction. This excludes **only that ansatz
in the original gauge**, not a general tensorator, a coherent action or the
already-proved category. Arbitrary diagonal scalars and matrix-valued maps are
not classified. Broader A2 solving was not selected automatically.

### Concrete tool gap and shared responsibility

The study exposed a more immediate research-tool gap: the public
`compare_matrix` entry refused a supplied witness when both endpoints were the
same complete presentation. The existing native full-gauge checker already
supports this mathematics. Prior symmetry studies worked around the interface
by validating a separately relabelled presentation. That is unnecessary when
the scientific question is a specified autoequivalence of one original parent.

The original D(A4) cocycle-induced witness reproduces the refusal on source
`045e0619`: `unresolved`, stage `parents`, before any native witness check.
The scoped repair follows the existing whole chain:

- The worker selects the same original proof twice and supplies the complete
  object map and all invertible channel maps. One original parent enters the
  supplied-parent collection; the pair has that same checked proof in both
  endpoint roles. Conflicting proofs or incomplete parents are not collapsed.
- Python and native pair intake permit identical endpoints only when their
  complete subject/receipt bindings agree. No new category, proof format,
  special-purpose verifier or current-code lock is introduced.
- A supplied witness always traverses full C7 equations and serialized replay,
  even when the object is equal to itself. Failure remains unresolved and
  does not trigger gauge search, acceptance or categorical distinctness.
- Without a supplied witness, identical complete subjects retain their
  algebra-free equality result. Original evidence reading stays read-only.
- Selected partitions check self-map evidence, but a positive self-map adds
  no comparison edge or distinct class. Duplicate records and self-distinctness
  remain errors. The lower-level NF-only partition keeps its existing profile;
  the public worker's explicit NF/NFR partition semantics are unchanged.

The distinct-parent supplied-family contract remains unchanged. Callers wanting
an autoequivalence select **one original proof twice**; this is not a facility
for silently replacing two unequal proof histories of an identical subject.

### Actual consumer qualification

The retained D(A4) rank-14/max-2 parent and the existing nontrivial cohomological
object action provide an actual matrix consumer. After removing only the old
target-label prefix from the proposed witness, the public same-proof call
passes complete C7 and certificate replay in **24.144 s**. It checks all **497
channel maps**, including **23 two-dimensional channels**, against the original
F/R. A wrong but invertible control remains `unresolved` in **19.742 s**, with
`WITNESS_REPLAY_FAILED` and the failed F equation
`(0:3,0:3,0:3;0:3)`. Neither comparison constructs a candidate, copies the parent
archive or runs C4 again.

The first qualification driver then incorrectly passed this NFR parent into
the deliberately NF-only lower-level partition API. Its refusal was correct.
That failed driver log is retained; the test was corrected, not the profile
boundary. Both already-completed C7 results were reopened rather than rerun.
Recorded self-map and historical A2-method reads pass with process launches
and current-source snapshot construction refused; **26 original proof/run
files** remain unchanged. The witness-free equality control also passes
without a backend call.

The **22 focused interface/partition tests**, three pair/parent/replay contract
groups, lifecycle check, **77 scientific-reference dependencies** and **20
privacy controls** pass. The existing complete native NF/NFR worker regression
also passes: both scientific profiles, ordinary equivalent/distinct pairs,
wrong and accepted self-maps, timeout/operational controls, generated-report
witnesses, selected partitions and cross-program/original-proof consumers.
It takes **647.241 s** inside the test (**648.30 s** whole command), maximum
RSS **2,382,479,360 bytes**, zero swaps. The six changed executable source/test
files match the frozen qualified snapshot exactly. No full release gate or
downstream acceptance is claimed.

Evidence resides at `WORK/theory-a2-conjugation.sYzASAZr`: original method
report, independent `ansatz-obstruction.json`, before/after same-proof C7
records, source increment over `045e0619`, and qualification logs. The scientific
ansatz result is not a new-category or symmetry-nonexistence result. The
interface repair makes already-supported exact mathematics usable without
duplicating parent categories; it is not a universal symmetry solver or
whole P1-A/P1-R closeout.

After terminal, process and open-file checks, the owned **93 MiB** source
expansion, empty temporary directory and passive observer are removed.
**932 KiB** remains. The original self-map and historical-method reads pass
again after cleanup with backend launches and current-source snapshots
forbidden; the same 26 files remain unchanged. Actual source is recoverable
from the baseline and retained exact increment, now included in this delivery's
Git history. No scientific parent or completed proof is removed. The physical
census is **451 executable files /215,461 lines**: unchanged file count and
40 additional lines, mostly regression controls. This work simplifies the
research path; it does not claim whole-repository size or receiving closure.

## Original A2 zero-support obstruction — 2026-09-29

On `73b0191e`, the finite question is whether the original rank-7/max-2 A2
parent admits **any invertible diagonal channel tensorator** for the object
map `(a,b) -> (b,a)`. This is broader than the earlier signed-diagonal ansatz,
not arbitrary matrix symmetry or a new release requirement. It was selected
against adding an optional unitarity interface or starting a generic matrix
solve. A cheap support check ends the question before either solver is needed.

For a diagonal channel gauge, both induced path gauges are diagonal, so every
F entry is multiplied by a nonzero scalar. Zero support must therefore agree
after the specified object pullback. This follows directly from the matrix
gauge action in [Hagge--Titsworth, Definition 3.1, equation (14)](https://arxiv.org/pdf/1509.03275v1)
(`scientific-ref:Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1`)
and the repository's `GaugeClasses.verify_matrix_parent_gauge_witness`
convention. No multiplicity-free classification theorem is applied to this
multiplicity-bearing category. General GL transformations can change support.

The existing confined Julia method/report owner scans every **9,360 F and
148 R coordinate** using exact algebraic zero decisions. It finds **544 F
support mismatches**, no R mismatch. One sufficient obstruction is:

```text
target: 0,3|0,3|1,1|2,2|2,2|1,1|1|2|1|1
source: 3,0|3,0|1,1|2,2|2,2|1,1|1|2|1|1
target value: root 1 of 14 x^4 + 4 x^2 - 1
source value: 0
```

The polynomial's constant term is -1, so none of its roots is zero; no
floating-point identification or root-order guess is needed for this
obstruction. An independent Python rational/integer-polynomial scan agrees on
the entire F/R denominator. A symbolic 4-by-4 Kronecker calculation checks the
diagonal specialization, and a non-diagonal invertible matrix control confirms
why the same support argument cannot exclude general GL maps.

The identity-object-map control has no support mismatch and is reported only
as `not_excluded_by_support`, not as a newly proved symmetry. A non-unit-fixing
input produces `implementation_failure`, no candidate or category refutation.
Tampering with the independent certificate or asserting an obstruction for the
identity control is refused. The ordinary feedback and an authorized later
worker read retain both reports as **untrusted research**, with complete
accounting of two reports and one failed input. They create no category,
validation, C7 distinctness record, schema or production module.

The three method calls take **20.744 /23.247 /22.566 s**; the complete process
takes **67.77 s**, maximum RSS **708,460,544 bytes**, zero swaps. This is a
finite necessary-condition cost, not a measured speedup over a full solver.
All **29 original proof files** and **20 original method-history files** remain
unchanged in their respective reads; history reading launches no backend or
current-source snapshot. No new source checkout or parent copy is retained.
The compact method, logs and independent certificate are in
`WORK/theory-a2-support.PWjkCNBQ` (`summary.json`, `independent-check.json`,
`read.json` and their source drivers), with no remaining process.

Conclude this ansatz. Non-diagonal monomial or dense tensorators remain
unresolved; the category, general symmetry existence, classification and
novelty are not refuted. Do not automatically turn those open alternatives
into the next unit. Trusted production code and the 451-file/215,461-line
census are unchanged; this scientific result is not P1-R contraction, a new
receiver requirement or whole P1-A/P1-R closeout. The fixed receiving cutoff
and all fourteen remaining duties are preserved.

## Original reports as research inputs — 2026-09-29

This unit addresses a concrete research-chain gap instead of continuing the
A2 ansatz automatically. On `888ecac1`, an authorized later worker can read an
original report with `read_method`, but cannot select it directly as a method
input or a supplied matrix witness. Transcribing large matrices into a tool
call or rerunning their producer is unnecessary work.

One shared selection/read owner now serves `run_method`/`apply_method.input_files`
and `compare_matrix.supplied_witness`. A local report uses its experiment path;
an earlier report uses `{method_root, report_path}`, selecting a permitted root
name and its recorded experiment path. This distinguishes original and reused
occurrences, unlike the short `v0001/0001` reference alone. No new store, memory
layer, report proof, source/version lock or authorization scheme is introduced.
Reports keep their original JSON bytes for confined inputs; the comparison
records its resolved exact witness through the existing evidence owner.
Completed comparison reading does not depend on later report contents.

Focused controls cover exact large integers and matrix values, local and
reused consumers, distinct occurrences, unauthorized/ambiguous roots, host
paths, unreadable/non-object/nonfinite/duplicate-key reports and malformed
indexes. Refused inputs leave no experiment or reuse accounting and can be
retried. The shared JSON-object reader also makes non-object historical indexes
a typed refusal for method listing/inspection/reuse instead of an internal
attribute error. A report claiming `PROVED` without original positive parents
cannot establish a comparison.

The actual consumer uses the earlier D(A4) rank-14/max-2 cocycle report: a
confined Python method removes its declared target-label prefix and selects
the original receipt, without changing matrix entries. A separate later worker
reads that report through the new selector and checks the complete braided
self-map. All **497 channel blocks**, including **23 dimension-two blocks**,
reach exact C7. The valid witness passes in **32.210 s**; the wrong invertible
control remains `unresolved`, with its failed F equation, in **28.585 s**.
Whole consumer cost is **62.88 s**, maximum RSS **2,128,527,360 bytes**, zero
swaps. No new category or parent proof is generated; all **27 original
proof/history files** remain unchanged. Recorded comparison reading succeeds
with backend execution and current-source snapshots forbidden. This qualifies
input reuse, not a new mathematical discovery or measured algorithmic speedup.

The initial local driver used the collection name as a tool namespace and was
refused before comparison; the corrected driver uses the existing
`method-development.compare_matrix` entry in free exploration. That attempt is
not a scientific negative. Logs, source increments and the actual consumer are
retained in `WORK/theory-report-input.k1FDbga2`.

The native worker regression reuses its existing complete Rep(A4) NF/NFR
subjects. NF checks a local generated report; NFR checks a separately
authorized producer, including a singular witness and the same original-read
and partition controls. The first NFR fixture incorrectly selected a result ID
from a proof-only directory; refusal before report execution was correct.
The fixture now names the original receipt ID. No production intake boundary
was relaxed. The failed log and exact source increment are retained, separately
from the corrected qualification.

Final qualification: **27 focused controls pass** in **4.392 s**. The complete
native NF/NFR regression passes in **800.003 s** (**801.30 s** whole process),
maximum RSS **2,374,107,136 bytes**, zero swaps. Its frozen production/test bytes
match the final changed source. Lifecycle coverage and self-tests, 77 registered
scientific references and their controls, 20 privacy controls and scoped diff
checks pass. This is affected-chain qualification, not a full release-gate or
live-model rerun, independent receiving or whole-repository closeout.

The shared owner removes duplicated report selection while adding a useful
input path: **31 more production lines and 113 more test lines**, no new
executable file. The census is **451 sources /215,605 lines**; this is research
usability and responsibility unification, not physical contraction or a
solution of the joint P1-R scale gap. Conclude this intake unit; no report
framework or automatic continuation of the A2/D(A4) case is selected.

After terminal success and a no-consumer check, the owned 93 MiB snapshot,
empty temporary directory, failed setup copies and finished observer are
removed. The source remains recoverable from Git and the exact increments;
compact evidence remains under the named work root. Before/after-cleanup
reads preserve all **26 producer/comparison/original-proof files**, launching
neither a backend nor a current-source check. Other-owner processes, original
DBs and proofs are untouched. The fixed receiving cutoff and fourteen
remaining release duties are unchanged; no accepting commit is implied.
