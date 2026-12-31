# Bounded-enumeration and coverage pipeline

This document defines the bounded-enumeration path from a finite based-ring
intent to retained verified presentations. Existing `category_coordinate`
artifact identifiers keep their historical meaning. Most current implementations
of this generic path remain claim-scoped: Python stage owners select and account
for the work, while selected native kernels implement exact mathematics. It is
not the first rapid-search critical path.

<details>
<summary><strong>Contents</strong></summary>

- [Input proposition](#input-proposition)
- [Pipeline](#pipeline)
  - [Based-ring gate](#based-ring-gate)
  - [Cheap exact obstructions](#cheap-exact-obstructions)
  - [Complete associator scheme](#complete-associator-scheme)
  - [Solver and certificate boundary](#solver-and-certificate-boundary)
  - [Braiding](#braiding)
  - [Identity/equivalence](#identityequivalence)
- [Outcome semantics](#outcome-semantics)
- [Completeness accounting](#completeness-accounting)
- [R4 scientific-computation boundary](#r4-scientific-computation-boundary)
- [Parallelism](#parallelism)
- [Resume](#resume)
- [Implementation surfaces](#implementation-surfaces)
- [Release boundary](#release-boundary)

</details>

Current priority is owned by [the roadmap](../ROADMAP.md). The scientific
boundary is shared with the live symmetry vertical: only complete exact
presentations cross verification and identity.

The current L0 enumerator and generic F/R completion worker are
multiplicity-free. `MatrixFusionScheme` constructs a complete symbolic problem
for a supplied multiplicity-bearing ring; it is not a general matrix solver or
an exhaustive ring generator. Complete matrix constructions and supplied data
use the primary symmetry/method path and its qualified verifier without
waiting for those stronger capabilities. See the
[multiplicity dependency boundary](multiplicity.md#4-dependency-order).
For fixed finite N over C, complete polynomial existence is decidable in
principle; this does not qualify an executable completion method or give a
practical complexity bound. See the
[decidability and capability distinction](multiplicity.md#mathematical-decidability-and-executable-capability).

## Input proposition

A ring search begins with a finite manifest that fixes:

- rank;
- maximum fusion multiplicity;
- unit and dual conventions;
- commutative/noncommutative scope;
- canonical relabelling convention;
- partition or prefix ownership; and
- exact completion/exhaustion claim.

The enumerator must account for every intent in that window and produce at
most one canonical representative of each based-ring isomorphism class. A ring
outside the window is unenumerated, not nonexistent.

## Pipeline

```text
finite ring intent
  -> based-ring axioms and canonicalization
  -> proved cheap obstructions
  -> complete associator scheme
  -> exact solution proposals
  -> complete F verification
  -> complete R construction/solution when braided
  -> complete hexagon verification
  -> exact identity/equivalence
  -> retained evidence
```

### Based-ring gate

Check nonnegative integral structure constants, unit, duality, associativity,
and the declared additional properties. Canonicalization preserves the full
table and records its finite automorphism group. A canonical form is a
presentation identity, not a category identity.

### Cheap exact obstructions

Use proved necessary conditions before symbolic solving: dimension equations,
formal codegrees, grading or character constraints, and other registered
obstructions. Every rejection states its quantifier. Rejecting a ring or one
completion problem must not be widened into a global family theorem.

### Complete associator scheme

Construct every required `F` coordinate and every pentagon equation for the
declared fusion multiplicities. Include strict-unit, invertibility, rigidity,
and localization data explicitly. A reduction used for nonexistence or coverage
must justify its implication for the full asserted domain. A discovery-only
slice or ansatz may be restricted: a complete witness still receives ordinary
verification, while a miss proves nothing about the omitted domain.

### Solver and certificate boundary

The solver is untrusted. The maintained generic path uses structural
elimination, Singular and exact algebraic point extraction. Another strategy
requires a concrete complete workload and qualification against the same
normalized input; its engine name grants no authority. It proposes complete
solutions or a certificate for a scoped negative/completeness claim.

The downstream checker independently validates every complete presentation.
An engine's “done”, empty list, quotient dimension, or process exit does not by
itself prove that all exact points were extracted.

The maintained exact-basis choices are direct `std`/`slimgb`, deterministic
term-count incremental `std`, complete M1-localized incremental `std`, and the
subset-unit probe with complete `std` fallback. The incremental algorithm keeps
the entire pending-generator denominator; its internal batch parameters remain
available for controlled mathematical comparisons. Historical v2–v6
coverage-ordering and batch-8/4 `mstd` experiments use their producing revision
(`bdb752cd` retains the full portfolio), not permanent current-main branches.
Their old selectors are refused, never silently translated into another
algorithm. This retirement changes neither certificate replay nor completed
result reading, and does not establish a faster algorithm for arbitrary rings.

### Braiding

For a braided profile, construct or solve the complete `R` domain and check
both complete hexagons using the frozen convention. Raw hexagon roots are not
catalog entries until paired with the exact verified `F` parent and deduplicated
under the declared joint action.

The scalar solver uses the existing exact character extractor when every
nonzero hexagon generator is monomial or binomial. This is a local exact
reduction: the complete system contains each `r_i*s_i=1`, so eliminating
`s_i` identifies its solution set with nonzero `r_i` assignments. A binomial
becomes one integer-exponent character with its exact embedded coefficient
ratio; a nonzero monomial has no solution on that torus. Only identical
characters and `1=1` disappear. Exponents are not divided by their gcd, and
conflicting constants remain constraints.

The shared Smith extractor enumerates all diagonal roots and checks the
transformation, every assignment and the full character count. General
non-binomial systems retain their exact Groebner/triangular route; unresolved
extraction is not an empty set. These remain untrusted proposals. Ordinary
full category verification and the independently reconstructed original
hexagon point-count witness are still required by their respective claims.
Progress reports system size, Smith entry/return, root and assignment counts,
and replay entry/return; it is not a percentage for the opaque native Smith
call. Failed observation cannot change the scientific output.

### Identity/equivalence

Separate based-ring isomorphism, `F` gauge, joint `F/R` gauge, and category
identity. A candidate-local exact gauge witness can establish equivalence
without constructing a global quotient. Unrestricted matrix orbit
classification remains an implementation/research gap; finite categorification
theorems do not supply the missing computed coverage. Sampling representatives
is not an exact partition or a proof of inequivalence.

Complete verified presentations remain usable with identity explicitly
unresolved. Identity is required for the selected equivalence, distinctness or
exhaustive-quotient claim, not a prerequisite to retaining every positive
category or using it in method research.

A completed occurrence reader must join its recorded logical N/F/R to the
actual presentation bytes selected by its original F and dependent-R archives.
Matching archive references, a based-ring identity or coordinate counts alone
does not establish that binding. Carry the bytes from the same full archive
read; do not run another solver or apply attempt-resume source locks. Checking
the recorded input and character lattices is distinct from independently
re-evaluating the identity kernel's invariant values.

## Outcome semantics

At each stage distinguish:

- `PROVED`: the declared predicate is established;
- `DISPROVED`: an exact counterexample establishes failure of that predicate;
- `INPUT_INVALID` or `INPUT_INCOMPLETE`;
- `UNSUPPORTED`;
- `UNRESOLVED`;
- resource exit; and
- implementation failure.

A supplied `F` table failing pentagon disproves that presentation. It does not
prove that no associator exists for the ring. A complete no-solution claim
requires a declared existential completion problem and a replayable global
certificate.

## Completeness accounting

Completeness has several denominators:

1. every ring intent in the finite enumeration window;
2. every canonical based ring;
3. every declared completion problem;
4. every exact solution or certified empty branch;
5. every complete verified presentation; and
6. every identity/equivalence relation needed for the selected quotient.

Do not report an early denominator as a later one. In particular, zero-
dimensional ideal length, a main slice, a bounded ladder, or a set of extracted
points may leave unresolved branches or missing exact presentations.

The L0 path provides canonical immutable subtree artifacts for its exact
declared window. That statement does not extend to a larger rank or
multiplicity manifest.

## R4 scientific-computation boundary

Rank-four work showed that most wall time can occur inside symbolic
Gröbner-basis computation. R4 algorithm review therefore uses a fixed-workload
comparison of exact strategies, not repeated blind ring enumeration.

Freeze the polynomial system, localization, coefficient field, monomial order,
and certification target. Around the native call expose:

- phase entry and exact input dimensions;
- basis size, critical-pair queue, degree, and native protocol movement when
  available;
- return/failure and exact output dimensions; and
- elapsed, CPU, and memory observations.

No percentage or ETA is valid without a denominator or calibrated history.
Persistent cost or nontermination is evidence about the selected algorithm,
not category nonexistence.

## Parallelism

Parallelize independent rings, branches, or whole exact attempts only when
they have separate writable roots and measured memory headroom. Keep one
process owner and one progress surface per task. Avoid oversubscribing memory-
heavy CAS calls merely because CPU appears idle.

Within one symbolic call, use backend-supported parallelism only after a fixed
exact differential. A multi-process split must preserve complete branch
coverage and deterministic result accounting.

## Resume

Resume is local to whole closed units such as an independently validated
subtree or ring attempt under identical inputs, source, runtime, and rules.
Reopen the unit before skipping it.

Do not persist partial Gröbner bases or infer that an interrupted solver state
is valid. Completed retained databases are immutable scientific inputs and are
outside attempt-resume policy.

`search.bounded_scalar.BoundedCohort` owns one cohort plan, one complete marker
per ring and one final result. Fresh rings share one proposer and verifier;
recovered rings run every C4/C5 predicate in the new verifier and compare the
complete recorded result. All positive occurrences enter one atomic SP2 batch.
The plan owns the complete ring denominator and conservative same-attempt
reuse bindings. Old cohort-v1 and rank-four-resume-v2 protocols use their
qualified producing revisions, not separate current executors. Original
manifests and completed results are not migrated. A completed-result read
checks its recorded evidence without running algebra or matching today's
producing source; this is separate from attempt recovery.

The old Python ring scheduler is retired. Its per-ring concurrency, watchdog,
quarantine and ingestion loop are not a second recovery framework. Use the
causal attempt and qualified whole-ring recovery consumers for their declared
scope; every new experiment uses a fresh output root. A directory name or
terminal status never binds old output to a new scientific request. Native
one-ring orchestration is also retired. Current Python completion owners select
distinct proposal, full-atlas, coverage and quotient queries over the retained
exact kernels; no producer status is a recovery or database-admission interface.

Global F emptiness selects `propose_scalar_fusion(..., empty_domain=True)`, using the
same native C4 certificate and every required gauge-zero witness. It may return
positive F candidates or an unresolved result instead. Full-atlas proposals
remain a separate available route after a miss; no automatic sequence is
required for a scientific verdict. A zero proposal count, partial gauge slice
or per-F empty R domain never proves global F emptiness. The proposal envelope
retains complete proof/witness bytes but grants no downstream empty-locus
authority. Existing independent C4 replay and maintained result readers remain.

The source-blind public entry clears ambient scientific controls. The native
`fusion_empty` entry can still run a deliberately configured exact algorithm;
compare matched controls when evaluating routes. Diagnostic stderr visibility
is independent of scientific inputs. No new resume or current-source lock is
introduced, and completed databases are not regenerated.

## Implementation surfaces

Claim-scoped category-coordinate code includes:

- `prototype/autotqft/completion/scalar.py`: N-only F queries and parent-bound R completion
- `prototype/autotqft/backends/category_execution.py`: independent NF/NFR verification and serial execution reuse
- `prototype/autotqft/evidence/category_record.py`: complete original object proof, including an NF parent when used
- `prototype/autotqft/identity/scalar_quotient.py`: covered-family quotient proposals and checks
- `prototype/autotqft/search/scalar_attempt.py`: prelaunch request, complete batch and exact parent handoff
- `prototype/autotqft/search/bounded_scalar.py`: complete cohorts and whole-ring recovery
- `prototype/jl/scientific_scalar_category_proposal_driver.jl`
- `prototype/autotqft/search/rings.py` and `prototype/jl/src/PrunedRingSearch.jl`: complete bounded N production and replay
- `prototype/jl/src/Solve.jl`
- `prototype/jl/src/Presolve.jl`
- `prototype/jl/src/MatrixFusionScheme.jl`
- related exact verifier, witness, and equivalence tests

The mixed proposal/verification/quotient adapter is retired. Direct callers use
`completion.scalar.propose_scalar_fusion` with explicit `full_domain` or
`empty_domain`, and `propose_scalar_braiding` with explicit `full_domain`.
R completion takes supplied complete N/F bytes and their reference, not a
positive verifier execution. Its input and return remain untrusted. The
optional archived search binds the original F occurrence and proof separately;
dependent verification and coverage check their own positive-parent premises.
All returned rows are materialized; the flags select the request's quantifier,
not a hidden candidate cap. Causal consumers use the same prepared request and
complete-return assembler. A small durable request record binds the invocation
and original F parent; the existing complete batch is the only return root.
Recorded reads check original bytes without a current-source lock. Obsolete
three-archive attempt experiments use their producing revision, not a second
current compatibility reader.
These generic capabilities remain claim-scoped; their package location alone
does not broaden the supported live search or confer mathematical authority.

The obsolete native `ring_result@v2` replay command and its exclusive rank-one
test use the preserved pre-retirement revision `eed34033`. They are not current
entrypoints. The original four-file rank-one fixture remains unchanged; current
completion rejects supplied F/F/R in N-only queries, and current scalar coverage
tests independently exercise complete rank-one F/R validity, coverage, both
quotients and their refusal controls. The obsolete structural ring-result and
compact KB-grade reader is qualified at `ad954dd7`, not a current endpoint.
`evidence.category_contract` retains the actual scalar/multiplicity input and
verdict contracts plus NOCAT pivot/witness accounting. Shared NOCAT definitions
in the ring-result schema remain necessary for current empty-domain proposals;
their shape checks do not substitute for independent mathematical replay.

## Release boundary

Finite ring enumeration, verified category presentations, a quotient, external
comparison, database admission, and public release are separate milestones.
No ring-pipeline run directly authorizes writer or product state.
