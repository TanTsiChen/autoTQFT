# Theory contract and defensive-machinery audit

## Conclusion and scope

At the audited baseline, the theory implementation had a systemic boundary-design problem, not just
the wording regression reported on PR #66. Ordinary scientific values have
accumulated document identities, source inventories, authority declarations
and checks of those declarations. Some prevent mathematically unchanged work
from proceeding. Others add maintenance and serialization without supplying a
scientific proposition.

The target is minimal design and minimal protection: remove unnecessary
mechanisms, not accelerate hashing or add a compatibility framework. Ordinary
in-process calculation should not mint or check content addresses. Validate
scientific input at its actual boundary, pass the checked value, and verify
the complete output. Use a checksum only at a concrete retained-data boundary
where it has an identified consumer; do not propagate that requirement into
every intermediate function.

Audited baseline: `6bff7ab9`, theory worktree. The initial audit was read-only.
The implementation follow-through below records the subsequent local changes
and their actual validation scope separately; original databases remain intact.

Static coverage included the six live theory packages, their protocol and
schema consumers, native Julia identity/verifier/solver bindings, the flat
external-source readers, and relevant tests and development-gate routing.
The six packages contain 78 non-test Python files /33,038 lines and 30 Python
test files. This is a scoped census, not the whole repository or an estimate
of removable lines. Mathematics, interfaces and scaffolding coexist in these
files; their size alone does not justify deletion.

The initial diagnostic coverage was deliberately small: all 21 registered structured-input
routes, one real retained scalar-subcategory vertical, and two isolated
boundary checks. It does not establish that every legacy protocol or
scientific algorithm has been exhaustively audited.

## Findings

### 1. All 21 structured-input routes bind acceptance to descriptive text

Confirmed with an in-memory controlled edit. For each constructor in
`completion/finite_symmetry.py:FAMILIES`, an originally accepted parameter was
built. A trailing space was added to a descriptive stratum field, using the
existing document builder to produce the resulting stratum. The mathematical
parameter body, excluding its stratum reference, remained exactly unchanged.
The original parameter was rejected in **21/21** cases; a newly built
parameter passed. Removing the patch restored acceptance.

Owners:

- `search/presented.py`: SCALAR, FUSION and BRAIDED;
- `search/subcategory.py`: the three complete subcategory profiles;
- `search/representation.py`: six representation/double construction routes;
- `search/quantum_group.py`: A1 and SO(5);
- `search/pointed_quadratic.py`: bicharacter and three quadratic profiles;
- `search/braided_ty.py`: V4 and E3;
- `search/deligne.py`: the scalar product parameter.

The changed fields were `parameter_rule`, `selection_scope`, `intended_use`,
or the human-readable TY group description. No mathematical domain, fusion
table, F/R coordinate or theorem premise was changed. This demonstrates a
shared latent failure mode; it does not assert that all 21 routes have already
experienced a historical regression.

**Remove:** prose-derived stratum equality as input admission. A single
proposal needs its construction kind, exact parameters and output profile,
not an identity of today's description of the whole search domain. A finite
coverage study may separately record its selected domain; that is not an
ordinary candidate-validity condition. Restoring one old sentence alone does
not close this finding.

### 2. Completed subcategory reads still enter today's proposal validator

Confirmed through the real public producer and reader, without mocking the
verifier. A full subcategory of the trivial braided Z2 presentation reached
`TERMINAL_COMPLETE_VERIFIED_IDENTITY`. `evidence.finite_symmetry.reopen` passed.
Changing only the stratum description as above then produced:

```text
finite-symmetry recorded proposal closure is invalid
  -> subcategory parameter changed its exact contract
```

Restoring the description made the same untouched archive readable again.
The disposable diagnostic directory was removed on exit.

Cause: `evidence/finite_symmetry.py:_closed_construction` calls
`search/subcategory.py:check_presentation`, which calls `validate_parameter`.
The comment that recorded reads do not rerun today's parameter validator is
therefore false for this branch. The original PR finding's unaffected
completed *presented* results must not be generalized to all families.

**Remove:** the current-proposal dependency from recorded scientific reads.
Check the retained parent/child coordinates and proof subject directly.
Do not rewrite an old result or reconstruct its parameter using today's text.

### 3. Single-object construction still has a multi-document identity chain

The ordinary `complete_candidate` call returns six separately referenced
members: source candidate, source parameter, stratum, ruleset, construction
and complete presentation. Family implementations repeatedly implement the
same document/reference/ID machinery. The full presentation is embedded in a
presented parameter and again in its construction, as well as being emitted
as the complete presentation. Generic completion additionally has request,
bundle and per-occurrence origin envelopes.

The previous removal of single-output batch wrappers was useful but did not
remove this lower-level duplication. A different scientific role does not by
itself require a new document, identifier, schema or source fingerprint.

**Contract:** ordinary construction returns the complete mathematical object
and the small amount of method/input metadata a real consumer needs. Keep
multiple outcomes and the selected denominator when actually enumerating;
do not impose that archive protocol on a single supplied category. Store a
large N/F/R payload once at the retained-data boundary, not once per wrapper.

### 4. Repeated validation and serialization inside one operation

A profiled real scalar-subcategory `complete_candidate` call made two
`validate_parameter` calls, four `stratum_document` calls and two
`ruleset_reference` calls, reading the same constructor source twice. It made
four scalar complete-spec checks and 29 `canonical_bytes` calls. The scalar
check delegates to the shared category check: these are not eight independent
mathematical validations. The recursive `copy_exact` call count is likewise
not a count of whole-presentation copies.

The repeated stratum/ruleset generation follows directly from completion
assembling references and construction assembling the same references again.
Parameter-reference generation also revalidates parameters before construction
revalidates them. The retained construction join then adds another boundary.

**Remove:** reconstruction and serialization used only to compare a value
with itself along the same owned call chain. Keep independent exact category
verification and validation of genuinely new/untrusted data. This is not a
request for persistent caches, global validation tokens or a new wrapper type.
No wall-time speedup for R4 or large matrix verification is claimed here.

### 5. The verifier's `reuse_key` has no operational reuse consumer

`verification/receipt.py:reuse_key` hashes a second projection of the receipt,
including runtime, implementation, component closure, plan and process flags.
Every receipt builder fills it; `validate_scoped` recalculates it. Repository
code searches found only its producer, validator, schema and tests, not a
cache/reuse decision that consumes the key. The enclosing receipt already
has its own body-derived identifier.

**Remove:** this unused secondary identity and its exclusive machinery from
new ordinary execution. Do not invent a cache to justify keeping it. Preserve
old retained bytes where an actual reader needs them; an old field need not
be regenerated or used as a new execution gate.

### 6. Global identity-table locks couple unrelated capabilities

`identity/domains.py` pins the whole current table's digest and entry count
(125). `identity/spine.py` opens it at import. Julia `ScalarIdentity.jl` loads
another fixed table through `CanonicalIdentity.IdentityDomains` and a second
literal digest. These are distinct from the mathematical gauge/orbit work.

Confirmed: changing an unrelated `atlas_assembled_revision` domain in memory,
while leaving every based-ring and categorical-spine entry unchanged, rejects
the whole current table with `differs from its reviewed binding`.

**Contract:** use the few explicit semantic identity domains needed by each
consumer and test their meaning. Remove the global byte lock and unrelated
registry dependency. Keep actual canonical forms, equivalence scopes and
mathematical comparisons. Do not conflate an SP2 database address with proof
of equivalence, or rename recorded database identities in place.

### 7. Per-object implementation/attestation machinery exceeds ordinary needs

`verification/closed_object.py:_implementation_snapshot` reads and references
16 source/schema/registry files on the Python exact path. The resulting
implementation record, component closure and runtime attestation feed a
receipt, which is then wrapped and validated again. `local_batch.py` and
`completion/scalar.py` have additional worker snapshot/manifest machinery.

`backends/exact_runtime.py` also requires configured Project/Manifest bytes
to equal repository bytes. The native probe imports Hecke and Singular even
for selected kernels whose arithmetic does not use both packages. Recording
which environment ran is useful; equal metadata or an attestation digest is
not an independent scientific check.

**Contract:** record the actual source/environment once per necessary run or
selected retained study. Do not make ordinary in-memory mathematical results
build a source-artifact graph. Keep executable-cache compatibility checks and
the exact source needed for a selected independent replay at their own narrow
boundaries. Do not replace this machinery with another provenance framework.

### 8. Operational diagnostics have become acceptance conditions

`verification/closed_object.py:validate_kernel_batch` requires particular
observation/process counts and exact diagnostic key sets. For example, a
one-shot result requires one runtime observation and one runtime-binding
validation; persistent results require fixed worker-topology booleans.
Kernel, implementation, request, origin and receipt objects repeat many
`*_authority: false` and `*_computed: false` fields with strict field checks.

**Separate:** mathematical completeness, actual input/result association and
scientific outcomes are acceptance conditions. Process counters, messages and
ordinary execution topology are observations. A selected independence claim
can require real execution evidence, but self-reported false flags cannot
establish it. Keep useful internal progress; remove repeated declarations and
non-scientific counters from generic mathematical acceptance.

### 9. Whole-environment equality blocks an otherwise unchanged call

Confirmed: adding only an unused display-note variable to the supplied
environment makes `evidence/finite_symmetry.py:run_real` reject before input
or output preparation: `requires the current environment`.

**Remove:** equality against all of `os.environ`. Resolve the actual selected
backend and scientific controls, and apply the existing source-exposure
boundary. An unrelated environment entry is not a mathematical input change.

### 10. Experimental method reuse carries a second qualification workflow

`search/programs/method_development/verbs.py` retains source, helper kit and an
assembled program embedding those inputs, then binds source/statement/kit/
program digests into version and qualification records. Listing an available
method traverses the original worker ledger and reopens its qualifying
category results; applying it repeats selected checks. New outputs still go
through complete verification.

This is a design-reduction finding, not a claim that frozen methods currently
compare against today's source. Their recorded-source behavior is deliberate.
The question is why untrusted experimental execution requires a separate
qualification lifecycle in addition to output verification.

**Contract:** keep the actual experimental source, declared assumptions,
inputs, outcomes and useful failure history. Treat experiment history as
feedback, not authority to accept a category. Simplify method selection and
reuse without weakening execution confinement or allowing generated code to
modify the trusted checker. Coordinate the public tool change with its real
consumer; do not preserve every obsolete experiment by a compatibility layer.

### 11. Tests partly enforce representation instead of behavior

`identity/spine_canonical_layout_test.py` uses `inspect.getsource` to require
the literal strings `if coefficient == 0` and `if value != 0`, after already
checking sparse/dense behavior. Equivalent correct implementation changes can
therefore fail the test. Other suites repeat envelope shape, authority and
unused reuse-key expectations that should disappear with their owner.

**Replace:** implementation-text assertions with scientific behavior and
relevant cost controls. Keep exact mathematical reference cases and necessary
stored-identity examples; not every literal digest in a test is a code lock.
The 21-route descriptive-edit probe also exposes missing cross-revision input
tests; current-builder/current-validator round trips cannot catch that defect.

### 12. Resume and external evidence need explicit, narrow exceptions

`search/bounded_scalar.py` distinguishes conservative whole-ring attempt reuse
from completed-result reading. Its resume binding collects proposer/verifier
sources, runtime observations and control files, even at a fresh run. This
should be reduced with the execution owners, not generalized to every object.
Minimal interrupted-work recovery still must not reuse a computation whose
scientific inputs or producing method have been invalidated.

External-source readers bind captured source bytes and, for selected external
error claims, their original source occurrence. Witness and matrix-equivalence
readers also join certificates to the problem actually checked. These are
real scientific associations, not evidence that all intermediate documents
need hashes. Keep necessary original data and the association, once at the
appropriate boundary. A routine calculation must not inherit a complete
external-universe or release audit.

## Scientific boundary and execution order

Production DBs are not the only valuable data: original external evidence,
costly results and the input to a proof also matter. Protecting them means not
overwriting originals, not confusing proof subjects, and keeping recoverable
source where needed. It does **not** imply repeated hashing, immutable
intermediate envelopes, current-code equality or permanent compatibility for
disposable experiments. Generated-code confinement and source-blind study
isolation address different risks and are not removed with these protocols.

Refactor by complete responsibilities, in this order:

1. Cut the ordinary single-category parameter/construction/read chain over to
   mathematical fields and a small shared interface. Remove prose-derived
   admission and current-proposal validation from completed reads together;
   do not stop after restoring the old sentence. Exercise all served route
   profiles and the affected original-result consumers.
2. Contract verification/evidence assembly: one complete mathematical check,
   one result, one retained payload; remove duplicate source graphs, unused
   reuse identities, repeated authority fields and diagnostic admission.
   Keep full predicate coverage and wrong-subject/negative-result controls.
3. Simplify method research and bounded solver orchestration through those
   same owners. Keep actual complete batches and minimal interrupted-work
   recovery, not a general archive/qualification service around every call.
4. Remove global registry locks and source-text tests; retain the actual
   equivalence mathematics and relevant semantic regression controls. These
   disjoint cuts can accompany the earlier work without spawning agents.
5. Check real category-proposer and downstream category consumers on the
   contracted implementation. Retire predecessor code, exclusive schemas and
   tests in the same cutover; no parallel replacement framework. Independent
   receiving and publication remain separate from sender-side success.

This audit establishes concrete reduction targets and two scientific-input/
recorded-read failure modes. It does not close P1-A/P1-R, claim an exhaustive
correctness review of the mathematics, or claim that deleting hashes solves
the expensive R4 algebra problem.

## Implementation follow-through

The first implementation unit removes responsibilities rather than adding
exceptions for one old description or optimizing digest computation:

- All 21 structured routes now accept mathematical parameter bodies without
  parameter/stratum IDs or regenerated rulesets. Old incidental IDs do not
  control admission. The constructor returns complete data and useful method,
  group or representation information, not six reference/byte pairs.
- New retained constructions reference the single output `SPEC.json`; they
  do not embed it again or emit stratum/ruleset sidecars. Original candidate
  input remains recorded. Original v3/v4 readers remain, without rewriting
  those records or calling today's constructor/parameter validator.
- Subcategory reads directly check the recorded parent, selected tensor/dual
  closure and complete child coordinates. Primary and dependent readers join
  their recorded full kernel/parent/trace instead of rebuilding today's
  receipt or implementation declaration.
- New receipts have no unused `reuse_key`. Recorded optional reuse fields
  remain readable without recomputation; they are not a second proof identity.
- Python and Julia identity owners use their unchanged explicit semantic
  domains. The registry loader, global digest/count lock and exclusive table
  tests are retired; canonical forms and BR/SP2/refinement identities remain.
- Batch acceptance retains each subject, actual parent and complete exact
  kernel, not process counts, topology, diagnostic key sets or aggregate
  telemetry. Missing cost observations are unknown, not zero.
- Configured Project/Manifest bytes no longer need to equal repo bytes.
  The actual runtime observation and process deadline still apply. An unused
  caller environment field no longer prevents otherwise identical execution.
- Source-text performance assertions and eight exclusive old parameter
  schemas are removed with their responsibilities, not replaced by wrappers.

Validation completed so far:

- All 21 parameter builders/validators run with SHA256 and catalogue access
  forbidden. Wrong requested profiles and incomplete mathematical inputs still
  reject; presented bad associators still reach an exact `DISPROVED` result.
  Parameters generated by the actual `6bff7ab9` builders also pass unchanged
  on all 21 current routes. That diagnostic reads the retired schemas from Git;
  its first invocation failed because those schema files were already removed
  locally, not because a mathematical parameter was rejected.
- The same scalar-subcategory completion profile now makes one parameter
  validation, no catalogue/ruleset reconstruction, two complete-spec checks
  (parent and child) and five canonical encodings, versus two, four/two, four
  and 29 respectively at the audited baseline. This is measured call-chain
  reduction, not a claimed large-category or R4 wall-time speedup.
- Pointed controls preserve the finite domains, exact output bytes and orbit
  accounting. TY controls cover all 64 V4 constructions and adverse inputs.
  All 34 tensor-product tests pass, including selected complete matrix and
  representation-module outputs; all 48 category-input consumer tests pass.
- Complete native local-batch tests pass, including Rep(A4) matrix children.
  Python F/R controls preserve positive/zero-R/changed-F distinctions and
  refuse wrong parent occurrences. All 75,264 predicate-trace combinations
  pass. New original-receipt controls forbid builders during primary and
  dependent reads; complete recorded bytes remain unchanged.
- The original local-module category reopens and reaches the actual exporter
  with process launches forbidden; all nine original files are unchanged.
  It remains complete N/F/R with unresolved identity, not a new identity claim.
- Both Julia identity suites and Python spine/pruning controls pass without
  changing golden identities. Runtime tests accept a configured project with
  a comment-only change and still record that actual environment. Receipt,
  boundary-registry and source-lifecycle checks pass.

The broad development run passed through the mathematical, identity and
retained-result suites, then found one obsolete DSH protocol test, three
obsolete metadata-only rejection expectations and two genuine matrix worker
regressions. The new completion boundary had compared the old generic
scalar/braided envelope defaults with the actual typed matrix NF/NFR input.
That duplicate admission condition is removed; the mathematical parameter and
full verifier own output scope. The obsolete controls now check domain/profile
errors and independent catalogue values instead of authority declarations.
The full worker/presentation rerun passes all 48 tests in 334.783 seconds;
the complete generated-method suite passes all 22 tests in 823.358 seconds,
including confined native execution and real matrix proofs. The remaining
native development kernel also passes. Final dead-declaration cleanup passes
all nine selected worker/presentation tests, finite-result/archive controls,
pointed formula controls and the lifecycle check. The earlier development
groups passed before the repair; the entire gate was not restarted solely to
match an implementation fingerprint. Independent downstream acceptance and
remote publication remain separate. No new heavy campaign, model invocation
or subagent is part of this unit. All test sessions are terminal.

Executable census after the first cut: 460 files /216,580 lines, versus 462 /218,202 at
the audited baseline: **two executable files and 1,622 executable lines net
removed**, including controls. Eight removed JSON schemas are additional
non-executable material. Retired source remains recoverable in Git. No
scientific DB, original proof or external capture was removed.

## End-to-end reduction follow-through

The second unit follows the actual consumers, not just the producer functions.
It retires the method-certification workflow, per-file verifier source graphs
and duplicate construction/admission passes without introducing replacements
for those frameworks.

| Boundary | Current responsibility |
| --- | --- |
| Proposal intake | Read candidate and parameter once. The parameter carries mathematical inputs and explicit NF/NFR scope, not a current-code or prose-derived identity. |
| Completion | `complete_parameter(parameter)` returns the construction directly. No candidate-file wrapper or fresh-output archive-reader round trip. |
| Verification | Check the complete selected mathematical predicates and parent/subject associations. Stage outcomes determine the result; diagnostic text, process counters and repeated false-authority flags do not. |
| Evidence | Keep the complete output once and associate its proof with those exact data. One source record replaces per-file identities, component references and duplicate inventories in primary/dependent C4/C5, independent C6, C8 and scalar quotients. Original component-based records remain readable. |
| Method research | Propose source and assumptions, execute in confinement, verify each category, read feedback, revise or conclude. Authorized reuse copies source/kit/statement once per receiving run. No qualification, revocation, source hash or historical-proof reopening gate. |
| Public consumers | Worker verbs, model skill, host protocol, manifest schema, E2E and yield reporting follow the same contract. Distinguish complete NF, complete NFR, unresolved identity and physical interpretation. |

The method source and Python helper kit are retained separately; the redundant
assembled program, `QUALIFICATION.json`, `REUSE.json`, version fingerprints
and qualification/revocation reconciliation are no longer produced. Reports
use the same authorized reuse mechanism without manufacturing a category.
Repeated inputs are valid experiments. Historical negatives stay visible,
each category output is independently checked, and explicit withdrawal remains
an operational stop. A copied method does not reread or revalidate its origin
source on each application.

Yield reporting groups by actual run, method version and selected reuse source.
It neither merges different runs' same-named methods nor invents a global
method identity. Tool-roster groups use the actual sorted names, not a truncated
digest. Qualified/revoked counters are gone. E2E uses the shared typed-outcome
classifier, so a malformed proposal is not counted as a mathematical refutation.
Reuse preparation stops its writer, saves history and moves temporary method
records instead of copying complete proof directories.
The host no longer emits program-manifest, worker-module or schema digests.
Unavailable Git metadata is reported as null rather than preventing execution
from an ordinary source archive.

Runtime observations retain actual interpreter/package facts, not
Project/Manifest checksums. Resolver metadata is not another version-approval
gate; an unused installed Oscar does not disable other exact backends.
Native executable-cache compatibility remains with its existing cache owner.
Bounded enumeration no longer requires the configured environment to live
inside its checkout. Its existing runtime observation occurs before output
creation and supplies the same narrow resume comparison.

Whole-ring resume retains one comparison of producing source, selected
dependencies and mathematical input. It does not duplicate source-component
graphs or remint the same runtime under three contexts. Import checks the source
bytes, writes them into a fresh directory and uses the ordinary recorded-result
boundary; no second destination-tree hash pass is added. It never resumes a
partially returned algebra computation or governs completed DB reads.

### Remaining hashes: purpose, not a blanket protection policy

- Mathematical BR/SP2 identities retain their established canonical meanings.
- Persisted/transported data and proofs retain the association to the exact
  subject, parent and certificate actually checked. Raw external captures and
  negative evidence keep the same association; a self-consistent hash is not a
  scientific proof.
- Selected compiled-runtime caches and interrupted whole-ring reuse keep
  their local compatibility checks. These do not apply to completed-result reads.

No new hash allowlist, approval registry, cross-version compatibility framework
or persistent verification cache is introduced. Ordinary method source,
descriptive text, tool discovery and in-memory construction do not need their
own fingerprint lifecycle. The remaining archived multi-output solver
accounting and coverage certificates express real scientific scopes; they
are not replaced by single-category success.

### Qualification and limits

The first fixed-source method run completed 22 tests in 795.892 seconds:
21 passed, and the advertisement control exposed the Git-metadata admission
gate on an archive checkout. That gate was removed, with all seven advertisement
controls and the real host/worker method smoke passing. The first batch rerun
also found obsolete metadata-only assertions; these now test the actual stage
trace and reject corrupted evidence at its persisted boundary.

Final results:

- Fixed-source complete-object, scalar/matrix parent-dependent batch, finite
  construction, pointed and TY controls pass. The kernel trace covers all
  43,008 selected outcome/index/route combinations; 96 presentation, worker and
  actual category-input tests pass in 376.752 seconds.
- C8 F/R coverage and separate quotients pass, including full atlas, main-slice
  plus empty pivot strata and the causal empty-R chain. The retained R4_005
  A1 level-seven even control passes ordinary verification, independent C6,
  exact SP2 and no-Julia completed subcategory reads. This is not a new generic
  R4 enumeration or timing campaign.
- All six bounded-resume tests pass in 28.090 seconds. Final runtime controls
  pass, including the probe deadline, old records, package observations,
  harmless environment-file edits and rejection of malformed observations.
  A stale test requiring resolver/runtime version equality was corrected;
  mathematical verification was not weakened to obtain this result.
- Eight final method advertisement/reuse tests and seven yield-report tests
  pass. Repeated untrusted reuse does not reread origin source or reopen proofs;
  each new candidate is checked, counterexamples survive, and explicit
  withdrawal is honored. The other 21 tests of the first complete method run
  passed, including native confinement and matrix proofs; the entire 22-test
  suite was not restarted solely for the repaired advertisement expectation.
- TypeScript builds; 50 keyless policy/boundary tests pass. Two real DSH/worker
  scripted-model archive smokes pass in 2.40 seconds without Git metadata.
  Direct E2E-summary and stop-before-transfer controls pass without a model,
  browser or external write. These are not a real-LLM E2E study.
- The original nine-file local-module category reopens with process launches
  forbidden and all original bytes unchanged. Lifecycle, boundary-registry
  (69 entries), scientific-reference (70 dependencies), privacy self-test
  (20 cases), worktree privacy scan (7,447 items) and diff checks pass.

This unit removes **916 executable lines net**, including controls, with no
new executable file: **460 files /215,664 lines**. Relative to the initial
audit, the two units remove two files /2,538 lines. Original scientific data,
canonical identities and mathematical kernels are not removed to meet a count.

The receiving delta is the worker method verbs/summary, host run schema, source
record shape and runtime metadata. Receive the matched implementation and
actual consumers together, not a source fingerprint. Public complete NF/NFR
semantics and original-result reading remain unchanged. The report and compact
test logs retain the changed scope and failures. The single expanded test
checkout has no remaining consumer; its recovery is checked against baseline
`3a5a5a56` and the retained tested-source patches. It is removed at work-unit
closure rather than kept as another frozen checkout. No remote push or
receiving acceptance is implied.

The mathematical kernels, public NF/NFR completeness requirements, unresolved
identity meaning, generated-code confinement and original scientific datasets
are unchanged. Removing protocol machinery does not claim an improvement in
Singular's algebraic complexity or close P1-A/P1-R. Broader native-observation
startup costs, matrix physical interpretation and independent receiving remain
separate work; sender tests are not the receiving session's acceptance.

## One current storage format

The next complete P1-R unit retires the old finite-symmetry v3
request/bundle/origin reader, embedded-spec/stratum/ruleset compatibility,
dual-format schema dispatch and their exclusive tests. One current v4
construction/proof reader remains. Real multi-output solver/coverage accounting
and mathematical verifiers are unchanged. The existing v4 schema file is
renamed accordingly; no new protocol version or runtime converter is added.

Before the cut, the `a635a89b` reader/writer converts nine selected actual
records once in `WORK/theory-current-storage.osMhZNP0`: pointed Z2 x Z4,
A2 level 4, S3 cyclic 1, A4 cyclic 1/2, matrix rank-32 N/F/R, rank-16 N/F,
D(A4), and the constructed local-module category. Eight use old v3 storage;
the ninth is already v4. Original complete spec, candidate, parameter,
verification receipt/kernel and optional identity bytes remain exactly equal.
Useful group coordinates move from the old stratum into the construction;
representation/basis data, scientific view and recorded source mode are
preserved. Result IDs change with packaging, not with mathematical identity.
The selected records shrink from 107 to 65 files. Original DBs stay untouched.

After the cut, all nine converted records pass actual lattice-task preparation
and worker resource reading. Constructors and subprocesses are forbidden in
this read test; both original and converted files stay unchanged. Temporary
task/worker copies are removed on exit. The producing migration takes 63.68 s;
the subsequent current-consumer check takes 17.59 s. These are different
workloads, not a speedup comparison. Evidence is `migration.json`,
`receiving.json` and the two bounded drivers in the same work root.

The finite-symmetry completion/proof/identity/atomicity controls pass, as do
all 47 category-input tests (61.12 s), including complete scalar/matrix input,
N/F versus N/F/R, wrong proof/data rejection and actual task/worker reads.
This removes 181 executable lines net, with no new executable file in the
repository: 460 files /215,493 lines. It is a whole obsolete storage
responsibility removed, not whole P1-R completion or an algebraic speedup.

Receiving must use current-format results or perform an explicit one-time
conversion for the particular old data still needed. The migration here is
not an all-DB conversion or the full-chain owner's independent acceptance.
The original files and producing Git revision remain available; historical
replay is separate from maintaining old protocols on main. Changes to a gauge,
coefficient embedding or proof scope require scientific validation, not a
mechanical field mapping. The next allocation returns to large parent/algebra
inputs and the complete local-module research path, not another compatibility
or hash framework.

## Reference-owner retirement

The current source-universe owner now prepares complete three-source reference
inputs directly. The separate policy implementation and its exclusive test
module are removed, recoverable at `9fe90f6d`. They repeated membership,
selector/capability and metadata checks around already checked source records.
The resulting query has no policy ID, reference-subject digest, wrapper or new
stored scope. Roles come from source-native record kinds; capabilities come
from the actual exact invariant data, rather than copied selector lists.

One scientific premise must remain: the 110 AnyonWiki FC assertions are absent
from the universe's fields. The existing declaration supplies that subset and
its actual source-universe binding. They are source assertions, not proofs of
categorifiability. The declaration and all original source/DB artifacts remain
unchanged. No independent source parser, invariant arithmetic or complete
N-isomorphism implementation is removed.

The qualification compares all 3,848 actual source occurrences and all seven
comparison buckets at each of nine candidate ranks before and after the cut.
Every scientific value agrees. All 28 complete rank-eight N fibres also agree:
27 are empty and one has eight unit-fixing maps. These are necessary-invariant
comparisons, not category equivalence or novelty. All 3,829 original files
(30,516,017 bytes) remain unchanged. Three query trials give medians 5.157 s
before and 4.926 s after; the principal result is whole-responsibility removal,
not a category-construction or general verification speedup.

The retained source integration rebuilds all three universes from original
captures, runs their independent replayers and checks the complete query and
adverse inputs; it passes in 68.57 s. Focused controls cover every source role,
missing/duplicate sources, wrong universe or FC binding, absent complete N,
ambiguous mapping and incorrect record kind. The actual public CLI reproduces
the full comparison, and incompatible query options are rejected. Disposable
integration artifacts are cleaned on exit. This is not full external-category
reproduction or new evidence that a source's category claims are true.

The initial CLI check exposed an integer-rank-key mismatch with the storage
canonicalizer. Ordinary query serialization replaces it; the actual CLI now
agrees on all records/ranks and rejects three incompatible option combinations
in 6.40 s. Its focused regression also corrected a test-only registry object
identity assumption to value equality. No new serialization protocol is added.

Evidence and the bounded comparison driver are in
`WORK/theory-reference-owner.PqhUPnfj`. Its full temporary comparison copy is
removed after both the direct query and actual CLI agree; the README states
how to regenerate it from producing source and unchanged original inputs.
The executable reduction is two files
and 673 lines net, including the retained controls. The resulting census is
458 files /214,965 lines; whole P1-A/P1-R and independent downstream receiving
remain open. The next material cut must again remove a complete redundant
responsibility, not discard independent mathematics or accumulate tiny cuts.

## Scalar-return protocol contraction

`4bba4253` removes the separate origin-document producer and the producer-output
artifact that embedded every complete spec a second time. One current bundle
records ordered occurrences, including duplicates, and the complete witness
inventory; each complete spec is stored once. The same request retains its
quantifier, source mode, exact parent and mathematical domain. The R-coverage
consumer reads that order directly. Python owns this data/evidence change;
there is no mathematical-kernel or native-backend replacement.

The retained reader checks the recorded data directly. It no longer calls
today's completion assembler, proposal-ID factory or coverage-candidate builder.
The process-local byte handle does not repeat the owning boundary's validation.
This removes a current-implementation dependency from result reading, not the
complete parent, witness, raw-disposition, duplicate or certificate checks.
Coverage, validity and equivalence still require their separate exact proofs.

The before-source is `59b337d4`. A one-time driver converts twelve actual
returns, including duplicate proposals, ordinary F/R, full-atlas and main-slice
families, an unclosed cover and an actual empty R return. Complete specs,
proposal subjects, original raw origin/order, counts, parent receipts and
certificate/witness bytes agree. Original files remain unchanged. This driver
stays outside production; it is not a legacy-reader or migration service.
The original five completed C8 proof closures also reopen through the current
consumer with subprocess creation forbidden; all 173 original objects
(3,023,209 bytes) remain unchanged. A proof's recorded old bundle is not an
attempt-resume or current-format scalar-archive requirement.

| Same twelve retained returns | Before | After |
| --- | --- | --- |
| Retained artifacts, summed per return | 94 | 64 |
| Archive bytes, including reference roots | 190,482 | 136,119 |
| Public-read median range, three trials per return | 3.42--7.57 ms | 1.18--4.88 ms |
| Sum of the twelve read medians | 65.86 ms | 29.18 ms |

These small, warm local reads measure this storage/assembly path, not general
category search or CAS performance. The complete old native consumer passes in
399.44 s, with 1,961,263,104 bytes maximum resident size reported by the runner.
The first new run passes ordinary/full-domain F/R and the first F coverage and
quotient, then stops at an obsolete test that expects the deleted duplicate
producer artifact. `3a309d41` captures the actual native return directly in that
control; it does not restore a production compatibility path. The failed log
is retained. The corrected complete native chain passes in 402.01 s: ordinary
and full-domain F/R, full-atlas coverage and joint quotient, main-slice coverage
including every omitted pivot-zero stratum, and the actual Vec(S3) empty R
return with its negative controls. All twelve fresh complete mathematical
returns agree with the original-data conversions. The whole-chain time is
essentially unchanged; this is not a CAS speedup. The affected native NOCAT
control also passes in 125.38 s, including all siblings, both request kinds,
the fixed R4_010 global-empty witness closure and nonterminal refusals. It
does not restart rank-four enumeration. The combined final runner takes
527.71 s and reports 1,965,113,344 bytes maximum resident size, with no swaps.

Focused request/quantifier, parent/order, duplicate, corruption, interruption,
collision and Python F/R attempt controls pass. The new native controls reject
hash-consistent candidate changes to the request, domain, route, proposition,
ID and schema. Two additional controls on an actual full-atlas return reject
an internally well-formed wrong witness byte count and reordered solver
members. Current lifecycle and scientific-reference checks, the lifecycle
regressions, twenty privacy self-controls and the changed-file scan pass. No
whole-repository gate, independent full-chain receiving or remote publication
is claimed. Evidence is in `WORK/theory-scalar-return.mul6bHpz`.
All three owned source snapshots are removed after their consumers end
(about 92 MiB each, recoverable from Git), together with empty staging and
redundant test-return copies. Necessary originals, conversion/comparison data,
drivers and the failed log remain. The worker and its sole observer are closed.

Self-review: this removes a whole redundant return protocol and reduces actual
retained data, but executable contraction is only 37 lines net, including the
new controls, with no file removed. The resulting 458-file /214,972-line census
is still far above the approved whole-repository ceiling. It does not close
P1-R. Do not respond with more small receipt cuts or repeated low-rank controls;
alternate next with a retained matrix-operation need and select a larger
whole-responsibility retirement with its actual consumer.

## Plain completion request and return data

Implementation `854adce9` replaces the request/return self-sealing layer with
plain scientific fields and the existing immutable artifact reference. It
removes duplicate request metadata, fixed authority flags, redundant accounting
fields and three native schema variants. Four query quantifiers, actual source
mode, exact domain/parent bindings, all returned occurrences, witnesses and
the separate object/coverage/quotient proofs remain. No algebraic kernel or
Python/native assignment changes. Completed category readers take the original
subject from retained construction/proof evidence, not today's ID factory.

Frozen full native F/R, full-atlas, main-slice with every excluded pivot-zero
stratum, empty Vec(S3) R, C8 and quotient controls pass. All twelve complete
mathematical returns match the earlier qualified outputs: each includes its
exact input, full ordered N/F/R, duplicate counts, coverage and witness bytes.
Nine original current-format categories also pass public task assembly and
complete worker resource reads with construction, subprocesses and current
subject generation forbidden; all 65 original files remain unchanged.

Two failures are retained, not hidden by another fresh run:

- The first outer comparison demanded identical chronology across different
  complete requests. The address change reverses the order of the two Vec(Z2)
  parents, exchanging only returns 7 and 8. One-to-one equality of the entire
  request/return projections fixes that test assumption without changing a
  scientific field or discarding duplicates. Controls still reject a changed
  coefficient, lost/repeated return and reordered occurrences inside a return.
- NOCAT follow-through stops on a test's obsolete constant-authority lookup.
  Test-only `ca9ca4f5` removes it, preserving every actual witness/refusal check,
  and adds reversed-parent first-positive controls. The corrected native NOCAT
  path passes, including positive siblings and the fixed R4_010 empty witness.

| Qualified scope | Measured time /maximum RSS |
| --- | --- |
| Initial original reads and complete native/coverage controls, before the outer comparison failure | 396.90 s /1,649,639,424 B |
| Corrected twelve-return comparison, nine original reads and complete NOCAT | 143.26 s /1,959,493,632 B; NOCAT itself 125.858 s |
| Actual first-positive search, complete opened batches, parent joins and retained reads | 58.32 s /1,609,187,328 B |
| Real matrix method proof/negative feedback and fresh-context revision | 369.87 s outer /1,831,682,048 B; selected test 369.459 s |

These distinct scopes are not a paired speedup comparison. The first-positive
API promises an existence witness, not a fixed chosen category: address order
can change the selected valid witness or time to first result. Complete cohorts
and coverage still process every proved parent. Cost/yield comparisons must fix
the actual mathematical selection; a changed first result is not byte-identical.

Historical nested completion/C8 evidence remains readable at its producing
revision, not through an implicit conversion or reminted receipt. The two older
bounded cohorts reject in both the before/current consumers, while the actual
`ad96207a2` producing reader reopens all 482 unchanged files and both nine-member
positive result sets. This is historical readability, not current-format
acceptance. The [receiving packet](theory-incremental-receiving-2026-09-24.md)
states current inputs, pending checks and the selected-conversion boundary for
any actual downstream need. Do not extend attempt-resume rules to these DBs.

Evidence and both failed logs are in `WORK/theory-completion-protocol.adpprXM5`.
Pure request/archive/attempt and first-positive controls, source lifecycle and
28 DSH policy/drift tests pass. The changed real method-negative follow-through
also passes and the owned runner exits zero; no full gate on this head or
independent receiving is claimed. All measured stages report zero swaps.
The completed worker and its sole observer are closed. Both clean 92-MiB
source worktrees are removed after their consumers end; `7d395817`,
`854adce9` and `ca9ca4f5` remain recoverable in Git. The evidence root is
about 1.2 MiB, retaining necessary returned data, qualification drivers and logs.
The net executable reduction over `137cbf95`, including the corrected controls,
is 118 lines and no files: 458 files /216,240 lines. This is a simpler boundary,
not material closure of the remaining 158-file/96,240-line gap. The next unit
must return to substantive matrix/campaign research and a larger responsibility
replacement, not repeated metadata cuts or another known-low-rank campaign.

### Search order is not an artifact address

The follow-through at `d6435b9d` fixes the behavioral coupling described above.
The preceding permutation controls established that different inventory order
could select a different positive witness; they did not remove that coupling.
The search now uses first occurrence in the already retained solver return for
both F parents and R children. It still verifies every member of each opened
batch, and recorded verification ordinals refer to the unchanged archive
inventory. Duplicate occurrences do not repeat a parent search. No new schema,
compatibility layer, completion algorithm or trust boundary is introduced.

Renaming addresses and reversing inventory order leave the selected solver
occurrence unchanged. This control demonstrably fails on the previous function
and passes on the replacement. Empty/all-negative returns, interruption and
complete opened-batch controls pass; none asserts nonexistence. The real native
F/R search, exact Python verification, parent joins and original-result
reopening also pass on frozen `d6435b9d` in 57.51 s, with 1,615,609,856 B maximum
RSS and no swaps. This is not a paired speedup claim or a full gate rerun.
The old selected result is not retrospectively declared identical.

`WORK/theory-completion-protocol.adpprXM5/order.sh` and `order.log` retain the
driver and terminal evidence. The finished task and passive observer are closed;
its clean temporary source copy is removed and recoverable from Git. Production
and discriminating controls add 48 executable lines, bringing the current census
to 458 files /216,288 lines. The combined plain-data and selection unit removes
70 lines net, not a material whole-P1-R contraction. Actual downstream receiving
and substantive matrix method research remain open.

## Plain coverage and quotient candidates

The scalar F/R coverage and F/joint-FR quotient owners now consume plain
mathematical candidate fields. Their producer, native consumer, archive reader
and controls no longer carry an inner self-hashed ID, nested body, repeated
canonicalizer or constant authority/verdict flags. The existing artifact
reference binds retained bytes; its address is not a mathematical identity.
Exact domains, ordered members, parent proofs, coverage routes, quotient claims
and witness bytes are unchanged. All four schemas preserve every remaining
mathematical property constraint. No new protocol version or compatibility
layer is introduced.

The complete fourteen-operation comparison covers native F/R, full-atlas and
main-slice coverage, empty loci and separate quotients. Every complete domain,
presentation, witness and mathematical kernel return agrees with the baseline.
Baseline `d7e5853f` takes 369.957 s at 1,971,388,416 B peak child RSS; the first
successful changed run takes 390.974 s at 1,958,920,192 B. This is not a speedup.
The first changed run stopped on a test-only assumption that every R bundle
embeds its coverage candidate; independent attached candidates are also valid.

Final review found the empty-domain reader still reminted the preferred
candidate address. A real renamed-address empty proof then exposed the same
coupling in downstream terminal accounting. Both readers now preserve the
actual original reference and check its data and complete evidence joins.
The final affected seven native operations match the baseline, and real
full/main-slice F/R archive, corruption, crash, collision, quantifier and
missing-premise controls pass: 203.686 s, 1,872,150,528 B peak child RSS, zero
swaps. The failed intermediate run remains evidence, not a mathematical
negative or a completed performance baseline.

Five original R4 accounting roots reopen without algebra or today's candidate
producer: their six scientific accounting fields agree, all forty altered or
missing-field/scope controls reject, and 921 original files remain unchanged.
Nine complete current-format categories pass actual public task/worker reads
with constructors, subprocesses and current address factories forbidden; all
65 files remain unchanged. These reads take 17.846 s together. This checks
recorded accounting and current category consumers, not a new R4 algebra
proof, all historical-format compatibility or independent owner acceptance.
Old nested C8/quotient candidates remain readable with their producing source.

Evidence and recovery patches remain in
`WORK/theory-set-claim-protocol.AUEjrJ` (964 KiB). The finished task and its one
observer are closed. The 15-MiB expanded source copy was compared with the
qualified working source and removed after consumers ended; Git plus the
checked reverse-applicable patch recovers it. Original DBs, shared environments
and other-owner worktrees are unchanged. Boundary, reference, lifecycle and
focused privacy/diff checks pass; the full gate is not rerun.

This removes 50 production lines and adds ten net control lines: **40 executable
lines net, no files**. The census is 458 files /216,294 lines, still 158 files
/96,294 lines over the agreed ceilings. This closes a real redundant protocol,
not material whole-repository contraction. Self-review requires the next P1-R
allocation to produce a quantified responsibility-level replacement plan, not
another small metadata cut. Continue substantive high-rank/multiplicity
research and independent receiving without repeating these qualified controls.

## One exact matrix input

The next whole-input replacement starts from `8852e428`. Current matrix
construction already emits exact-root `spec@v3`; only the old Rep(A4) fixture
and test producers still exercised the separate `spec@v2` acceptance chain.
Remove that matrix schema, Python validator and scalar-to-v2 lift, duplicate
native decimal-selector matrix decoder, version selector and exclusive
`v2_checker_test.jl` driver. The ordinary pair and local-batch consumers now
call the same exact matrix loader directly. The `multiplicity@v2` coordinate
convention and its mathematical bounds do not change.

This is not a blanket version purge. The scalar v1 producer is still the
actual external numerical-recognition bridge and needs a separate complete
producer/consumer and cost qualification. Raw recorded matrix-parent reads
also remain distinct from fresh acceptance: reading old evidence does not
execute an old verifier or prove a new claim. Fresh old-format input is refused
as input, not refuted as a mathematical category. Original completed DBs and
proof subjects are unchanged; full old-format replay uses its producing source.

The Rep(A4) test fixture is converted once by the already committed
`SpecIO.emit_matrix_spec`, not manually re-encoded. The producing native reader
compares every original label, unit, fusion coefficient and F/R coordinate
with the converted exact values: all 123 F and 15 R entries agree, including
zeros and multiplicity indices. Both original and converted complete N/F/R
prove. The selected eight complete/adverse cases retain their outcomes:
complete, wrong F, missing F, missing R, unresolved coefficient, out-of-range
index, incorrect strict-unit coordinate and a forbidden decimal selector.
The final shared-loader run takes 21.81 s including startup, with
1,503,281,152 B maximum RSS; the before run takes 20.11 s and
1,502,199,808 B. Neither is a speedup claim. The workload includes exact
conversion/equality and both original/converted verification, not just a
parser microbenchmark.

The first one-off negative test accidentally assigned the existing coefficient
and was corrected to a genuinely different exact value. A later source copy
omitted the existing rank-one-through-four ring fixtures needed by the symbolic
equation-generation control; after that worker stopped, those unchanged inputs
were supplied. This control does not solve or enumerate new R4 categories.
Finally the real matrix-pair suite exposed two hard-coded complete-result SHA
snapshots. They coupled the accepted mathematics to the retired input encoding.
They are removed, not updated to new magic values. Full result equality with
working/broken observation, exact input-byte binding, positive gauge-witness
replay and all-isomorphism unit-ideal certificate replay remain the controls.

All affected focused qualifications pass:

| Complete qualification | Elapsed seconds |
| --- | ---: |
| Final exact-value/complete-verdict differential, all eight complete returns identical | 21.81 |
| Nine native suites: matrix hexagon, independent F/R, full fusion scheme, pair decision, parent-receipt use, persisted replay, refinement checking/solving and unitary witness | 508.05 total |
| Independent Python root selection, exact constructor reproduction, both Rep(A4) classes, ordinary complete N/F and N/F/R, actual matrix pair consumers and unchanged fixture reads | 154.82 |
| Complete tensor-proof and fallback controls through the final shared loader | 86.32 |

The last group has the largest reported RSS, 2,375,958,528 B. All terminal
stages report zero swaps. Schema controls retain 96 independent complete-domain
oracles and 115 malformed-input refusals. Boundary (69 entries), scientific
reference (70 dependencies), lifecycle, privacy self-test (20 cases) and scoped
diff/privacy checks pass. The fixed-result hashes are not replaced by weaker
expected verdicts: the full independent gauge/cofactor replays remain. The
only post-launch native-source difference is an explanatory `Exact.jl` comment;
the qualified source patch retains the actual executed bytes.

Qualification is retained in `WORK/theory-matrix-input.89Xcg1`: baseline
`8852e428`, the exact source patch, one-time writer and value-comparison drivers,
intermediate failures and terminal native/public logs. No whole-repository gate
or independent receiver acceptance is claimed. The historical raw-parent
reader is also checked separately; no original completed result is reminted.
The completed worker and its sole observer are closed. Both approximately
15 MiB expanded source copies are removed after reverse-patch recovery and
no-consumer checks; about 1 MiB of necessary evidence remains. Baseline Git
source plus the retained patch recovers the exact qualified implementation.

This removes one executable file and **260 executable lines net**, plus the
old matrix schema. The current census is **457 files /216,034 lines**, leaving
157 files /96,034 lines above the unchanged ceilings. This input-chain
retirement is a real reduction but does not establish enough
savings for the whole-repository ceiling. The remaining physical gap still
requires larger whole-responsibility replacements and other owners' work;
independent proof mathematics is not redundant merely because another exact
method exists. Do not restart the completed campaign/control studies to fill
that planning gap or infer P1-A/P1-R completion from this unit.

## Superseded L0 search option

Starting from `e9cbee7c`, retire the intermediate partial-canonical/full-scan
execution profile, its command and the recursion strategy selector. The
independent reference enumerator and incremental partial-canonical algorithm
remain. Every complete leaf still crosses the full associativity and native
based-ring checks; Python independently checks the accepted based ring. The
retired profile is refused, not aliased to another algorithm. Its historical
attempts and qualifications use their producing Git source. No completed DB,
reference release scope, default profile or activation decision changes.

The original three-strategy rank-1--5 differential passes in 3.79 s. The new
reference/incremental differential passes in 3.67 s, including independent
equation-watch support, complete partition, first-difference pruning and
failed-observer controls. A separate before/after capture compares all complete
N tables, dualities, automorphism orders and per-subtree counters: all 466
subtrees agree, with 33 rings, 2,416 nodes and 348,984 incremental equation
checks. Both captures take 1.96 s. These timings do not establish a kernel
speedup. Existing wider qualifications remain evidence at their original scope;
this bounded comparison neither reruns nor enlarges them.

The public campaign suite passes in 114.79 s, with 908,099,584 B maximum RSS.
It covers interrupted whole-subtree recovery, immutable completed units,
complete replay, one/two-thread agreement, broken progress consumption,
cross-attempt comparison, malformed evidence and canonical publication/read.
Evidence and the comparison driver remain in `WORK/theory-l0-profile.5YB1DUIE`;
the initial one-off driver docstring error is retained separately. No full gate,
new R4 completion, external census or independent receiving is claimed.

This is an execution-option retirement, **not material P1-R contraction**:
the test-inclusive net change is one line removed and no file removed. The
current total is 457 executable files /216,033 lines. Self-review finds that
this unit does not satisfy the planned whole-gap responsibility replacement;
the 157-file /96,033-line gap remains without a sufficient quantified plan.
Do not count another small option/protocol cut as solving that allocation
problem or delete unique mathematics and independent controls to meet it.

## Direct environment owner

Starting from `6bac3c1a`, ordinary exact object, dependent, coverage, quotient
and pair execution no longer reads or snapshots the global boundary registry.
The 31 candidate-search environment controls now live directly in the existing
`verification/environment.py`, alongside the external-source and prior-product
rules. No new owner, wrapper, schema, lock or compatibility reader is added.
The 2,986-line registry, its 503-line source-token/CLI classification test and
its development-gate invocation are retired together. Historical sources and
records remain recoverable from Git; original scientific DBs are not changed.

This removes a global control-registration/source-scan responsibility, not
mathematical verification. The retired test predominantly inspected registry
shape, source strings and exact registered option spellings. Its diagnostic
environment check moves to the existing solver/verifier behavioral controls;
actual truncation/refusal, independent mathematics and category-result controls
remain with their owning implementations. Historical fixture metadata is not
a new scientific admission test.

The former pair-specific environment parser also disappears. Its explicit
environment path previously bypassed the isolation rule; both inherited and
explicit environments now use the same shared rule before runtime observation
and native execution. Relative to the old default pair environment, `KB_DIR`
is additionally removed and stderr-only `AUTOTQFT_REPLAY_DEBUG` is retained.
Operational runtime, thread and identity-time settings are not stripped. No
pair mathematical input, kernel, scope or proof predicate changes.

A full synthetic mapping with 47 keys confirms unchanged ordinary-verifier
filtering and exactly those two default-pair differences. Explicit/default
filtering performs no file access and does not mutate the caller's mapping.
Focused contract, lifecycle, 70 scientific-reference dependencies, 20 privacy
self-tests and the changed-file scan pass. Qualification uses one frozen
source under `WORK/theory-environment-owner.wf92PzQr`:

| Affected complete path | Result / elapsed |
| --- | --- |
| Matrix pair, braided/dependent parents and persisted replay; explicit/inherited hostile environments | Pass /198.66 s |
| Python/native, exact-parent, worker cleanup/control and full one-shot scalar/matrix/dependent batches | Pass before the later persistent-test failure in the 231.44 s first verifier invocation |
| Corrected persistent C1/C4/C5, worker poisoning, complete Rep(A4) dependent positive/negative and actual public task/worker reads | Pass /50.06 s |
| Complete F/R coverage, separate quotients and actual empty-locus chain | Pass /138.86 s; all seven full mathematical returns equal the retained baseline |
| spec@v3 ordinary/independent C6 and public fusion identities | Pass /70.90 s |
| Original R4 accounting and current complete category/task/worker reads | Pass /17.52 s; five accounting roots /921 files and nine category roots /65 files unchanged |

The set-claim baseline is reused from
`WORK/theory-set-claim-protocol.AUEjrJ`, not reconstructed as new research.
Original-result reads forbid subprocess execution; the category consumers also
forbid reconstruction. Changed accounting fields and all existing negative
bindings remain refused. The largest reported process RSS is 2,152,169,472 B,
with zero swaps; this is not an aggregate memory bound or a speedup claim.

The first verifier invocation passes complete one-shot controls, then fails
an obsolete persistent-worker assertion: it labels a changed Julia version
`9.9.9` as an unobserved worker. The unchanged runtime owner and its existing
specialized tests treat versions as observations, not repository pins. A fresh
programmatic diagnosis confirms that owner's bytes equal baseline `6bac3c1a`,
records the changed version, rejects null/array/incomplete observations and
forbids any fallback probe. The persistent test now checks a genuinely missing
thread observation instead. Production runtime checks are unchanged. The
initial failure log is retained; only affected/unreached selectors are resumed,
not the already passed and unchanged matrix or one-shot suites.

These are passing affected selectors across two invocations, not one
uninterrupted full verifier suite or a whole-repository gate. No new category,
R4 search, independent owner acceptance, product action or remote publication
is claimed. The existing receiving packet keeps its earlier cutoff; this
later implementation needs its own affected receiving check, not an expanded
schema or compulsory repeat of scientific construction. The single temporary
source expansion is recoverable from baseline plus retained patches and is
removed after its compute and observer have ended; logs, complete comparison
records and the failed-test diagnosis remain in the work unit.

The current test-inclusive contraction is **one executable file /477 lines
net**, plus the nonexecutable registry. The resulting census is **456 files
/215,556 lines**, leaving **156 files /95,556 lines** above the unchanged
ceilings. This closes neither the whole-gap replacement plan nor P1-A/P1-R.

## Retired experiment contracts

The 2026-09-24 unit from `2b6d3f23` removes 26 schema source files belonging to
already retired seed-calibration, CR1 overlay/bridge, A1 qualification and L0
qualification protocols. Their 5,758 lines are **nonexecutable**, not savings
against the P1-R source ceiling. All 456 current executable files have no
direct filename/schema-ID references to them; none of the 731 references in
the 78 retained schemas targets a removed file. The path-level audit and each
recoverable Git blob are recorded under
`WORK/theory-retired-contracts.wrdKBUhl/audit.json`. Original qualifications,
completed databases, current schemas and independent mathematical owners are
unchanged. Historical protocol replay uses its producing revision; no replay
of every historical qualification is claimed here.

The only runtime change removes the incremental L0 plan's hard-coded hash and
reopening of an old performance-activation review. The selected algorithm,
full leaf associativity, independent reference recursion and output rules stay
unchanged. Fresh cross-attempt comparison checks the recorded plan's own
identity and every non-execution field; historical activation annotations may
differ like source/runtime metadata. Unknown mathematical fields still fail.
This is not relaxed attempt resume or a current-code lock on a completed DB.

| Complete affected check | Result / elapsed |
| --- | --- |
| Pre-cut rank-3 incremental enumeration and original canon read | Four rings /five complete subtrees; 7.31 s |
| Post-cut enumeration, fresh comparison of the original attempt, original canon read | Every leaf/counter equal; all 115 canon rings equal; original attempt bytes unchanged; 7.34 s |
| Public L0 campaign, conservative recovery, replay, threading, failed observer, canonical publication/read and adverse controls | Pass /114.87 s |
| Consumed schema and complete category controls | Pass /0.53 s; 96 complete-data oracles and 115 off-contract negatives |
| Retained complete-category evidence controls | Pass /3.41 s |

The after-cut comparison explicitly forbids reading the historical activation
record. The largest measured process RSS is 915,947,520 B, with zero swaps.
The before/after timings include different comparison work; they are not a
kernel speedup claim. The first baseline launch selected the generally reused
Julia project and was refused by the existing source-adjacent L0 project rule
before producing a plan. The corrected run selects the checked-in project and
reuses the qualified package depot. That separate runtime restriction is not
changed by this unit.

The local evidence root retains the complete comparison, audit, bounded
drivers, logs and source patch against `2b6d3f23` (1.5 MiB). After the compute
ended, exact patch/reverse-recovery and no-consumer checks passed; the 93 MiB
temporary source moved to system Trash. It remains recoverable, not permanently
reclaimed disk space. No broad census, category proof,
full gate, independent receiving, publication or product activation is claimed.
The executable delta is **zero files /15 lines removed**, giving **456 files
/215,583 lines** and a remaining gap of **156 files /95,583 lines**. This is a
qualified small cleanup, not the missing whole-responsibility contraction plan.

## Scalar input retirement rejected on complete-path cost

A bounded follow-up from `6b9dea61` tested retiring the remaining scalar v1
producer/reader. The experimental numerical recognizer emitted exact indexed
roots in current spec@v3; the native canonical writer converted four original
regression fixtures. Four complete N/F and five selected AnyonWiki N/F/R
inputs agreed in every exact N/F/R value, non-format metadata and full verifier
outcome. Native gate, refinement, schema, recognition, number-field and nine
original category/proof/task/worker reads passed. All 65 original retained
files stayed unchanged, with subprocess and reconstruction forbidden on read.
This finite comparison is not external-union closure or a source-blind search.

The cutover is **not adopted**. Matched cold export plus full verification took
0.53 + 7.91 s before, versus 3.37 + 9.09 s after. Profiling identified excess
root-refinement precision in the Python recognizer; reducing that precision
gave byte-identical exported inputs in 1.50 s, still about 10.6 s including
verification versus the original 8.4 s. These single matched observations are
not a universal performance theorem, but do not justify moving the default
producer. Only 41 executable lines would have disappeared. The separate
complete-value comparison has different work and is not a speedup baseline.

All experimental main changes and fixture bytes were restored. Current v1
support remains; no source contraction, DB migration or downstream acceptance
is claimed. `WORK/theory-scalar-input.Le17Lssv` retains original/converted inputs,
full comparisons, costs, failure logs and reversible patches against
`6b9dea61`. The first comparison-driver serialization failure is retained
separately; its exact mathematics had passed and the corrected driver reran.
The frozen checkout is reused only after its consumers ended, for the next
generated-method coordinate-intake qualification; actual source for each
phase remains recoverable. The whole-gap P1-R plan is still missing: an
unsuccessful candidate must not become an artificial barrier to implementing
a concrete, already-qualified scientific consumer improvement.

## Scalar verification record and bounded consumer

The 2026-09-25 unit against `d33c830c` replaces duplicated serialized state
across the scalar attempt producer, recorded reader and bounded cohort. One
verification record now contains the original prelaunch-record reference,
complete-batch reference and ordered exact receipts. Proposal IDs, selections,
role tags and an all-verified Boolean no longer repeat those owners. Dependent
R rows retain only request/parent ordinals and their verification record;
original requests and positive receipts own the actual parent binding. The
unused no-archive-reopen branch is removed rather than preserved as a bypass.

The full batch still supplies every raw occurrence and the complete distinct
proposal inventory. Empty returns, duplicate raw materializations, omitted or
reordered receipts, wrong roles, original-parent substitutions and archive
corruption remain checked. Exact solver/verifier/identity mathematics is
unchanged. Complete DB formats are unchanged; old intermediate cohort
packaging uses its producing source or a scoped one-time conversion. No legacy
dispatcher, replacement envelope or new hash lock is introduced.

| Complete affected check | Result / elapsed |
| --- | --- |
| Real rank-1/2 cohort before /after | 72.186 /68.512 s; all complete F/R presentations, original requests, materialization accounting, receipt predicates/outcomes, nine positive-occurrence identity kernels and invocation counts equal |
| One-time old-cohort packaging conversion | Eight attempt records; all mathematical receipts, parent relationships, identities and non-packaging result fields preserved; completed read passes with subprocesses forbidden |
| Real interrupted-cohort recovery | Pass /68.500 s; the completed R1 ring is reverified, the incomplete R2 ring is recomputed, and complete scientific output equals the fresh run |
| Seven bounded-cohort controls | Pass /57.283 s; includes full synthetic rank-3/4 denominators, corruption, conservative recovery and current-source-independent completed reads; not a new R4 computation |
| Complete scalar attempt and original-parent controls | Pass /102.12 s |
| Persistent producer/prelaunch/archive controls | Pass /69.43 s |
| Native complete-archive identity occurrence controls | Pass /52.93 s; three occurrences, two original archives, no repeated category proof during identity |
| Actual two-F Vec(Z2) source-blind positive chain | Pass /30.53 s |
| Python scalar/matrix batch and F/R type controls | Pass /0.84 s |

Before/after cohort peaks are 1,980,858,368 /1,959,051,264 B of child RSS,
with zero swaps; each leaves its 72 original files unchanged after reopening.
These single observations under concurrent host work do not establish a
speedup. Serialized verification records shrink from 96,257 to 81,137 bytes
for the eight attempts; this is packaging reduction, not mathematical work
saved. The one-time conversion writes a fresh derivative and never rewrites
the original result. Its result differs only in the references to changed
packaging.
The recovery control preserves all 72 files of its original fresh result,
imports no partial-state file and removes its disposable interrupted-input
staging. Its new 70-file result reopens unchanged; peak child RSS is
1,952,235,520 B, with zero swaps. Different file counts reflect reused versus
new producer-session records, not a changed mathematical denominator.

The orphaned `causal_discovery_positive_result_v1_candidate.schema.json`
still described an already retired positive-result envelope and repeated
verification rows. No current source, current document or other schema names
it. It is removed with this consumer review, recoverable at `d33c830c`; its
196 nonexecutable lines are not counted as P1-R executable savings. No original
scientific result is removed.

The six implementation/control files have **35 net executable lines removed,
zero files removed**: current census **457 /216,147**, still **157 /96,147**
above the agreed ceilings. This closes one redundant record responsibility,
not all nine reviewed sources and not the missing whole-gap replacement plan.
Scientific priority remains unresolved high-rank/genuine-multiplicity work.
Evidence is `WORK/theory-scalar-consumer.xjsEMWyJ`: complete before/after values,
costs, adverse/native logs, packaging conversion and bounded drivers. The
existing theory publication checkout is reused as `d33c830c` plus the exact
six-file patch, without a new full source copy or other-owner edits. Full
G0/G1, independent receiving, publication and whole P1-A/P1-R completion are
not claimed.
After all consumers ended, the own compute/observer session closed and the
1.3-MiB converted/recovered duplicate cohort staging was removed. Original
before/after evidence, full recovered scientific values, reports, costs and
reproduction drivers remain (about 2.3 MiB); the removed derivatives can be
regenerated. Schema controls (96 coordinate oracles /115 adverse inputs),
70 scientific-reference checks, lifecycle, ledger and privacy checks pass.
