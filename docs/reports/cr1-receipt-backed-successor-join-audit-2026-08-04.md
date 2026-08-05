# CR-1 receipt-backed successor join audit — 2026-08-04

## Scope and decision

This audit fixes the next scientific boundary after the CR-1
receipt-to-presentation-evidence adapter.  It asks how one exact positive CR-1
receipt may support a scalar `F` or joint `F/R` semantic subject and a
successor candidate claim without rerunning the same local category algebra,
while preserving the stronger independent evidence required before scientific
admission.

The accepted dependency order is:

```text
positive CR-1 presentation receipt
    -> exact receipt/coordinate adapter
    -> canonical N support and admitted Aut(N) context
    -> receipt-backed C7 one-presentation orbit result
    -> receipt-backed support record
    -> primary-only candidate claim
    -> independent C6 mathematical receipt
    -> assurance composite and released admission
```

The first five arrows may be implemented at release-candidate scope.  They
grant no admission, current-view, release, writer, or product authority.  The
candidate claim must remain mechanically inadmissible until a genuinely
independent mathematical C6 executor has replayed the exact same closed
presentation under a distinct implementation and the later assurance contract
has joined both evidence paths.

This is an execution and evidence refactoring, not a weaker scientific
standard.  Local validity is proved once per required implementation; C7
consumes that proved result rather than proving local validity again.

## Mechanical audit of the current implementation

The existing layers are individually sound for their declared inputs, but
they cannot be substituted for one another.

1. `solver_verifier_object_executor.py` and
   `solver_verifier_braided_child_executor.py` produce real primary/dependent
   one-presentation receipts.  They execute C4 and C5 as applicable.
2. `solver_verifier_contract.py` defines
   `independent_exact_replay` and `assurance_composite_exact_replay` receipts,
   including fresh-process and distinct-implementation accounting.
   At this checkpoint those are contract constructors with structural tests;
   there is no successor executor that performs the independent category
   algebra and emits such a receipt.  Receipt vocabulary therefore must not be
   mistaken for completed C6 evidence.
3. `solver_verifier_cr1_successor_adapter.py` exactly binds a positive receipt
   to complete logical `N/F/R` coordinates.  It performs no category algebra,
   canonicalization, semantic-subject resolution, or admission.
4. `atlas_support_record_v1.py` separately owns the canonical based-ring
   subject and admitted equivalence context.  This path remains mandatory and
   is not replaced by the receipt adapter.
5. `atlas_fr_context_subject.py` accepts the old proposition identity and its
   Julia driver calls the scalar fusion or braided certification ladder before
   computing the C7 orbit.  Consequently the current C7 path repeats C4, and
   repeats C5 for `R`, even when an exact positive receipt already proves those
   predicates.
6. `atlas_support_record_v2.py` replays that proposition-driven C7 component.
   `atlas_successor_admission_v2.py` replays it again during assurance.  This
   gives the old path a stronger local evidence package than one primary CR-1
   receipt, but also couples repeated local algebra to subject resolution and
   admission.
7. `atlas_successor_claim_v1.py` accepts only support-v1/v2.  Its `F` and `R`
   claims cannot consume an adapter record.  `atlas_successor_admission_v3.py`
   accepts only the v1 claim family and therefore correctly fails closed for a
   future receipt-backed claim version.

Directly passing an adapter record to support-v2 or claim-v1 is rejected.  It
would change both the input interface and the assurance meaning while keeping
the old version labels, and would silently replace an ordinary-plus-independent
local proposition with one primary receipt.

## Versioned receipt-backed C7 contract

The new C7 component is a separate versioned component and uses separate
scopes.  Its input is the exact tuple:

- one `F` or `R` adapter record that the caller-facing versioned support join
  has freshly replayed against its resolved CR-1 closure;
- the canonical logical `N` identity carried by that record;
- the existing based-ring subject support, equivalence-context relation,
  candidate admission receipt, and closed candidate admission manifest;
- the exact equivalence-context identity;
- the component binding for the receipt-backed scope; and
- for `R`, the exact receipt-backed `F` result and `F` component binding.

The registered C7 component does not import the CR-1 RuntimeContract/component
registry.  That would entangle a scientific callback with the registry that
selects it.  The caller-facing support join freshly validates the adapter and
resolved closure; the C7 component independently validates the complete
content-addressed adapter body and every field it consumes.  It then parses the
complete scalar presentation, reconstructs the admitted complete `Aut(N)`
action, and computes only the exact scalar `Aut(N)`-plus-gauge orbit key.  It
must not call the C4/C5 certification ladder, a solver, a family enumerator, an
admission component, or a writer.

The result binds:

- the adapter record rather than an old validity-proposition identity;
- both the Atlas support RuntimeContract and the CR-1 receipt RuntimeContract;
- complete logical coordinates and the canonical based-ring parent;
- the admitted context closure and exact component binding;
- the C7 kernel receipt and semantic subject;
- the exact `F -> R` result dependency; and
- explicit `false` values for independent evidence, family exhaustion,
  solution-set partition, global braiding enumeration, admission, release,
  writer, and product authority.

Its proposition is only:

> Given this exact positive local-validity receipt and this exact admitted
> based-ring context, this complete scalar presentation belongs to this exact
> one-presentation semantic orbit.

It is not an independent consistency replay, a solution-family quotient, a
category census, an admitted claim, or a product identity.

The current scalar scope remains explicit.  Genuine multiplicity and general
matrix `equivalence@v2` fail closed; they are named extensions, not discarded
data and not permanent project boundaries.

## Support and claim versioning

### CR-1 representation gate before support-v3

The new support family must also obey ADR 0040 D1 and D7.  In particular, it
must not copy support-v2's recursively expanded
`canonical-identity-reference@v1` graph under a new version label.  Doing so
would preserve the local mathematics but would recreate the already measured
path-multiplicity canonicalization wall in support, claim, assurance, state,
and assembly.

The first receipt-backed C7 identity/component candidate is therefore a
semantic differential surface: it proves the C7 execution split and exact A1
subject agreement, but it is not the final successor persistence format and
must not be recursively embedded by support-v3.  Before support-v3 is
implemented, the candidate successor must freeze a compact artifact-profile
universe and a combined RuntimeContract that bind the CR-1 receipt side, the
Atlas N/context side, the receipt-backed C7 kernel/result side, and their exact
validators in one resolved closure.  A detached compact reference grants no
verdict.  The authoritative input is the resolved closure containing every
exact byte assignment and dependency occurrence.

If the compact C7 root requires a new result-body version, that version must
be added explicitly; the current candidate identity must not be reinterpreted.
This ordering is a consequence of the already accepted CR-1 rule, not a new
resource threshold or permission to omit evidence.

A receipt-backed support record must use a new body version.  It retains the
same mathematical `F` or `R` semantic subject, but its evidence edge is an
adapter record plus a receipt-backed C7 result rather than the old
ordinary-plus-independent validity proposition.  Its direct dependencies are:

- `F`: canonical based-ring subject support, admitted context relation, and
  the exact `F` adapter record;
- `R`: receipt-backed `F` support, admitted context relation, and the exact
  `R` adapter record.

The adapter edge is never hidden inside a copied proposition.  The support
record explicitly reports `PRIMARY_ONLY_NOT_ADMISSIBLE` until the later C6
join exists.

A receipt-backed successor claim likewise requires a new claim-record body
version.  The semantic claim key may remain the existing exact key when the
subject, proposition, and equivalence context are unchanged; versioning the
evidence body must not create a second mathematical claim key.  The `F` claim
still requires the exact `N` claim, and the `R` claim still requires the exact
`F` claim.  Its support closure includes the adapter and receipt-backed support
records and explicitly denies admission authority.

Existing support-v2, claim-v1, and admission-v1/v2/v3 remain intact as
compatibility and differential paths.  They are neither deleted nor relabeled.
No existing admission validator may accept the new support or claim family.

## Independent assurance and admission gate

Final E3 assurance for the receipt-backed lane requires a new independent
mathematical executor, not another structural archive replay and not a second
run of the primary implementation.

For `F`, the executor must replay the exact complete `N/F` presentation under
a distinct implementation and emit one positive
`independent_exact_replay` receipt bound to the primary `F` receipt.  For `R`,
it must independently establish the complete braided proposition, including
the fusion parent on its own independent evidence path, or provide an exact
independent-parent/dependent-child receipt graph with the same strength.  An
`R` replay that merely trusts the primary implementation's `F` receipt is not
independent evidence for the full braided category.

For the A1 combined route, one independently executed complete braided receipt
may support both the `F` and `R` projections, provided its predicate trace
contains both predicates and each assurance join names the exact projection.
Sharing one independent execution does not merge the two claims.

The later assurance composite must bind the primary receipt, independent
receipt, both implementation identities, exact subject bytes, logical
coordinate projection, receipt-backed C7 result, support closure, runtime
contracts, and claim identity.  It composes existing evidence and performs no
category algebra.  Admission fails closed on any missing or unequal join.

The independent archive/profile-union replay already present in CR-1 validates
closure bytes, profile semantics, and route accounting.  It explicitly does
not recompute category algebra and therefore cannot serve as this C6 path.

## Required fail-closed controls

The receipt-backed lane must reject at least:

- an adapter record that does not freshly replay from the supplied resolved
  CR-1 closure;
- an `F/R` level, route, receipt, predicate projection, source presentation,
  logical coordinate, or parent-adapter substitution;
- an adapter `N` identity unequal to the canonical N support/context endpoint;
- an `R` adapter whose logical `F` parent differs from the `F` result;
- an old proposition-driven component substituted into the receipt-backed
  scope, or a receipt-backed component substituted into the old scope;
- a support record that omits the adapter edge or reports independent
  assurance before C6 exists;
- a claim that changes its semantic key merely because the evidence body is
  versioned;
- acceptance by any existing admission-v1/v2/v3 path;
- any C4/C5 category-algebra call inside adapter, C7, support, claim,
  assurance composition, state, assembly, or writer code;
- any family-exhaustion, global-quotient, census, novelty, admission,
  current-view, release, writer, or product overclaim; and
- every equal-address/unequal-body, missing dependency, duplicate dependency,
  wrong runtime, wrong component, cycle, or noncanonical-byte mutation.

Positive controls must cover the ordinary two-receipt scalar route and the A1
combined-receipt route.  The new C7 result must equal the unchanged exhaustive
scalar semantic-subject oracle on representative exact objects.  That
differential is an identity check, not permission to call the exhaustive
oracle in production.

## Science-first audit

- **Correctness:** every local-validity claim retains its exact primary
  receipt; final admission still requires a genuinely independent
  mathematical replay.  C7 consumes proved validity and proves only orbit
  identity.
- **Accuracy:** local validity, deterministic coordinate transport, canonical
  based-ring support, one-point equivalence, independent assurance, admission,
  and product identity remain distinct typed propositions.
- **Completeness:** both category and A1 route shapes retain all `F/R`
  projections and dependencies.  Full-ideal, finite-family, global quotient,
  and matrix lanes remain available behind their explicit claims rather than
  being deleted from a local-discovery path.
- **Rigor:** every reusable result is content-bound; every assurance edge names
  its implementation and exact subject; unsupported generality and absent C6
  evidence fail closed rather than being inferred.

The performance benefit is legitimate only because the dependency DAG avoids
reproving an already bound proposition.  No time, memory, rank, multiplicity,
or route budget weakens the final claim.  If the exact receipt, coordinate,
context, C7, or independent-replay join cannot be established, the result
remains non-admissible regardless of computational cost.

## Current implementation status

The primary receipt-backed C7/support/claim path, independent C6 executor, and
evidence-only assurance composite now pass for both scalar and A1 routes.  The
assurance layer respects this audit's ordering while sharpening the registry
boundary: primary claims are validated only in the native 37-profile closure,
C6 wrappers only in the native 47-profile closure, and the exact agreement is
then retained in a source-bound 49-profile closure with no category-algebra or
admission authority.  The remaining arrow to released admission is not
implemented: native compact N/context, separately bound claim validation, a
new admission version, and all later release/current-view/writer gates remain
open.

## Ordered implementation boundary

The next implementation increments are:

1. add the receipt-backed scalar C7 component/result and prove it does not
   execute C4/C5;
2. freeze and implement the combined RuntimeContract and compact successor
   artifact/profile closure required by CR-1, with no recursively expanded
   support graph;
3. add the versioned support record and primary-only candidate claim over that
   resolved closure, with old admissions mechanically rejecting both;
4. implement the real independent C6 mathematical executor and assurance
   composite over the exact same presentation;
5. add the versioned admission path only after the independent evidence and
   exact runtime/component closures pass; and
6. integrate admitted claims with category-canon membership, successor
   current-view folds, common assembly, release scope, and the single guarded
   writer.

The artifact/profile inventory and resulting implementation order are
expanded in the
[successor compact-closure pre-audit](cr1-successor-compact-closure-pre-audit-2026-08-04.md).

This ordering closes the current hot-path duplication without pretending that
candidate evidence is released scientific authority.

## Implementation checkpoint

Increments 1--3 now pass as one exact candidate vertical on both required
positive controls: ordinary scalar F-parent/R-child receipts and the A1
shared braided receipt.  The tested path is

```text
resolved CR-1 receipt closure
    -> exact F/R adapter records
    -> receipt-backed C7 without C4/C5 replay
    -> fresh compact Runtime-v3 closure
    -> support-v3
    -> primary-only claim-v2
```

Both routes are differentially equal to the unchanged proposition-driven C7
oracle.  Fatal Python and Julia controls prove that the new C7 path does not
call the C4/C5 entrypoints; fatal closure controls prove that compact closure,
support, and claim work calls no solver or category-algebra resolver.  Fresh
closure instances repeat full validation, while deterministic reuse is
restricted to the same immutable closure capability and never supplies
independent evidence.  The exact v1 F/R claim keys and N parent claim are
reconstructed by a focused compatibility implementation and compared
byte-for-byte with the legacy oracle without importing that oracle into the
production source closure.

This closes implementation blockers only.  The primary-only claims remain
mechanically non-admissible.  The existing independent archive/profile replay
is still not C6; a separate mathematical C6 path is required.

The first process-local implementation of increment 4 now passes separately.
For the scalar route it runs one independent complete F replay and one
independent complete braided F/R replay against the two unchanged primary
receipts.  For A1, one complete independent braided process supplies distinct
F and R receipts over the shared source.  Its mathematical implementation
closure contains the Atlas independent F/R kernels and exact substrate but no
primary `Verify.jl`; exact adapter, primary-receipt dependency, logical
  transport, runtime-v2, mutation, and collision controls pass.  It has no
scientific admission authority.

That executor is now closure-resolved through a separate ten-profile overlay
without changing any descriptor in the immutable 37-profile base.  The
47-profile registry explicitly types runtime-v2, the source-bound profile
RuntimeContract, the independent implementation and kernel, logical N/F/R,
complete NF/NFR transports, and the wrapper; the old generic receipt profile
remains fail-closed.  Component/effective-v17 and RuntimeContract-v4 bind the
route compiler and exact selected source closure.  Scalar and A1 wrappers pass
fresh no-algebra resolution and dependency/substitution controls.

This completes the mathematical and registered-closure portion of increment
4, not its assurance portion.  The next step is a no-algebra composite that
joins the exact primary-only claim/support/C7 closure to the matching C6
wrapper closure.  Only after that exact join, native compact N/context and
claim validation, and the required runtime/component authority are separately
closed may a new admission path be implemented.  Increments 5--6 and every
release/current-view/writer authority therefore remain open.
