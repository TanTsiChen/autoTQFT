# PR #157: theory reconstruction chain audit

Current disposition: F1–F3 and B1–B2 are repaired on executable source
`a2e8f4f5b85d3f3f8af91d22f5538a7f65876fbf`; the corrected-source regression
passes 193 tests with no skips. The initial findings below remain as the audit
record. See [repair and post-fix review](#repair-and-post-fix-review) for the
implemented boundary, validation and receiving limits. This is a sender review,
not independent approval or whole-reconstruction closeout.

## Initial audit: decision and scope

The two latest independent reviews describe **one real P2 defect**, not two
independent mathematical failures. Reproduction on published head
`308a2eb30f3bf4d3bc18be56c3f9ffcbcc4fdd24` confirms that a complete positive
category remains independently readable while its research occurrence fails
handoff and comparison. This audit additionally reproduces two optional-data
defects affecting reduction selection and method input reuse.

The principal unresolved boundary is the interpretation of optional mathematical
witnesses and construction information by callers. The inspected independent
verification/product path is not a compulsory search/completion/identity chain.
These findings do not establish that the mathematical core must be rewritten,
that historical readers are unnecessary, or that the reconstruction is complete.

The initial audit was a review, not a repair or publication batch. No maintained executable
source, original category, other session's work or PR state was changed.
The existing C12 computation was left running. Fresh controls use the existing
clean published checkout and qualified environment; no additional source
checkout or environment was created.

Sources reviewed:

- [Original omitted/null finding](https://github.com/TanTsiChen/autoTQFT/pull/157#discussion_r4184933016)
  and its producer-side correction at `e5d8a9ca`/`a2b277f2`.
- [Latest D(A4) reproduction](https://github.com/TanTsiChen/autoTQFT/pull/157#discussion_r4215225259)
  and [independent small-matrix confirmation](https://github.com/TanTsiChen/autoTQFT/pull/157#discussion_r4215322003).
- The PR's earlier no-finding review and receiving report, interpreted at their
  stated source and coverage, not as approval of later commits.
- The full-chain `theory-reconstruction-deep-audit-2026-10-06.md`, including its
  follow-up, to check whether previously identified duties were actually closed.
- The active theory worktree over `f741ec12c`, separately from the published
  source. Relevant executable files were compared directly, including untracked
  successor files; Git index status alone cannot compare those working files.

## Confirmed actionable findings

These findings describe the reviewed `308a2eb30` source. The authorized repair
and its subsequent review are recorded at the end of this report.

### F1 — P2: research readers reinterpret absent witnesses as supplied ones

Owner: `prototype/autotqft/search/programs/validate.py:410`.

`category_contract.split_input()` correctly defines an omitted or null witness
as not supplied. `execution.resolve_parameter()` can consequently infer a real
splitting basis from a constructor's mathematical output. The verifier checks
that basis and retains it in the original category proof. However,
`read_validation_input()` tests dictionary membership rather than non-null
presence, and compares the original null against that inferred basis.

Actual retained D(A4) evidence on the PR head:

- Rank 14, maximum fusion multiplicity 2, 62,317 F coordinates.
- The standalone original `CATEGORY.json` reopens as `PROVED`.
- `read_validation_input()`, `inspect_category_run()` and `_matrix_parent()`
  each raise `complete proof changed its supplied mathematical witness`.
- Original-proof reading was repeated with subprocess launch forbidden. No
  D(A4) reconstruction or category reverification was needed for this audit.
- A fresh small matrix C2 full-subcategory control also uses the actual native
  splitting check, retains complete positive NF, and reproduces the same
  consumer failure. Its producer and failed-consumer evidence are retained.

This is not a failed pentagon or an invalid category. It blocks an already
verified output at the research/proof join. The previous null tests covered
absence without a subsequently inferred witness, not this composition.

Required outcome: one absence rule for the shared witness names; compare only
actually supplied non-null witnesses against their original evidence. Keep
inferred witnesses and explicit non-null mutation checks. Do not repair this by
discarding proof inputs, rerunning construction, changing old category bytes or
inventing a compatibility envelope.

### F2 — P2: ordinary annotations disable a valid mathematical reduction

Owner: `prototype/autotqft/completion/subcategory.py:193`.

`restrict_representation()` applies `reject_floats()` to the entire supplied
representation record, including unrelated research annotations. The research
adapter then catches the error and discards the whole optional representation
view. Consequently the resolver cannot forward its complete splitting basis.

Using the same retained D(A4) input and a full-subcategory selection:

| Only change to representation information | F coordinates | Selected witness |
| --- | --- | --- |
| None | Unchanged | Complete splitting basis |
| Add a text research annotation | Unchanged | Complete splitting basis |
| Add `research_annotation: 0.5` | Unchanged | None; representation marked unavailable |

The exact module, injection and F coordinates are unchanged. An irrelevant
finite number therefore changes the verification route from the qualified
splitting reduction to generic pentagons. The probe establishes loss of the
reduction, **not a measured end-to-end slowdown factor**; the large generic
verification was not rerun merely to quantify this already visible route change.

Required outcome: exactness belongs to selected mathematical coefficients and
indices, not every value in an open construction record. Preserve opaque
annotations. Retain adverse controls for approximate or malformed actual
coordinates; removing the blanket check must not make approximate mathematics
an exact witness.

### F3 — P2: optional representation enrichment blocks complete method inputs

Owners: `prototype/autotqft/evidence/construction.py:74`,
`prototype/autotqft/search/programs/retained.py:111`, and the
`method_development/verbs.py` input-selection consumer.

A complete generic matrix C2 proof was produced with the actual native verifier.
Fresh optional construction records were then attached through their ordinary
writer. All three products remain valid complete category inputs:

| Optional construction information | Public category export | Method input selection |
| --- | --- | --- |
| Absent | Complete N/F/R | Works |
| `representation_data: []` | Complete N/F/R | `AttributeError` on `.get()` |
| `representation_data: {fusion_basis: {}}` | Complete N/F/R | `KeyError: simple_modules` |

The ordinary exporter deliberately leaves unsupported optional representation
views unpromoted while preserving complete data. Method input reuse instead
tries to synthesize a splitting witness and crashes. An agent requesting the
original complete mathematical input is thus blocked by unrelated untrusted
enrichment, even though the original proof has no such witness requirement.

Required outcome: distinguish original proof inputs from optional construction
enrichment. An unavailable optional enrichment must not hide a readable complete
category. Explicitly requested representation information may report its own
unavailability. Do not merely catch additional exceptions around the entire
inventory and silently remove the category; keep actual evidence corruption and
operational failures distinct.

The same selector also serves constructor resolution and historical proof
binding. Those callers do not all have the same obligation: enrichment is
optional for retrieving an independently proved category, but a historical
proof that explicitly used a splitting witness must still recover and bind that
witness. A global exception-to-absence fallback would weaken this distinction.

## Additional boundary and redundancy findings

### B1 — selected research occurrence still depends on an entire run audit

`realization/category_handoff.py:190` calls `inspect_category_run()` before
selecting one validation. A real three-positive run selecting validation 1
reads complete products 1, 2 and 3. Injecting unavailability only for product 3
blocks selection of product 1; direct selection of product 1 still succeeds.

The whole-run inspector correctly checks every positive claim it returns. The
unnecessary dependency is using that exhaustive inspector as a prerequisite
for single-target selection. This is a pre-existing integration coupling, not
a newly incorrect mathematical verdict or evidence that the inspector should
stop validating its own claims.

A bounded receiving improvement should separate selected-proof qualification
from the optional whole-run evidence audit. Keep recorded outcomes and their
evidence strength explicit; never relabel uninspected results as checked. This
requires coordination with the full-chain consumer owner, not a new theory
orchestration service. Existing independent `category_root` selection already
provides a usable path.

### B2 — proof-only occurrence consumers read optional construction twice

`read_validation_proof()` calls `category.read()` with construction enabled.
Structured `read_validation_input()` then reads `CONSTRUCTION.json` again.
Consequently pure occurrence-based comparison/identity can depend on optional
construction parsing, while selection by independent product ID reads the same
proof without it. Fault injection at the construction reader confirms this
asymmetry; no original file was damaged.

Not every read is redundant: a claimed construction/source relationship needs
its own checked binding. But the category proof and that optional relationship
must not be conflated. Resolve each selected original record once per operation,
retain the necessary source join, and pass the checked values to consumers.
Do not add a persistent validity cache or weaken altered-source checks.

### B3 — the active local selector is not the published corrected selector

The active worktree's `evidence/construction.py:71` still uses key membership
where the PR uses non-null values. Direct probes show:

- `splitting_basis: null` plus usable representation data selects no basis in
  the active worktree, but selects the inferred basis on the PR head.
- `representation_data.fusion_basis: null` produces an unusable non-null
  witness locally, but selects no basis on the PR head.

The other directly compared owners of F1–F3 and B1 are byte-identical to the PR
head. This is a source-reconciliation obligation; it is **not** an additional
regression introduced by the latest PR commit. A repair must qualify and receive
one actual source, not apply published review results indiscriminately to the
dirty active tree. No synchronization was performed during this review.

## Chain and scientific capability review

The inspected chain is:

```text
raw complete data / optional structured construction / open method output
    -> exact input and coordinate accounting
    -> qualified scalar or matrix predicates
    -> independent complete category record
    -> original proof reading
         -> optional identity/comparison
         -> selected method reuse
         -> category-to-lattice input
```

This is an acceptance/product diagram, not a compulsory research algorithm.
Methods and findings also have independent preservation/reuse paths. The audit
traced producers, witness selection, conditional NF-parent proof, current and
historical readers, research joins, comparison, method reuse and public export.

Responsibilities that should remain:

- Full exact NF/NFR verification, complete matrix coordinates, explicit zeros,
  strict-unit conventions and genuine multiplicity controls.
- Original NF parent evidence for a dependent R proof. Checking R alone must
  not become complete N/F/R without that premise.
- Original data/source/runtime evidence and immutable product binding. These
  are not current-version locks or reasons to rerun the mathematics on reading.
- Qualified reductions with every sufficient premise and complete F binding.
  A failed proposed witness or unavailable backend is not category nonexistence.
- Separate validity, scoped equivalence, physical interpretation and novelty.
- Explicit original archive readers that still have scientific consumers.
  Their age is not a redundancy finding; a second fresh legacy executor would be.
- Open, confined method research, revisions, reports and authorized reuse,
  without requiring the producer ledger to remain available for retained source.

An explicit fusion-only comparison currently refuses an NFR parent unless a
separate NF input/proof is selected. That behavior also existed on the PR base;
it is a possible future forgetful-projection convenience, not a reproduced new
regression. No new interface was introduced for it in this audit.

No reviewed result establishes arbitrary-ring completion, an unrestricted
identity solver, universal high-rank performance, a new category, a physical
TQFT for every braided input, or whole-release readiness. Failure to solve such
research problems must not be conflated with F1–F3's reproducible framework defects.

## Validation, repair order and evidence lifecycle

Validation on the unchanged published source:

| Control | Result |
| --- | --- |
| Independent category, command/batch, public consumer, comparison boundary, actual method execution/reuse and reconstruction controls | 112 tests passed, 962.372 s |
| Actual native multiplicity NF/NFR, invalid matrix controls, splitting-parent reuse, gauge equivalence, all-map exclusion and dependent braided comparison/replay | 5 tests passed, 205.233 s |
| Actual near-group annotated-source receiving/reuse and false-source/unbound-F controls | 2 tests passed, 142.402 s |
| F1–F3 and B1–B3 targeted probes | Reproduced as described above; these are missing-combination findings despite the existing tests passing |
| Exact-JSON tests and source-lifecycle inventory check | Passed |
| Published checkout status, report privacy scan and tracked whitespace check | Clean / passed |

The total is **119 existing tests passed**, with no skipped tests in these
selected runs. The source remains unchanged. These checks do not include the
whole release gate, fresh live-model research, exhaustive constructor-family
coverage, R4 enumeration or a new high-rank generic performance qualification.
The original D(A4) category was read, not expensively reverified. The C12
computation was still running at audit closeout; no terminal result is claimed.

Recommended order, without beginning implementation in this review:

1. Reconcile the exact PR/active source and correct F1 at the shared
   input/provenance boundary, including supplied, inferred, omitted and null
   witnesses across producer and consumer routes.
2. Correct F2/F3 together as one optional-enrichment responsibility. Preserve
   mathematics and original data; do not introduce another universal data model,
   blanket compatibility layer or exception-swallowing fallback.
3. Resolve B2 in those same consumers. Coordinate B1 with full-chain, keeping
   selected-result qualification separate from a whole-run audit.
4. Rerun the positive and adverse scalar/matrix/reduction controls and actual
   handoff/reuse paths on the repaired source. Then obtain independent review
   of that source before claiming receiving or reconstruction closeout.

The corrective acceptance test is a cross-path semantic test, not a source-text
assertion: irrelevant annotations and absence encodings must not change access
to the same scientific product or silently remove its valid reduction; altered
non-null mathematics, missing proof premises and damaged bound evidence still
fail at their actual owners. Existing per-module passes alone missed these
producer/consumer combinations. No additional permanent audit framework is needed.

Evidence: `WORK/theory-pr157-chain-audit-20261008-16k8Sh5K`. It contains local
reproduction scripts, scope-specific logs and a small actual native failure
control. The D(A4) independent-review product was read in place, not copied.
`reproduce_null.py` can regenerate the consumer failure without that borrowed
large product. All implementation source is recoverable at the published head;
the existing clean checkout/environment were reused. Local runner configuration
stays outside the repository.

The approximately 3 MiB of disposable consumer-control category copies were
removed after those probes completed. Their scripts and observations remain, as
does the fresh small native null-witness failure control; the disposable cases
can be regenerated. No pre-existing scientific product was removed.

## Repair and post-fix review

The correction starts from the actual PR head `308a2eb30`, in one isolated
repair worktree. The dirty ongoing theory tree and other owners' work are not
publication inputs. The existing qualified environment is reused; C12 keeps its
own unchanged frozen source. This is a bounded repair of the research/product
boundary, not another core replacement or a new compatibility framework.

- F1: occurrence readers use the shared witness names and treat null as absent,
  while retaining checks of explicitly supplied non-null values and original
  inferred witnesses.
- F2: representation restriction checks dimensions and the actual coefficient
  arrays, not opaque annotations. It adds no polynomial factorization or second
  mathematical proof. The native verifier still checks every sufficient
  splitting premise and its complete F binding.
- F3: optional representation data must have the fields needed to extract a
  basis. Missing fields supply no inferred basis rather than raising Python
  errors. Method input enrichment also omits non-object optional basis values;
  original proof inputs are unchanged. Explicit representation selection still
  exposes the original untrusted data, not a representation-law certificate.
- B1: selected-result preparation checks only that occurrence's proof/source
  join, without opening other products or optional DSH accounting. Other ledger
  outcomes remain visible as `evidence_checked=false`; readiness and positive
  ordinal lists contain only checked products. Selection makes no run-wide
  first-observed/duplicate claim. Explicit whole-run inspection retains those
  complete checks and comparisons. The affected public guidance is updated.
- B2: proof-only occurrence reads omit construction. A structured occurrence
  still checks its original construction/source relationship once, not twice;
  actual altered source bindings and broken requested records are not ignored.

The focused corrected-source pilot passes **26 tests in 113.472 s**, including
actual native NF/NFR construction with omitted, null and supplied witnesses,
read-only proof/handoff/comparison-parent/method consumption, and adverse
coefficient and unselected-product controls. An earlier pilot exposed one old
test expectation that single-result preparation inspected both positives; that
assertion was replaced with selected-only checks plus a separate exhaustive
duplicate control. No mathematical expectation was weakened.

Read-only replay of the independent review's original **D(A4), rank 14 / maximum
multiplicity 2 / 62,317 F coordinates**, now succeeds through research input,
handoff and comparison-parent readers with subprocess launch forbidden. Adding
the finite numeric annotation preserves all F coordinates and the same splitting
witness, as do the absent/text annotations. No expensive category reproof or
rewrite of its original products was used to obtain this result.

### Corrected-source regression and second review

The frozen executable commit `a2e8f4f5b85d3f3f8af91d22f5538a7f65876fbf`
passes **193 tests in 1,486.349 s, with no skips**. This broader run includes
the focused pilot controls above; their counts must not be added as distinct
tests. Native matrix and near-group checks were explicitly enabled.

| Affected responsibility | Corrected-source checks |
| --- | --- |
| Complete input and verification | Scalar/matrix core, command and batch; actual multiplicity NF/NFR, units, non-rigidity and degenerate-braiding adverse cases |
| Optional data and original evidence | Omitted/null/supplied witnesses; inert numeric annotations; malformed optional enrichment; altered non-null inputs and original byte bindings |
| Research execution and reuse | The complete method-development loop class, including typed nonresults, revision, confined execution, original inputs, selected parents and comparison feedback |
| Receiving | Complete record and original compact-archive readers, optional representation views, single-result selection, explicit whole-run inspection, and no-subprocess proof/input/handoff reads |
| Qualified mathematics | Splitting-parent reuse, annotated near-group source verification/reuse, false-source and unbound-F controls, matrix gauge/all-map exclusion, and dependent braided comparison/replay |
| Reconstruction boundary | Independent mathematical execution/product reads and failure controls with excluded producer/control layers unavailable |

The post-fix source review retraced the input selector, occurrence/proof join,
restriction, evidence readers, method reuse, comparison parent and category
handoff. It also checked the consumers of the changed readiness/ordinal lists.
No additional confirmed defect was found in this reviewed scope. In particular,
the repair adds no new verifier, retained format, version lock, persistent
validity cache or constructor-on-read. Required original archive readers and
the exact native mathematical predicates remain unchanged.

The first normal pre-push gate on `9b95ea30d` correctly blocked publication:
one Worker retry test still asserted that single-result feedback equalled an
exhaustive run audit. The observed differences were the intended inspection
fields, not lost retry history. Its replacement checks all remaining attempt
fields and exact task transport, checks that only the selected success is
qualified, and still checks that an unsuccessful retry cannot create a task or
borrow earlier proof/identity. The existing original-proof preservation and
later successful-retry assertions remain. The related **26 Worker/handoff
checks pass in 2.441 s**; this overlaps the broader run and is not an additional
26 distinct tests. No production implementation was changed for this follow-up.

The normal native pre-push hook is rerun on the final clean publication commit.
Its actual terminal result and remote head are recorded in the accompanying PR
publication comment; this report does not predeclare a future gate pass. The
test/documentation closeout does not change the mathematical implementation
qualified at `a2e8f4f5b`.

### Receiving and lifecycle limits

- B3 is resolved for this publication by repairing the exact published source,
  not by treating the dirty ongoing worktree as that source. That worktree was
  neither reset nor hot-patched and is not claimed to contain this repair;
  receiving the published increment there remains a separate reconciliation
  with its unpublished work.
- Independent review is still required before merge. Full-chain review should
  check the explicit selection semantics: unselected outcomes are recorded
  observations, not checked products; whole-run inspection retains its former
  exhaustive checks. Sender tests are not receiving acceptance.
- No fresh live-model campaign, full release qualification, exhaustive
  constructor-family sweep, R4 completion or new generic high-rank performance
  claim is included. The D(A4) replay establishes restored access/reduction
  selection, not a newly measured speedup or new mathematical category.
- Evidence lives at `WORK/theory-pr157-repair-20261008-7F48SZsd`: pilot,
  unchanged D(A4) replay, frozen-source regression and publication logs plus
  their local runners. A corrected startup is recorded separately; it is not
  counted as a completed regression. Small unittest products are temporary;
  original scientific products are read in place. One repair worktree is kept
  while the PR needs review, using the existing environment. No additional
  source snapshots or DB copies are retained. C12 keeps its original process
  and frozen source; no terminal C12 result is claimed here.
