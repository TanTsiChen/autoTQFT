# Project status

This page describes the capabilities available on `main` and the limits of
their evidence. The latest scientific change covered here is
[PR #755](https://github.com/TanTsiChen/autoTQFT/pull/755), merged on
27 December 2026. See the [Development plan](docs/ROADMAP.md) for priorities,
[architecture](docs/ARCHITECTURE.md) for the code and
[research reports](docs/reports/README.md) for the underlying studies.

[Capabilities](#current-code-state) · [Limitations](#nonclaims-and-known-gaps) · [Milestones](#research-milestones)

## Current code state

| Starting point | What can be done today | Where to start |
| --- | --- | --- |
| Fusion rules or partial data | Investigate constructions, solve selected completion problems and check complete solutions in exact arithmetic. | [Theory tools](docs/FUSION_CATEGORIES.md) |
| Complete fusion or braided fusion data | Verify coherence, retain the original presentation and proof, and investigate identity separately. | [Verification](#category-construction-and-verification) |
| A verified category | Check additional structures and ask whether its given braiding describes unitary bulk anyons. | [Topological qualification](#topological-qualification) |
| A target topological order | Propose interactions, prepare a physical model and compare independent numerical findings with target predictions. | [Lattice research](#full-chain-and-numerical-connection) |
| A Hamiltonian | Compute low-energy states and observables with explicit physical constraints, even without a target theory. | [Numerical capabilities](#numerical-capability-and-qualification) |
| A research result | Locate its inputs, scope, limitations and supporting calculations. | [Evidence index](docs/reports/README.md) |

The software is in active development. Research results and working tools
have their own validation records. The [first matrix research release](docs/ROADMAP.md#first-matrix-research-release),
[numerical release](docs/ROADMAP.md#numerical-topological-extraction-release)
and production database activation require separate decisions.

<details>
<summary><strong>Fusion rules and exact verification</strong></summary>

### Category construction and verification

Independent exact verification accepts complete scalar and matrix presentations
of fusion rules and associators (N/F), with braiding data (N/F/R) when supplied.
The verifier checks all required channels, including multiplicities. An
existing verified N/F parent can also be used to check an extension by R.
A positive result establishes the specified structure in the submitted bases.
Equivalence, novelty, exhaustive coverage and physical interpretation each
need additional evidence.

For example, a construction completed on 15 October 2026 resolved the open
categorification problem for the [rank-six fusion rules *R*′(4)](https://arxiv.org/abs/2608.06064),
with maximum fusion multiplicity four. The verifier checked its complete N/F
data and every pentagon equation. See the [research timeline](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/category-timeline.md)
and the [data and verification scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/manuscript-categories.md).
The [rank-12 extension](docs/reports/theory-rank12-extension-2026-10-16.txt) builds on this category.

A [later independent run](docs/reports/theory-rprime4-receiving-2026-10-21.txt)
produced a second verified N/F presentation for the same fusion rules.
Whether the two associators are equivalent remains open.

</details>

<details>
<summary><strong>Physical interpretation of a verified category</strong></summary>

### Topological qualification

[Direct classification](docs/design/categorical-refinement-profiles.md#direct-interpretation-of-the-given-braiding)
asks whether the **supplied braiding** describes bulk anyons of a unitary
bosonic or fermionic topological order in 2+1 dimensions. Read `physical` on
the [qualification report](docs/guides/interpretation.md#category-level-topological-qualification).
The independent mathematical conclusions remain available even for a
nonunitary category.

| `physical.status` | Meaning |
| --- | --- |
| `interpreted` | A compatible unitary structure and positive ribbon data are proved. Trivial transparency gives `bosonic_unitary_modular`. A transparent sector equivalent to sVec gives `fermionic_super_modular`. |
| `inapplicable` | A proved obstruction rules out the supported direct interpretations. |
| `unsupported` | No braiding was supplied. This input fact survives an unsuccessful qualification run. |
| `unresolved` | The required checks did not settle the question. Inspect the reason and the separate mathematical branches. |

An unsuccessful proposed inner product can coexist with an independent
proof of unitarizability. The [classification tests](docs/reports/theory-bulk-classification-2026-12-27.md)
include changes of basis, nondiagonal metrics, different transparent sectors,
nonunitary examples and inputs from earlier lattice studies. The operation
neither searches for every possible braiding nor assigns a phase to a
microscopic Hamiltonian.

The following calculations have distinct inputs and conventions.

- [Properties](docs/design/categorical-refinement-profiles.md#current-optional-property-supplement)
  can be checked on supplied witnesses. The separate qualification operation
  can recover and verify a metric without a prior choice of profile.
- The [bosonic and fermionic branches](docs/design/categorical-refinement-profiles.md#category-level-topological-qualification)
  retain the quantities established for each branch. Examples include modular
  data for bosons, reduced S and squared twists on fermion orbits, and
  conditional disk entropy constants. A result for the Drinfeld centre
  concerns the bulk of a separate state-sum construction.
- [Selected spin refinement](docs/design/categorical-refinement-profiles.md#selected-fermionic-torus-refinement)
  requires a second proof for a modular extension, a specified fermion and
  an embedding. It gives parity dimensions and maps between torus spin
  sectors for that choice. The [punctured S calculation](docs/reports/theory-punctured-spin-s-2026-11-04.md)
  handles odd states from fixed vortices. No extension is chosen implicitly.

Existing [profile-based outputs](docs/design/category-proposal-input.md#first-release-interpretation-boundary)
and [selected comparisons](docs/reports/fullchain-theory-quantity-receiving-2026-11-05.txt)
remain available at their own scopes. A classification alone does not
supply every observable to every research agent. See the
[remaining integration work](docs/ROADMAP.md#topological-predictions-and-comparison).

</details>

<details>
<summary><strong>Computing with anyons</strong></summary>

### Braiding and computation

The [rank-26 calculation](docs/reports/exact-braid-capability-2026-11-09.md)
checks the parent category, all 26 centre objects and 676 tensor
decompositions. The [physical certificate](docs/reports/rank26-physical-capability-certificate-2026-11-10.md)
relates the rank-26 bosonic category and its rank-16 fermion centralizer
to the specified qutrit encoding. The joint rank is 1,689 over the twelve
pair-charge sectors. The fermionic statement specifies even parity.
Preparation and fusion readout are assumptions. This does not establish
gate synthesis cost or microscopic control.

The [grouped encoding calculation](https://github.com/TanTsiChen/autoTQFT/blob/9a4897e510e7eabbe6456d7e162589ec47571070/docs/reports/grouped-encodings-2026-12-22.md)
extends this encoding to all 24 non-Abelian types in the bosonic theory
and all 14 in the fermionic theory under the stated preparation and readout
assumptions. The [research record](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/category-timeline.md)
identifies the revision used for this calculation. The corresponding
[software changes](https://github.com/TanTsiChen/autoTQFT/pull/723) are
outside the mainline baseline described here.

[Checks on other categories](docs/reports/braid-capability-generality-2026-11-09.md)
include universal Fibonacci encodings, finite images on selected Ising and
A1 level-four spaces, and a multiplicity-bearing A2 example whose
universality remains unresolved.

</details>

<details>
<summary><strong>Lattice models and numerical assessment</strong></summary>

## Full-chain and numerical connection

### Category-to-lattice delivery

A researcher can specify a target directly. The [integrated proposal workflow](docs/guides/model-search.md#preparing-and-launching-a-proposal)
requires a retained category root. [Category export](docs/design/category-proposal-input.md)
preserves the presentation and its source. Theory predictions can be
selected separately. The [lattice specification](docs/design/lattice-model-v2-release.md)
describes the operator and the [physical conditions](docs/design/lattice-physical-conditions.md)
specify the problem to solve. A numerical task can be prepared without
passing the target or predicted answers to the numerical researcher.

In [new studies](docs/guides/numerical-research/proposals.md), the numerical
and comparison agents run in separate `research-files` sessions. The
comparison agent receives the original assessment and relevant theory
materials. The [comparison input repair](docs/reports/fullchain-comparison-inputs-2026-11-26.txt)
uses a common selection for ordinary local access and explicit remote
preparation. A remote run still needs its selected files staged. Earlier
findings obtained without those files retain that limitation.

### Numerical capability and qualification

The physical input supports spin, fermion, hard-core boson and other
finite local Hilbert spaces. Unbounded boson occupation and the choice of
a controlled truncation remain open under [#554](https://github.com/TanTsiChen/autoTQFT/issues/554).

Use the [numerical package](prototype/autotqft/numerical/README.md)
directly or the [ordinary-file research host](docs/guides/numerical-research.md#ordinary-file-numerical-research).
The retired Study protocol remains available for
[recovery](docs/guides/comparison.md#persistent-numerical-execution)
of the original checkpoint and jobs. The [retirement report](docs/reports/fresh-study-entry-retirement-2026-10-14.md)
records the transition.

| Method | Evidence and interpretation |
| --- | --- |
| [Exact diagonalization](prototype/autotqft/numerical/ed-operations.md) | Dense, sparse and matrix-free calculations, including supported symmetry sectors. A restricted spectrum establishes only the stated sector result. |
| [Finite DMRG](prototype/autotqft/numerical/mps-operations.md) | Native TeNPy finite MPS, excited-state targeting and refinement of retained states. Assess state quality and coverage separately. |
| [Local and entanglement measurements](prototype/autotqft/numerical/entanglement.md) | Local operators, correlations, physical-region entropies and finite-size estimates, with state and geometry dependence. |
| [Modular data](docs/design/first-round-numerical-protocol.md) | MES overlaps and physical operations under specified cuts, sectors and basis conventions. Preserve competing label assignments and failures of the subspace checks. |

A physical assessment requires the actual ordered levels and exterior gap
for the proposed low-energy subspace. Check sector coverage, state quality
and finite-size effects before interpreting a comparison. A returned
quantity or completed computation alone cannot establish the phase.
[PR #757](https://github.com/TanTsiChen/autoTQFT/pull/757) addresses
applicability checks for finite spectra and modular projections. Its proposed
changes are outside this baseline.

The [benchmark inputs](harness/benchmarks/numerical/README.md) and the
[first-release evaluation](docs/ROADMAP.md#first-release-benchmark-and-publication-boundary)
serve different purposes. Existing model studies or selected operation tests
do not establish general autonomous performance.

### Lattice research continuation

A comparison can motivate a new model, further measurements, or a decision
to stop at the current scope. The [H47 correction](docs/reports/fullchain-evidence-sufficiency-2026-11-05.txt)
was merged in [PR #667](https://github.com/TanTsiChen/autoTQFT/pull/667).
It allows a study to conclude once the stated finite-size question has
been answered. The [spin-1 example](examples/h47-spin1-honeycomb/README.md)
documents the numerical evidence. General stopping quality remains open
under [#644](https://github.com/TanTsiChen/autoTQFT/issues/644).

The [November handoff review](docs/reports/fullchain-receiving-closeout-2026-11-27.txt)
records the original returns, including an unanswered comparison and a study
that expired before further feedback. The [notification repair](docs/reports/fullchain-stale-owner-notices-2026-11-28.txt)
checks the current owner state before offering a queued notice. These
operational changes preserve the scientific scope of the recorded studies.

### Receiving and shared baseline

The [development plan](docs/ROADMAP.md#open-work-and-acceptance) tracks
the remaining checks on research decisions, numerical methods and shared
execution, including the use of merged features in actual investigations.

Numerical calculations and theory qualification can run independently.
The [task handoff](docs/reports/fullchain-task-handoffs-2026-11-08.txt)
and [selected quantity comparisons](docs/reports/fullchain-theory-quantity-receiving-2026-11-05.txt)
exercise specific consumers. Scientific review of broader autonomous search,
choice of follow-up and [prediction coverage](https://github.com/TanTsiChen/autoTQFT/issues/648)
remains separate.

For distributed runs the [execution package](prototype/autotqft/execution/README.md)
tracks original commands and results. [Working data](docs/reports/node-local-working-data-709-2026-11-19.txt)
and [selected inputs](docs/reports/node-local-input-layout-709-2026-11-20.txt)
have explicit locality requirements. Successful submission and delivery
supply no extra information about physical convergence.

</details>

<details>
<summary><strong>Fusion category searches and external validation</strong></summary>

## Scientific state by lane

### Rapid LLM-compatible symmetry lane

Researchers can combine symmetry constructions, enumeration, generated
methods and direct verification of supplied data. Retaining a method makes
it available for further experiments. Its output must still pass independent
verification. The [research tools review](docs/reports/theory-research-tools-receiving-2026-09-30.md)
and [research products review](docs/reports/theory-research-products-receiving-2026-10-12.md)
describe the scope of reuse.

#### Selected high-multiplicity structures

| Case | What was checked |
| --- | --- |
| Affine and quotient constructions | Selected [quotient and local-module examples](docs/reports/fusion-closure-and-single-construction-2026-09-13.md) exercise the matrix implementation. Cost and applicability depend on the construction and basis. |
| Multiplicity spaces | [High-multiplicity studies](docs/reports/theory-high-multiplicity-receiving-2026-09-25.md) exercise complete presentations with explicit fusion bases. A rank or a largest block size alone gives no coverage estimate. |
| Generated methods | Independent [research proof checks](docs/reports/theory-research-proof-check-2026-10-12.md) apply to the selected propositions. Experimental code cannot certify its own result. |
| Matrix comparisons | [Selected pairs](docs/design/equivalence-v2-candidate-pair-decision.md) can be compared using exact evidence. General linear gauge equivalence remains open outside the supported cases. |

#### Active Z17 boundary

The selected rank-18 input has maximum multiplicity 17 and complete N/F.
The [source-theorem proof](docs/reports/source-question-admission-audit-2026-09-11.md#public-source-theorem-proof-and-generated-method-consumer)
checks all source premises and F coordinates. No braiding is supplied.

### Z5 near-group lane

Ten complete 41-N/1,497-F/no-R parents form three selected complex-linear fusion
classes: {1,10}, {2,3,6,7}, {4,5,8,9}. Full source/parent/metric checks, seven
spanning proofs and three exclusions close the [selected partition](docs/reports/z5-theorem-partition-2026-09-10.md).
Source orbits/unitary uniqueness do not establish unitary existence or general
GL classification. The stopped generic 10-versus-7 algebra is not a restart target;
general matrix C7 and historical pair reads retain their separate scope.

### Rank-four bounded enumeration and coverage

The ten original multiplicity-free rank-four N inputs have complete joined
scalar fusion/braiding evidence:

| Ring | Complete N/F | F classes | F gauge parents / R domains | Complete N/F/R | Joint classes |
| --- | ---: | ---: | ---: | ---: | ---: |
| R4_001 | 8 | 4 | 8 | 64 | 10 |
| R4_002 | 8 | 4 | 4 | 16 | 16 |
| R4_003 | 4 | 2 | 2 | 4 | 2 |
| R4_004 | 20 | 3 | 5 | 5 | 3 |
| R4_005 | 3 | 3 | 3 | 6 | 6 |
| R4_006 | 8 | 3 | 4 | 16 | 10 |
| R4_007 | 8 | 4 | 4 | 8 | 8 |
| R4_008 | 8 | 4 | 4 | 0 | 0 |
| R4_009 | 4 | 4 | 4 | 0 | 0 |
| R4_010 | 0 | 0 | 0 | 0 | 0 |
| Total | 71 | 31 | 38 | 119 | 55 |

All 20 positive and 18 independently empty R domains join original F coverage,
global/gauge quotients, complete children, SP2 and terminal accounting.
R4_010 includes slice and complementary-stratum emptiness proofs.
The [ten-ring audit](docs/reports/source-question-admission-audit-2026-09-11.md#joined-ten-ring-proof-audit)
retains unchanged originals and full zero-stratum/inverse/scheme obligations.

### Generic scalar category completion

The [original-source audit](docs/reports/source-question-admission-audit-2026-09-11.md)
tracks each selected ring through fusion and braiding completion, including
empty braiding domains.

| Selected original input | Complete result | Exact scope |
| --- | --- | --- |
| R5_016 (C5) | Five N/F, three F classes; five R domains (one positive/four empty), five N/F/R and three joint classes | Original 64-variable/266-equation system reduces reversibly to two variables/two generators |
| R5_014 | Sixteen N/F, two F classes; four omitted strata and both F-gauge R domains independently empty | Original 566-variable/12,035-generator system reduces reversibly to five variables/18 generators; no braided positive |
| R5_013 | Sixteen N/F, two F classes; both omitted zero-chart obligations and both empty R domains close | No braided positive; whole 16-object primary batch preserves full kernels/coverage/quotient |
| R3_003/R3_004 | Three N/F and three F classes each; six F-gauge R domains total, four positive/two empty | Respectively six and three N/F/R/joint classes; not an all-rank 3 braided census |

### A1 symmetry verification

The general exact constructor, independent formula replay and full subcategory
consumer are qualified, including historical positive differentials at levels 5–13
and the R4_005 level 7 even-subcategory through ordinary proof, C6 and scalar
identity. Fixed experiment wrappers are retired; completed outputs remain
unchanged. [Whole-consumer review](docs/reports/r4-a1-wrapper-retirement-2026-09-09.md).

### Z14 and external sources

The selected Z14 endpoints/source reduction are closed, not a family census
or novelty result. The old numerical plan's 140 unrun slots and retired producer
are historical, not a restart target after exact source elimination.

Bounded external checks do not require fresh enumeration:

| Scope | Source/product positions | Comparisons | Compatible / nonmatching | Inapplicable |
| --- | ---: | ---: | ---: | ---: |
| A1 levels 1–4 | 22 | 22 | 5 / 17 | 0 |
| so(5)_2 | 16 | 16 | 4 / 12 | 0 |
| Original S2 | 32 | 8 | 2 / 6 | 24 |
| R3_003/R3_004 | 18 | 8 | 4 / 4 | 10 |
| R4_005 | 12 | 4 | 2 / 2 | 8 |

Each product has independent complete N/F/R checking before its applicable
S/h comparison. Nonmodular/non-pseudo-unitary positions are explicitly inapplicable,
not invalid categories or completed comparisons. [A1 qualification](docs/reports/a1-exact-modular-projection-qualification-2026-09-12.md)
and the [source audit](docs/reports/source-question-admission-audit-2026-09-11.md)
preserve complete fibres/conventions. S/h compatibility is not category identity;
a mismatch is not an external-error verdict.

### AnyonWiki validation

The [fixed-source audit](docs/reports/anyonwiki-current-complete-data-audit-2026-11-05.md)
covers the multiplicity-free catalogue at ranks one through seven.
Multiple downloads can supply identical data to the verifier.

| Unit counted | Total | Passed | Failed |
| --- | ---: | ---: | ---: |
| Linked presentations | 989 | 965 | 24 |
| Distinct complete inputs (N, F) or (N, F, R) | 619 | 607 | 12 |

The paper reports the [distinct inputs](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/anyonwiki-verification.md).
Each failing input occurs twice. Among the 24 failing presentations,
20 violate a hexagon equation with valid fusion data and four violate a
pentagon equation. The audit also links 760 original category records.
Identical inputs and equivalence of categories are separate questions.

</details>

<details>
<summary><strong>Research methods and software implementation</strong></summary>

## Research methods and implementation

### Agentic Theory Research Campaign (2026-09)

The [campaign review](docs/reports/theory-search-campaign-review-2026-09-22.md)
distinguishes the original searches from subsequent mathematical review,
tool improvements and adoption. Reproducing a known family and discovering
a new category require different evidence.

### Multiplicity Laws Research Campaign (2026-09)

The [multiplicity study](docs/reports/multiplicity-laws-receiving-2026-09-30.md)
records the checked statements, examples and unresolved research questions.
Its results are bounded by the hypotheses in that report.

### Repository contraction and scientific evidence

The [theory reconstruction](docs/reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08)
delivered a common path for complete data and independent verification.
Original records retain their producing revision and conventions. A retired
producer can require checkout of that revision for replay. See the
[source inventory](scripts/source_lifecycle_inventory.csv) for the current
classification of executable files.

### Executable scientific chain and language boundary

[Architecture](docs/ARCHITECTURE.md#2-live-owners) identifies the current
Python entry points, exact backends and numerical dependencies. A direct
mathematical operation can run without a model session. Optional dependencies
are needed only by the operations specified in the [environment guide](docs/guides/environments/profiles.md#environment-profiles).

### Qualified ownership, correctness and cost

The [complete-verifier study](docs/design/theory-development-execution-plan.md#complete-verifier-path-qualification)
checks costs through evidence retention. The timing of a kernel alone does
not give the cost of checking and reopening a scientific result.

### Measured scientific-consumer costs

These measured workloads preserve their complete predicates and original reads;
they are not universal costs or timings for unqualified inputs.

| Selected consumer | Qualified observation | Evidence |
| --- | --- | --- |
| Supplied D(A4) verification, including splitting-certificate preparation | 54.565 → 22.105 s | [Splitting study](docs/reports/splitting-basis-pentagon-study-2026-09-21.md) |
| Public cyclic-twisted D(A4), power 1 | Construction plus complete verification 67.815 → 38.271 s; new whole worker validation 38.594 s | [Graded-basis consumer](docs/reports/splitting-basis-pentagon-study-2026-09-21.md#cyclic-twisted-constructor-bases-reach-research--2026-09-28) |
| Supplied rank-11/max-9 CG verification, including certificate preparation | 16.953 → 14.582 s | [Splitting study](docs/reports/splitting-basis-pentagon-study-2026-09-21.md) |
| Rank-21/max-2 power-one quotient; separate pair distinction | Proposal through final reads 407.353 s; whole process 409.10 s /7.29 GB. Pair distinction 56.50 s without gauge solving | [Construction report](docs/reports/fusion-closure-and-single-construction-2026-09-13.md) |
| Rank-18/max-17 source-proof process | 695.98 → 433.11 s; RSS 11.72 → 18.33 GB | [Local field reuse](docs/reports/source-question-admission-audit-2026-09-11.md#one-local-field-embedding-owner) |
| Rank-64 selected product, complete N/F/R materialization only | 28.012 → 21.768 s; process RSS 2.26 → 0.48 GB; every output coordinate unchanged | [Selected fusion](docs/reports/p1r-release-target-review-2026-09-21.md#direct-selected-product-fusion--2026-09-28) |
| Fixed original rank-18/max-17 coefficient-field/matrix preparation | Disabled-cache 95.44 s → existing-cache 9.40 s in the bounded preparation probe; actual full-parent method with all 306 coordinate round trips takes 20.83 s. No solve or whole-category speedup claimed | [Native research loading](docs/reports/p1r-release-target-review-2026-09-21.md#read-only-package-caches-for-native-research--2026-09-29) |

</details>

## Nonclaims and known gaps

- The project makes no general claim of novelty, unrestricted rank-four coverage,
  a general matrix-GL quotient, complete external union or full physical TQFT.
- M3's independent S2 pair proof is not universal SP2-invariant assurance;
  the compatible external fibre remains unresolved as category equivalence.
- The recorded finite G5 package and independent receipt are not currently
  replayable: their canonical 4,666-byte and 2,614-byte files remain unlocated.
  Its retired historical execution needs restored bytes and producing source.
- The 353-entry historical ring-summary count remains deferred without
  per-ring proof; coarse/unrun/timeout observations are never negatives.
- Fresh composite E3 native results still need configured LRAT producer/reference
  executables. The retired Atlas proposal registry is not a current writer.
- Complete source solutions, complete N/F, complete N/F/R, identity, coverage,
  external comparison, novelty and admission remain separate claims.
- Product L0/L1/L2, signatures/trust, admission, writer/DB activation, direct API
  deployment and full Stage-I genesis remain later human decisions.
- Full remaining task obligations stay visible in the checkpoint and ledger;
  priorities belong to the roadmap. The [release criteria](docs/ROADMAP.md#release-nodes)
  specify what remains to be demonstrated.

<a id="compact-milestone-history"></a>

## Research milestones

The [research highlights](docs/RESEARCH_HIGHLIGHTS.md) trace the development
of category verification, braiding calculations and numerical studies.
For individual results see the [research archive](docs/reports/README.md).
[Decision records](docs/decisions/README.md) explain changes in design.

## Maintenance rules

Replace obsolete current facts instead of adding a successor chronology.
Put detailed experiments in their existing reports; keep complete unresolved
scope in the checkpoint/ledger. Follow [documentation policy](docs/DOCUMENTATION.md).
Never rewrite completed scientific data to fit current code.
