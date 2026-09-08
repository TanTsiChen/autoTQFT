# Scientific correctness and verified-target bootstrap audit

**Date:** 2026-09-04
**Reviewed integration revision:** `510658d9`
**Scope:** scientific objectives, category/TQFT interpretation, construction
claims, finite-size inference, and external inputs for realization design
**Status:** completed scoped review; contract formats and numerical methods
remain subject to incremental review

## Scientific conclusion

The research objective is coherent: obtain rigorously verified categories,
specify their intended TQFTs, propose microscopic models, and use reproducible
finite-size calculations to assess whether those models support the intended
TQFT or another legitimate TQFT at low energy. General lattice models are the
development mainline. Coupled-wire, continuum many-body/FQHE, and action
presentations retain their own scientific roles and justified connections.

The framework must also return unresolved, gapless, or symmetry-breaking
interpretations where appropriate. If a topological sector coexists with
gapless degrees of freedom, identifying that sector does not establish a pure
TQFT description of the entire infrared theory. A failed intended-target
comparison is useful even when no alternative can yet be identified.

The main scientific boundaries in the current design are sound. The audit
finds one concrete mathematical error in a current transformation table and
several places requiring more explicit interpretation. It also finds that
using a small collection of verified external targets is a reasonable way to
develop the full chain without waiting for novel or high-rank category
production. Verification of supplied complete data must not be confused with
solving for missing data or computing a global identity quotient.

## Review boundary

The review covers:

- the original design at `b061b0bee0dfe23aff97f748a9a8ed3e050bad09`, the detailed
  realization protocol at `1c208063d47de13728c84819d2e73cc52c46e673`, and
  ADRs 0004, 0005, 0007, 0015, 0019, and 0055;
- the current scientific overview, system overview, realization protocol,
  core model, theory/realization contracts, and claims/evidence contracts at
  the reviewed integration revision;
- the [early-design preservation audit](early-realization-design-preservation-audit-2026-09-04.md)
  and [contributor-fork execution review](lattice-ed-fork-execution-review-2026-09-04.md),
  including the numerical source pin `f76c64bd20ecd3c07d985f71fd58b497d2cf600e`;
- the public closed-scalar verifier, complete scalar input contract, retained
  theory evidence boundary, external-source parser/bridge descriptions, and
  existing source-validity and resource reports; and
- a read-only comparison with theory revision
  `d1dacad17468599d03fa98228d22e9f329cc7c83`. Its relevant later changes extend
  finite-symmetry construction/verification; they do not change the inspected
  generic closed-scalar entry point or repair the FP-dimension table entry.

This is a scientific design and source review, not a new execution of the
external corpus or an independent qualification of every verifier. Numerical
defects reproduced in the earlier fork review must be resolved before using
the affected numerical results. No live theory worktree, ED implementation,
dataset, or schema is changed by this audit.

## Disposition of the earlier and current design

| Scientific issue | Assessment | Consequence |
|---|---|---|
| Automated category, model, and numerical proposal/verification | Retain the original full-chain objective and current separation of evidence | Success is a collection of scoped mathematical and physical claims, with failures and alternatives retained |
| Global category production before realization | Not a scientific prerequisite; current incremental entry is appropriate | Known verified external or internally reproduced inputs can exercise the chain |
| Category to TQFT | Current typed boundary is necessary | A valid category must meet the selected construction's structural and physical prerequisites |
| Construction routes | Retain the earlier plurality and current capability map | Check each route's actual output and assumptions; a center or higher-dimensional bulk is not an implicit realization of a different target |
| Mechanism before model proposal | A compulsory successful mechanism is too restrictive | Mechanisms guide proposal, scales, and tests; exact subclaims retain exact status and a failed mechanism need not refute the model |
| Universal numerical ladder | Historical cost staging is useful; a universal observable battery is not | Schedule applicable tests by cost and remaining ambiguity; keep DMRG deferred |
| Finite-size phase identification | Current evidence axes are appropriate but need an explicit alternative-TQFT path | Distinguish support for the intended target, support for another target, unresolved competitors, and inadequate data |
| External validation | The separation from generation is correct; input data levels differ | Admit complete verified targets without requiring a new search, while retaining partial records as partial |
| Galois transformation of FP dimensions | The current table is mathematically incorrect | Recompute the positive fusion-ring invariant; do not substitute another algebraic conjugate |
| Target-conditioned automation | Scientifically useful when measurements and acceptance remain independently defined | Retain raw data, selection history, unfavorable outcomes, and hypotheses outside the target collection |

The earlier audit already records why automatic chirality rejection from a
microscopic symmetry, universal commuting-projector coverage, modular-data
filters standing in for algebra objects, and mandatory region or DMRG gates
must not be restored. Those corrections remain in force. Merely preserving
every historical requirement would preserve scientific mistakes as well as
useful ideas.

## Category and TQFT correctness

### FP dimensions under Galois conjugation

Section 6 of [the theory and realization contracts](../THEORY_AND_REALIZATION_CONTRACTS.md)
incorrectly assigns `sigma(d_i)` as the FP dimension of the Galois-conjugated
category. With unchanged labelled fusion multiplicities, the multiplication
matrices are unchanged nonnegative integer matrices. Their distinguished
Perron eigenvalues are therefore unchanged.

The definition is in [EGNO, *Tensor Categories*, first edition](https://math.mit.edu/~etingof/egnobookfinal.pdf),
Definition 3.3.3 and Proposition 3.3.6, printed page 53.
`scientific-ref:EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3`

A local counterexample uses the fusion rule `x*x = 1 + x`:

\[
N_x=\begin{pmatrix}0&1\\1&1\end{pmatrix},\qquad
\operatorname{FPdim}(x)=\frac{1+\sqrt5}{2}.
\]

Applying `sqrt(5) -> -sqrt(5)` to this number produces a negative eigenvalue,
not the FP dimension of the unchanged ring. This elementary calculation
distinguishes conjugating an algebraic value from determining the FP dimension
of a transformed presentation. Pivotal dimensions and positive/unitary
profiles have their own transformation questions. The table also needs
explicit normalization handling for modular Galois transport, instead of a
single permutation description for all data. The accompanying correction
binds that requirement to the relevant EGNO definitions and proof. These are
document corrections; the review has not established a corresponding runtime
defect.

### A construction must return the intended theory

Complete exact `N/F/R` establishes only the category profile actually checked.
For the chosen Hermitian equilibrium lattice profile, compatible unitary
structure and the required ribbon/modular or fermionic/spin interpretation
must also be accounted for. A mathematically valid nonunitary category can
remain in the mathematical collection without becoming an eligible target
for that physical profile. A constructor or source label cannot supply absent
structure by association.

A string-net's unitary fusion input and its anyon output are distinct: the
latter is the Drinfeld center. See [Christian et al., arXiv:2303.04711v1](https://arxiv.org/abs/2303.04711v1),
Abstract.
`scientific-ref:Christian_et_al_string_net_center@arxiv_2303_04711v1`
The model proposal must therefore bind the actual output and its relation to
the desired target. The same rule applies to gauging, condensation, coupled
wires, and boundary constructions. A failed route does not establish absence
of all possible lattice realizations.

Anyon data also need not specify the full invertible response. In the Abelian
description, the bosonic E8 state has no nontrivial anyons and eight chiral
edge bosons; its chiral central charge differs from the trivial state by 8.
See [Lu and Vishwanath, arXiv:1205.3156v1](https://arxiv.org/abs/1205.3156v1),
Section II.2.2, Equation (20) and the following paragraphs.
`scientific-ref:Lu_Vishwanath_E8_invertible_response@arxiv_1205_3156v1`
Consequently, the target must say whether it specifies only the anyon theory,
also specifies an invertible sector/central-charge lift, or deliberately
quotients that distinction. An unspecified lift cannot be numerically
confirmed as a unique full low-energy theory.

## What finite-size observations can establish

The numerical object is a declared Hamiltonian family and its finite
instances. Each result binds sizes, geometry, boundaries, sectors, parameters,
and achieved numerical quality. An isolated finite matrix is not by itself a
definition of a thermodynamic phase. A finite spectral separation can be
measured accurately without proving a nonzero thermodynamic gap.

The observations require distinct interpretation checks:

| Observation | Useful question | Inference that is not justified by that observation alone |
|---|---|---|
| Low-energy spectrum and apparent multiplicity | Is there a separated low-energy manifold, and how does it change with size, sector, and perturbation? | A target-sized eigenvector request measures the degeneracy, or any matching degeneracy is topological |
| Local observables and matrix elements within the low-energy space | Are the states locally distinguishable, ordered, or mixed by the selected probes? | No detected order excludes every symmetry-breaking or gapless explanation |
| Entropy combinations | Are the values compatible with a predicted universal term under the region and scaling assumptions? | A nonzero extracted constant always proves intrinsic topological order |
| Loop, transport, and modular data | Which candidate theories remain compatible under the method's geometry and convention requirements? | Every ED geometry supports S/T extraction, or exact S/T identifies every category uniquely |
| Several sizes or analysis choices | How robust is the interpretation within the measured range and stated correction models? | A favorable fit is a universal thermodynamic proof |

For the degeneracy issue, an elementary local example is two independent
ferromagnetic Ising layers on a connected lattice, each with
`H = -sum_<ij> Z_i Z_j`. Their joint ground space has dimension four, but its
four product vacua are distinguished by single-site magnetizations. A
fourfold ground space alone cannot decide the intended topological claim.

Entropy requires a separate caution: [Williamson, Dua, and Cheng,
arXiv:1808.05221v1](https://arxiv.org/abs/1808.05221v1), Abstract and
"An example with spurious TEE," exhibit nontopological contributions to
standard entropy combinations even at zero correlation length. Thus region
and symmetry assumptions matter, beyond requesting more precise eigenvectors.
`scientific-ref:Williamson_Dua_Cheng_spurious_TEE@arxiv_1808_05221v1`

For modular data, [Mignard and Schauenburg, arXiv:1708.02796v2](https://arxiv.org/abs/1708.02796v2),
Lemma 3.1 and Corollary 4.2, provide inequivalent categories sharing modular
data. A verified category fitting the measured invariants is a legitimate
interpretation, but uniqueness needs additional evidence or a restricted
identification claim.
`scientific-ref:Mignard_Schauenburg_modular_data_incomplete@arxiv_1708_02796v2`

The previous audit's MES vacuum ambiguity and momentum-polarization
normalization corrections remain applicable. Coordinate/index bijections
solve physical-region indexing for ordinary tensor-product lattice spaces;
they do not establish the geometric action or adiabatic path required by a
modular estimator. These are method-specific obligations, not a reason to
require a universal subsystem field in every model.

### Intended and alternative TQFTs

Assessment should retain separate claims for every scientifically motivated
target, including alternatives. Another TQFT is a positive result when its
mathematical interpretation is legitimate and the observations affirmatively
support it within stated limits. Rejecting the intended target is not such
positive evidence, and the best match in a finite collection may still be a
bad match.

Use the existing comparison and evidence contracts to record what distinguishes
the survivors, which alternatives were not tested, and what additional
measurement could change the conclusion. An alternative suggested after
seeing data has an exploratory origin. Validate its mathematical target and
use fresh discriminating data where feasible; otherwise retain the limitation.
If observations suggest missing category data, send a proposal to the exact
theory loop instead of treating the numerical fit as category verification.

Cost staging must preserve these outcomes. Early screens may prioritize likely
matches to the intended target, but candidate retention and follow-up policy
must leave room for unexpected phases. Report calibration, false-negative
concerns, selection history, and budget-based deferrals. Target-specific
screening yield is not total TQFT discovery yield. No fixed exploration quota
or universal observable order is selected here.

## A verified external target collection is a sound development input

The proposed development collection addresses the current dependency directly:
the consumer needs suitable verified targets, not evidence that a new producer
can rediscover every target. An explicitly external input can cross the same
mathematical acceptance boundary as an internal proposal without inheriting
the internal proposal's claimed origin or novelty. This use is separate from
source-blind production and external-reproduction benchmarks.

### Existing evidence and its limits

[The public closed-scalar entry point](../../prototype/autotqft/verification/closed_scalar.py)
accepts frozen complete presentation bytes and returns a scoped verification
receipt without solving for unknown coordinates. Its
[input contract](../../prototype/autotqft/verification/scalar_spec.py) covers
complete multiplicity-free scalar `spec@v3` presentations. This supports the
proposed separation within that domain; it is not a generic importer for every
external format or multiplicity profile.

There is concrete cost evidence. The existing
[rank-16 pointed diagnostic](pointed-z4-z4-rank16-resource-diagnostic-2026-09-04.md),
at source revision `529a61b2107d3b3abc77d12d0a03b8beeae0fb99`, reports 25.41
seconds for complete exact verification and 3,994.72 seconds for the initial
generic identity computation. The later
[identity optimization](sp2-rank16-producer-saturation-performance-2026-09-04.md)
changes the identity cost, not that distinction. These are previous measured
results, not fresh timings or a universal bound. They show why verification,
completion, and identity cost should be considered separately.

The inspected [AnyonWiki parser](../../prototype/db_anyonwiki.py) describes
fusion tensors, dimensions, numerical S entries, and proposed twists; it does
not provide full F/R data. The historical
[410-pair audit](anyonwiki-sl2-source-datum-validity-equation-audit-2026-08-18.md)
explicitly establishes source-datum self-consistency, not categorifiability.
Exact checking of those equations is useful and well defined; passing them
does not complete a category.

The retained [A1 bridge decision](../../prototype/external_a1_exact_presentation_bridge_decision.py)
shows another useful route: recognized source parameters can be connected to
known complete constructions with explicit convention and equivalence checks.
Its approved scope is braided-only; it does not by itself supply a ribbon or
UMTC target. The current architecture also records that the old external
source-validity campaign is no longer a live layer. That lifecycle fact is
distinct from a mathematical obstacle and does not justify waiting for a new
category producer.

### Eligibility by supplied information

| Available input | Treatment for the development target collection |
|---|---|
| Complete exact category presentation and checked target structures | Verify/reopen the actual subject and expose the eligible target with its source and conventions |
| Known construction parameters with an applicable complete-data constructor | Materialize or reuse its complete output, verify it, and account for the target's additional profiles; no generic equation search is required |
| Fusion ring, modular data, partial tables, or a category label | Retain as constraints or a source assertion; attach a checked complete construction before using it as a verified category target |
| A supported category lacking one physical interpretation prerequisite | Keep the mathematical result and mark that target request incomplete |
| Unsupported format or verification domain | Record the exact gap and select other suitable known entries for the initial chain |

The initial collection can be small and purpose-selected. It should expose
immutable category evidence, the typed target, useful construction lineage
and seeds, predictions with conventions, unresolved information, and external
origin. Select controls that exercise actual consumer questions, including
inadequate evidence and plausible alternatives, rather than making one
successful toric-code walkthrough define the scope.

This does not require closure of any external database, novel-category search,
global deduplication, or a public database release. Reuse established identity
evidence where available; state unresolved pairwise identities and avoid
distinct-category counting claims where it is absent. A new minimal adapter
or collection view must use public validation boundaries and must not forge
constructor-specific production receipts. Its concrete packaging and first
entries are still to be reviewed.

## Consequences for the next contract increment

The current work remains lattice contract design, with ED implementation owned
by the numerical workstream. Before choosing contract fields, carry forward
these scientific obligations:

1. Select a bounded physical/TQFT profile and available verified targets,
   including externally sourced entries when suitable. State the actual
   input level and any missing structures.
2. Bind each proposal's microscopic Hamiltonian family and construction
   hypothesis independently of the target's expected observations.
3. Map the existing ED consumers and planned observables to the information
   they require, their applicability, cost, achieved-quality checks, and the
   claims they can discriminate.
4. Trace intended-target, alternative-target, and insufficient-data outcomes
   through the same contract and evidence interfaces.
5. Review the smallest concrete contract/profile proposal and authoring
   examples. Keep theory internals independent and defer additional backends.

The accompanying documentation correction fixes the FP-dimension law and
clarifies verified external inputs and alternative-TQFT assessment in the
current owners. It establishes neither a new target collection nor a
qualified automated ED workflow.
