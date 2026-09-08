# Early-design preservation audit for realization integration

**Date:** 2026-09-04
**Reviewed integration revision:** `4e4413a88ef1227b220b25fb3a906423c0f0c01e`
**Scope:** original research architecture, realization design history, and
their preservation in the current integration design
**Status:** completed document and scoped scientific-source review;
implementation choices and the proposed dispositions below remain open

## Finding

The integration design preserves the central physical question and several
essential evidence boundaries, but it is an incomplete account of the earlier
research architecture. The rewrite at `09010fe4` removed concrete scientific
uses together with provisional implementation rules. The follow-up at
`4e4413a8` restored some route names without restoring their roles, connections,
or planned outputs. General statements about mechanisms, controls, and feedback
do not preserve those details sufficiently for implementation.

Three different situations require different responses:

- Some useful requirements disappeared from the active realization design.
- Others remain in the core contracts but are not adequately connected to the
  proposed ED work. They should be reused rather than designed again.
- Some older rules were correctly revised or are scientifically unsafe as
  written. Restoring the old document wholesale would restore those problems.

General lattice models remain the development mainline. ED is the initial
numerical component, and toric code is a minimal test example. The whole
research architecture also needs explicit places for complementary models,
constructions, mechanisms, search experiments, and accumulated knowledge.
Preserving those responsibilities does not require implementing them all now.

## Sources and review boundary

The earliest tracked design baseline is from 2026-07-15. The detailed
realization design accumulated further decisions on 2026-07-23 and 2026-07-24.
These are distinct sources; the early ADR summaries alone do not capture the
later realization details.

| Source | Exact revision | Material examined |
|---|---|---|
| Initial design baseline | `b061b0bee0dfe23aff97f748a9a8ed3e050bad09` | README, constitution, roadmap, benchmark strategy; realization-facing portions of architecture, core model, theory/realization contracts, claims/evidence, and knowledge-base governance |
| Realization design before this integration line | `1c208063d47de13728c84819d2e73cc52c46e673` | Complete `docs/design/realization-protocol.md`, Sections 1, 1b, and 2--8; related current-owner differences |
| Historical decisions | As retained at `4e4413a8` | ADRs 0004, 0005, 0007, 0015; the scope and realization provisions of ADRs 0013 and 0019 |
| Integration changes | `18d79cc4`, `09010fe4`, and `4e4413a8` | New scientific-goals draft, its consolidation/rewrite, ADR 0055, and subsequent ED/route clarification; exact diffs against the preceding design |
| Existing numerical review | Reports retained at `4e4413a8` | Earlier lattice-contract audit and corrected contributor-fork execution review; used to distinguish reviewed components from an assembled framework |
| Scientific sources | Versioned papers cited below | Selected checks of unsafe historical statements; no general qualification of a construction family or numerical extractor |

The initial-contract review covered architecture Sections 5.4--5.9, 6.6--6.9,
7--11; claims/evidence Sections 9--13; theory/realization contracts Sections
6--11; core artifact and collection semantics; and knowledge-base Sections
13--17. Their current counterparts were checked where they supply a proposed
integration obligation. This is not a new audit of the category algorithms,
database writers, or contributor implementations.

Historical protocol references below mean the file at `1c208063`, not its
rewritten current contents. They can be reopened without another worktree:

```sh
git show 1c208063:docs/design/realization-protocol.md
git show b061b0b:docs/ARCHITECTURE.md
git show b061b0b:docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md
git diff 1c208063 4e4413a8 -- docs/design/realization-protocol.md
git diff 1c208063 4e4413a8 -- docs/CREDIBILITY_GRADING.md docs/PROJECT_CONSTITUTION.md
```

## Preservation matrix

The status column describes the reviewed revision. A recommendation to retain
a scientific responsibility is not approval of its old algorithm, schema,
quota, or claimed coverage.

| Earlier requirement or use | Source | Status at reviewed revision | Proposed disposition |
|---|---|---|---|
| Coupled category and realization propose/verify loops | Initial README; ADR 0007 Sections 1 and 4 | Preserved | Keep the verified-category-to-model loop as the primary physical question |
| A persistent, queryable research graph rather than one completed calculation | Initial README; architecture Sections 6--9; ADR 0015 | Preserved in core governance, weakly connected to ED completion | Make retained observations, contrary evidence, alternatives, and follow-up questions part of the integration path |
| Per-target realization coverage, obstructions, and named unresolved work | Historical protocol Sections 1 and 1b | Reduced to individual study outcomes | Retain a scoped coverage view; do not require global catalogue completion or claim an exhaustive physical classification |
| Several models per target and several phase claims per model family | Initial architecture Section 6.6; ADR 0005 | Compatible with current prose, insufficiently explicit in the study diagram | Preserve relations with parameter, geometry, and evidence scope; no single target label on a model family |
| Construction applicability and actual output: LW/QD, quadratic/Majorana, WW boundary, and interacting proposals | Historical protocol Section 1; ADR 0019 D6 | Specific capability distinctions mostly removed | Restore a route-capability inventory with input obligations, actual output, guarantees, numerical obligations, and unknowns |
| Center/Witt/Lagrangian-algebra information guiding construction choice | Historical protocol Section 1 | Lost from active integration design | Retain as conditional theory-to-construction information; do not infer a completed scan or physical coverage from modular data alone |
| WW bulk construction and boundary realization as separate results | Historical protocol Section 1b | Generic boundary/standalone distinction survives; the concrete two-part use is absent | Preserve construction-only output and a separate boundary question; a bulk artifact does not certify the boundary phase |
| Coupled-wire compiler supplying anchors and wire-to-isotropy studies | Historical protocol Section 2; `bca9d81c` | Coupled-wire name restored, compiler and study roles omitted | Preserve the bounded construction idea and its intended downstream tests; select a grammar only for a concrete study |
| FQHE parent-model controls and continuum-to-FCI comparison | Historical protocol Sections 1b and 7 | Continuum-model scope restored; control and bridge roles omitted | Retain both independent model studies and cross-construction comparisons; specify any projection and physical correspondence |
| Parton, conformal-block/model-wavefunction, and perturbative-gadget proposals | Historical protocol Sections 1 and 2; ADR 0019 D6 | Mostly replaced by a generic mechanism paragraph | Preserve distinct proposed routes and their unresolved assumptions without treating them as established factories |
| Solvable individual models and opportunistic exact structure as secondary output | Historical protocol Section 1b | Missing | Retain scoped recognizers and possible model discoveries; no universal solvability predicate |
| Effective-theory anchor, prediction/falsifier, comparison, and presentation connections | Historical protocol Section 1b, four coupling ports | Partially preserved as generic guidance and explanation | State the four uses explicitly; numerical acceptance remains independent of expected agreement |
| Several effective theories per model, each with its own validity domain | Historical protocol Section 1b, non-uniqueness discussion | Missing as an explicit requirement | Retain construction, parameter window, and observable class; a failed companion does not dispose of its siblings |
| Measured mechanism-validity maps and per-step failure analysis | Historical protocol Section 1b | Reduced to general feedback | Retain these as scientific outputs, including post-hoc origin and shared-data dependencies |
| Measured comparison of mechanism-guided and direct proposal strategies | Historical protocol Section 1b, lane experiment | General search metrics survive; experiment disappeared | Preserve the research question and suitable comparison arms; quotas and allocation rules remain to be justified |
| Anchor/deformation paths, calibrated cheap screens, family playbooks, and budget-aware search | Historical protocol Section 2 | Partially preserved, mostly without operational purpose | Retain these candidate strategies and full attempt accounting; rank for cost separately from physical acceptance |
| Few-body/small-local-space realizations and independent second realizations | Historical protocol Section 1 | Reduced to generic new-model yield | Preserve these distinct scientific objectives alongside target coverage and new-phase questions |
| Cold-atom/platform priorities and eventual experimental observables | Historical protocol Section 1b; initial roadmap/material extension | Converted to generic optional restrictions | Record the historical priority and keep platform constraints available; current general-lattice priority does not settle a platform flagship |
| Construction lineage and three different meanings of symmetry | ADR 0019 D6; historical protocol introduction | Public target boundary survives; seed lineage is not explicit | Permit immutable construction seeds; distinguish algebraic/affine, categorical, and microscopic symmetries |
| Local-operator profiles, a narrow orbital profile, and typed locality | Historical protocol Section 8 | General physical inputs survive; the reasons for separate profiles are obscured | Retain operator algebra, exact matrix definitions, orbital geometry/flux/filling, statistics, and interaction-range requirements where applicable; do not freeze the historical profile names |
| Target/data request, model assembly, finite instantiation, compilation, and independent conformance | Initial architecture Sections 5.4--5.8; current contracts Section 8 | Already present in current core contracts | Map ED and the reviewed fork into these semantic responsibilities before adding another contract |
| Observable-specific comparison, geometry, convention, and uncertainty requirements | Initial claims/evidence Section 10.3 | Preserved; S/T applicability strengthened in `4e4413a8` | Make these the starting point of the ED information inventory |
| Multiple analyses and covariance from shared raw runs | Current claims/evidence Section 10.4 | Preserved in its owning contract, summarized too broadly in integration | Exercise alternative interpretations and dependent evidence in the reusable path |
| Invalidation, revised-policy coverage, reanalysis, and historical queries | Initial architecture Sections 6.7 and 9; current KB governance Section 10 | Preserved outside the active ED design | Connect retained numerical outputs to these obligations without activating a public database writer |
| Controls covering false positives, ambiguity, abstention, and held-out discovery evaluation | Initial benchmark strategy; historical protocol Sections 6--7 | General principle preserved; broader capability coverage no longer visible | Keep a control-purpose inventory beyond toric code; do not implement every control at the first increment |

## Consequences for the framework

### 1. Restore the scientific capability map before narrowing the ED profile

The original design distinguishes a target, construction input, proposed
physical model, implementation, observation, comparison, and scientific claim.
It also allows independent action/presentation results and several routes to
the same target. A single forward-loop diagram is a useful view of one study,
but cannot serve as the complete architecture.

A sufficient capability map should show, for each proposed route:

- the exact target and additional input structures it consumes;
- the model, construction, presentation, or conditional result it can emit;
- its actual relation to the target, including a transformed output;
- which claims have exact support and which still need physical evidence;
- available numerical methods and the observations they can support; and
- retained failures, unresolved obligations, and useful next questions.

This is a map of scientific responsibilities. It need not be a registry, class
hierarchy, new database, or one schema per box. Coverage is relative to a named
target set and route set, with missing work visible. It does not imply that
every target has a known lattice construction or that all candidates can be
decided at accessible sizes.

### 2. Preserve the specific uses of complementary routes

The wire compiler was proposed as construction infrastructure: generate
controlled starting points, compare wire predictions with model measurements,
and investigate departure from the controlled regime. Merely listing
coupled-wire models loses all three uses. Its algebraic checks, relevance
arguments, and empirical continuation must retain different evidence scopes.

FQHE models had two additional roles: a source of chiral controls and a route
to comparison with lattice FCI candidates. A known parent-state relation does
not substitute for a gap or phase assessment. An orbital-basis computation
must retain its relation to the continuum physical model; orbital and spatial
entanglement requests cannot be identified merely because both use indices.
The proposed narrow orbital profile included geometry, flux, filling, and
pseudopotential coefficients; those information needs should be reviewed when
that route is selected rather than silently treated as lattice site data.
This does not introduce an extra subsystem contract for an ordinary lattice
model whose local factors and spatial indexing are already defined.

The old WW design explicitly retained bulk construction even when boundary
identification was unresolved. That distinction should survive independently
of whether WW is an early implementation choice. Its proposed universal
coverage and finite-slab statements need their own scientific review before
use. They are not inherited from a named construction or restored by this
audit.

Cold-atom restrictions, few-body economization, and platform-native
measurements are separate objectives. Their old priority is useful history,
not a reason to make platform fields mandatory for every lattice study or to
begin material search now. A concrete future platform choice should be made
explicitly rather than disappearing during a general design rewrite.

### 3. Recover mechanism plurality and useful feedback

The historical design went beyond an optional explanation attached to one
model. It specified four interactions: supplying anchors; supplying
predictions and falsifiers for planning; comparing predictions with measured
results; and recording presentation relations. Measurements also return a
validity domain for each proposed construction.

The current principle that mechanisms are optional is compatible with all of
these uses. It should preserve:

- several companions for one model, with construction, window, and observable
  scope identified separately;
- independently checked exact subclaims and explicit approximation errors or
  unverified assumptions;
- exploratory and confirmatory prediction histories, including mechanisms
  proposed after measurements;
- disagreements localized to particular assumptions or steps, with
  implementation and instrument errors considered separately; and
- aggregate performance and validity domains without selecting only the
  constructions or parameter points that worked.

The earlier six bias concerns still deserve coverage: target leakage,
selection of diagnostics, unjustified scaling forms, explanations invented
after a mismatch, mixing predicted and measured properties, and selection bias
in learned proposal preferences. Their old fixed universal measurement battery
is unnecessary. Explicit method domains, comparison rules, selection history,
and independent validation address the corresponding obligations.

### 4. Treat search strategy as an experiment

The earlier mechanism-guided/direct comparison was a scientific question about
proposal efficiency, not a permanent ranking of methods. The same applies to
anchor-and-deform search, few-body simplification, new-family proposals, and
proxy-based navigation. Their outputs should include scoped positive evidence,
useful exclusions, unresolved cases, costs, and unsuccessful attempts.

The proposed fixed funnel ratio, proposal quotas, session layout, and
family-promotion counts are not established requirements. Nor should a poor
tractability estimate refute a model. The useful retained requirement is to
measure search policies under explicit budgets and comparisons, with adequate
exploration and control of adaptive selection. Model equivalence, heuristic
deduplication, and category identity must not be interchanged in yield counts.

### 5. Reuse existing evidence semantics

The repository already contains more than a generic lattice specification.
The next ED requirements table should identify these owners explicitly:

| Calculation or inference responsibility | Existing semantic owner |
|---|---|
| Target interpretation and required exact predictions | [Theory/realization contracts](../THEORY_AND_REALIZATION_CONTRACTS.md), Sections 6--7: `RealizationTargetSpec`, data request/manifest, and hypotheses |
| Proposal-to-model assembly and finite instance | Same document, Section 8: `HamiltonianAssemblySpec`, `HamiltonianInstantiationSpec` |
| Actual implementation and independent checking | [Claims/evidence](../SCIENTIFIC_CLAIMS_AND_EVIDENCE.md), Section 9: compilation, conformance subjects, checking scope, and producing run |
| Numerical execution and achieved quality | Same document, Sections 10--10.2: campaign/run, raw results, reproducibility, convergence, and coverage |
| Observable definition and target comparison | Same document, Section 10.3: `ObservableComparisonSpec`, conventions, estimator, uncertainties, competitors, and abstention |
| Alternative analyses and selection | Same document, Sections 10.4--10.5: `AnalysisFamily`, shared-data dependence, hypothesis scope, and adaptive history |
| Scientific conclusions and later revision | Same document, Sections 10.6--13, and [KB governance](../KNOWLEDGE_BASE_AND_GOVERNANCE.md), Sections 10 and 13--15 |

These are semantic owners, not proof that all named artifacts have executable
schemas or writers. A minimal ED implementation can realize several roles in
one small module while preserving their distinctions. It should not copy the
whole vocabulary into new empty wrappers or create a second authority layer.

The corrected contributor-fork review remains the integration evidence for
existing numerical mechanisms. Align its consumed path with these obligations;
do not treat its source layout as the complete project architecture or restart
its implementation from scratch.

## Older rules that should not be restored

Several changes in ADR 0055 remain appropriate:

| Historical rule | Retained requirement or correction |
|---|---|
| Global theory completion before any realization study | Require the actual study's verified inputs; keep theory development independent |
| A robust region and a mechanism before a proposal can enter | Permit point studies without a mechanism; assess region stability and mechanism adequacy as separate claims |
| Every failed target comparison must identify the actual phase | Preserve an unidentified or inconclusive outcome and its useful follow-up questions |
| One fixed RV ladder for every model, including MPS diagnostics and DMRG | Select methods by domain; ED can supply its own scoped evidence |
| Whole-catalogue classification as compulsory acceptance | Use explicit competitors and retain uncertainty beyond the tested set |
| Two implementations and two sessions for every result | Qualify the consumed method and address the actual common failure modes; repetition alone is not independence |
| All effective-theory content permanently shares one advisory grade | Preserve exact subclaims, conditional arguments, approximation control, and empirical adequacy separately |

### Scope errors in pre-numerics screening

Historical Section 3 places energy-hierarchy checks inside an exact
model-rejection group. A failed small-parameter assumption can invalidate a
particular perturbative argument without invalidating the Hamiltonian or
excluding its phase. The screening result must identify which proposition
failed.

The same section treats a missed antiunitary symmetry as excluding a chiral
target. Microscopic symmetry and spontaneous symmetry breaking must be
separated. Gong, Zhu, and Sheng report numerical evidence for spontaneous
time-reversal breaking in a time-reversal-invariant Heisenberg model; see the
abstract of [arXiv:1312.4519v1](https://arxiv.org/abs/1312.4519v1).
`scientific-ref:Gong_Zhu_Sheng_spontaneous_chiral_spin_liquid@arxiv_1312_4519v1`
This is a reason to retain that competing physical possibility, not an exact
certificate for the present repository. A symmetry-based obstruction must
check its symmetry-preservation and other physical hypotheses.

### Construction coverage is not a modular-data lookup

Historical Section 1 proposes an automatic Lagrangian-algebra scan from
`S/T/N`. Numerical or integer filters are not by themselves a certificate for
the required algebra. DMNO define connected etale and Lagrangian algebras and
derive the center relation under those hypotheses: see Sections 2.4 and 3.1,
Definition 4.6, and Corollary 4.1 of
[arXiv:1009.2117v2](https://arxiv.org/abs/1009.2117v2).
`scientific-ref:DMNO_Lagrangian_algebra_center@arxiv_1009_2117v2`
An implementation needs the appropriate algebraic witness and checks, or a
separately justified decision procedure for its domain. Neither a proposed
scan nor a central-charge label establishes exhaustive route coverage.

### Exact solvability and commuting-projector obstructions differ

Historical Section 1b overextends a commuting-projector restriction into a
statement about exact solvability beyond the Witt-trivial setting. Its own
quadratic-model route already requires keeping these notions distinct.

The attribution also needs correction. Kapustin--Fidkowski's theorem concerns
the vanishing ground-bundle Chern number for local commuting projectors with
on-site `U(1)` symmetry, with a stated torus/range condition; see the theorem
in Section 1 of [arXiv:1810.07756v1](https://arxiv.org/abs/1810.07756v1).
`scientific-ref:Kapustin_Fidkowski_commuting_projector_Hall@arxiv_1810_07756v1`
The thermal Hall/chiral-central-charge argument is in Kapustin--Spodyneiko,
in the commuting-projector discussion immediately before Eq. (74) of
[arXiv:1905.06488v2](https://arxiv.org/abs/1905.06488v2).
`scientific-ref:Kapustin_Spodyneiko_commuting_projector_thermal_Hall@arxiv_1905_06488v2`
These results require their respective hypotheses; neither is a universal
obstruction to an interacting or exactly solvable lattice realization.

Similarly, Chapman--Flammia's Theorem 1 characterizes a specified injective
free-fermion mapping, not exact solvability of arbitrary Hamiltonians. See
Section 3, Eqs. (20)--(25), and the qualifications in Section 1.1 of
[arXiv:2003.05465v2](https://arxiv.org/abs/2003.05465v2).
`scientific-ref:Chapman_Flammia_injective_free_fermion_mapping@arxiv_2003_05465v2`
A failed recognizer leaves other solution mechanisms open. Positive structural
findings can still be useful secondary outputs.

### Modular extraction still needs method-specific review

Historical Section 5's magnitude-only vacuum choice, momentum-polarization
sector-ratio formula, universal MPS-based error envelope, and mandatory
monotone size convergence must not return as defaults. The current
[method review](../design/realization-protocol.md#method-specific-issues-already-identified)
already records the MES and normalization problems with pinned sources.
The newly explicit geometry and S/T applicability requirements should be kept.

Likewise, an integer-rounding threshold only has meaning for a justified error
bound on the derived quantity being rounded. It is not permission to repair
raw modular data toward the target. Derived fusion data and modular-consistency
checks are not independent observations when computed from the same S/T data.

## Proposed next design increment

Before choosing concrete contract fields, complete the capability map using
the preservation matrix above. For each item, state whether it belongs to the
initial lattice ED path, a retained complementary route, a later capability,
or a specifically superseded rule. Keep unresolved scientific applicability
and implementation absence separate.

Then trace a selected scientific question through the existing semantic
owners to an ED consumer inventory: mandatory/conditional information,
producer, derivation, validation, and behavior when unavailable. Include
prospective S/T, response, and entanglement needs without requiring all their
implementations in the first slice. Compare that inventory with the reviewed
fork before proposing additions to the lattice contract.

The first executable slice should exercise a reusable route with the minimal
example and appropriate controls, retaining the actual model, computation,
observations, alternative interpretations, and scoped outcome. A later
algorithm, branch, or platform enters when its own concrete question and
evidence justify it. DMRG remains deferred; no detailed schema, threshold,
route coverage, or platform priority is settled by this audit.
