---
name: testset-comparison-report
description: Prepare, update, or review autoTQFT benchmark/testset reports comparing stored Hamiltonians and physical conditions, primary literature, theoretical predictions, and actual ED/DMRG results and agent trajectories. Use for model-by-model comparison reports, including LaTeX/PDF delivery; not for directing blind numerical research or changing benchmark inputs.
---

# Testset comparison report

Write a direct scientific comparison that a reader can assess without rebuilding
the evidence chain. This is an evaluator/reporting skill, separate from numerical
agent instructions. Report the requested scope; reporting alone does not authorize
new numerical research runs, model edits, testset reclassification, or publication.

## Establish the sources

- Read the actual lattice contract, physical conditions, run inputs, results,
  and original agent assessments/trajectory. A model label or catalogue summary
  is not a substitute. Distinguish the current stored input from earlier inputs
  that produced retained results; do not silently attach old results to a new model.
- Consult the [benchmark catalogue](../../../harness/benchmarks/numerical/README.md)
  for membership and reference leads, then check the primary papers themselves.
  Record title, authors, year, DOI/arXiv link, inspected version, and equation,
  figure, table, or page locating each comparison. Distinguish a primary model
  paper from supplementary definitions or observable-specific references.
- Associate every paper result with its actual Hamiltonian, parameter point,
  geometry, method, and observable. A paper can study several models or regimes;
  results from those regimes cannot be combined into one reproduction claim.
  Mark unavailable source text as unverified and values absent from checked text
  as not reported. Do not infer missing numbers from abstracts or theory.
- Keep lightweight source pointers for inputs, measurements, assessments, and
  relevant trajectory events. Reuse retained records; preparing a report does
  not need copies of wavefunctions, MPS archives, environments, or run trees.

## Report order and overview

Organize the report by the requested testsets. Preserve their agreed membership.
Within each set, group related articles and physical model families when requested.
Use current identifiers consistently; if renumbering is requested, use the agreed
set-prefixed scheme (101, 102; 201, 202; etc.) and keep an old-to-new index without
rewriting historical records. Use A/B suffixes for agreed parameter variants;
each variant needs its own inputs and results, including an explicit unrun status.

Begin with a summary table containing one row per model/parameter variant:

| ID / model | Articles and roles, with links | Same model/settings? | Reference: expected topological order | Reference: corresponding category | Ground-space dimension and gap | Topological data and agreement | Agent: intrinsic order |
| --- | --- | --- | --- | --- | --- | --- | --- |

Fill both reference columns for every model/parameter variant, including unrun
cases. Name the literature/theoretical phase and the corresponding anyon category
with its standard notation, citing the source for that parameter regime. Preserve
relevant chirality and bosonic/fermionic conventions; do not assign a category
from ground-state degeneracy alone. If symmetry breaking coexists with intrinsic
order, distinguish the broken-symmetry branches from the category within a branch;
identify conjugate chiral alternatives when applicable. For conventional controls,
state that no intrinsic order is expected. Mark unresolved or nonunique category
assignments explicitly. These are reference expectations, not conclusions already
established by our calculations; keep the original agent's judgment separate.

Make each row's model ID/name a clickable internal link to that model's detailed
section. Give every parameter variant, including A/B, a distinct destination.
In LaTeX/PDF use `hyperref` with per-model labels; printed page numbers may
supplement the links. Explain the navigation in a short table reading note.

Keep full matrices out of this table. Include the observed degeneracy or candidate
dimension and whether a finite gap is supported, unresolved, or unmeasured, with
the relevant geometry. Summarize agreement separately for available S, T, and
entropy evidence. Use exactly `true`, `false`, or `undetermined` for the original
agent's intrinsic-order judgment, with its finite-size scope. If unrun or no
judgment was made, use `undetermined` and explicitly say so; do not invent an
agent verdict. A short note can identify disagreement between retained studies.
Use a readable multipage/landscape table rather than shrinking it beyond legibility.

Keep consequential method/scope differences visible in this overview, not only
in an appendix. A completed report, a completed finite inquiry and sufficient
evidence for the release objective are separate conclusions.

For first-release assessment, follow the
[agreed measurement scope](../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).
ES measurement, level counting and ES-based identification are outside its
standard measurements and acceptance. Report literature or retained ES as
supplementary evidence with its limits; missing ES is not a release failure
or a request to add an ES counting/selection campaign. Preserve any remaining
identification gap in the agreed standard data.

## Each model: paired comparisons

Open with a short description of what the cited paper studies, what evidence it
computes, what it claims, and the expected topological order and category listed
in the overview, with their source and any interpretation needed to relate them.
Label that expectation as the report's reference, not an answer supplied to the
agent.

Use paired current-versus-paper entries throughout. With several papers, label
their results explicitly rather than merging them into a generic literature
column. Put a material mismatch beside the affected comparison, not only in a
closing paragraph. Avoid a redundant standalone "comparison conditions and
differences" section.

Choose the paired observation by its physical subject and method, not by the
smallest error or the original report's preferred representative. If a matching
route is available only in an appendix, bring it into the paired comparison and
retain the original representative with its different meaning. When no matched
observation exists, say what is absent or different; an alternative finite method
may still provide useful identification evidence. Exact paper size or precision
is not a universal requirement.

### Hamiltonian, physical conditions, and geometry

Treat these as one comparison item, with current and literature columns:

| Item | Current stored model | Paper model, with exact locator |
| --- | --- | --- |
| Hamiltonian, couplings, physical conditions, geometry | Explicit H and actual settings | Explicit H and actual settings |

Write both Hamiltonians as equations, including the terms actually present.
An equation number alone is insufficient: reproduce the mathematical expression
and cite its equation number and PDF page; for an inline formula, cite its page
and identifying paragraph. Give numerical coupling constants, signs and phases,
local Hilbert space/cutoff, filling, physical sector restrictions, and any band
projection. Define the filling denominator; distinguish a fixed-filling physical
problem from an algorithm's symmetry block.

Describe geometry at the physical level: lattice, torus/cylinder/disk, and which
directions have PBC/OBC. Include material boundary terms. Keep unit-cell coordinate
tables and site-order details in an appendix only when needed to check a convention.
Do not list simulated sizes here; they belong in the ED/DMRG comparison below.

Immediately below this item, assess whether this is the same Hamiltonian and
parameter point as the paper. Separate a common model family, a different coupling
point, an equivalent convention, and an actual mismatch. Check operator/spin
normalization and coupling-sign conventions against the realized input or native
implementation when necessary; do not guess equivalence from names. State the
mapping if claiming gauge equivalence. Similar topological data do not establish
Hamiltonian identity. A project control without a primary paper should say so.

### ED and DMRG calculations

Keep ED and DMRG in separate comparisons. List the sizes actually computed,
not planned sizes. Explain site counting, for example
`2 x 4 x 4 = 32 physical sites`, and give particle number where applicable.
Distinguish unit cells, magnetic cells, physical sites, and projected orbitals;
describe tilted tori sufficiently to compare them. Pair each current size/geometry
with the paper's size/geometry, explicitly marking unmatched sizes.

- ED: physical sector, computational symmetry sectors, requested/returned state
  counts and selected low-energy dimension; report solver precision when it
  matters to the result. Do not invent a bond dimension for ED.
- DMRG: finite DMRG versus iDMRG, geometry, bond dimensions, truncation settings,
  and requested/actual sweeps when available. Preserve the paper's bond-count
  convention: SU(2) multiplets and U(1) states are not interchangeable. Identify
  which observable came from which method, even within the same paper.

### Numerical observables and theoretical comparison

For each observable, put the actual current number or matrix directly beside the
paper's value and, where useful, the theoretical value. Give the analytic or
published expression **and its evaluated numerical value**. If a paper does not
report an observable, say so; a comparison with theory is not reproduction of a
paper measurement. Preserve uncertainties and meaningful digits; identify any
values read approximately from a plot and cite the figure.

- **Low-energy space, energy, and gap:** show the current and reference values
  of q, ground energy, and gap directly, with energy units and total/per-site
  normalization. Distinguish internal splitting
  `W_q = E_(q-1) - E_0` from the exterior gap `Delta_q = E_q - E_(q-1)`.
  Identify candidate versus established low-energy spaces and finite-size trends.
  A theoretical energy evaluated at the current size is an analytic comparison,
  not a paper's numerical result. Compare geometry/genus-dependent degeneracies
  under this item, with the actual boundary Hamiltonians; do not invent a vague
  "boundary response" category or infer order from degeneracy alone.
- **MES and entropies:** state the candidate space, cuts, and entropy objective
  (for example Renyi-2 versus von Neumann), together with the search domain:
  the full candidate span or an explicitly constrained subspace. Evaluating
  von Neumann entropy at a fixed Renyi-2 state is not von Neumann minimization.
  An orthogonal starting vector does not impose orthogonality during search;
  changing the cut as well as the entropy objective does not isolate an
  entropy-order effect. Keep disk subtraction TEE, cylinder
  width/intercept fits, entropy maxima-minus-minima over superpositions, and
  differences between distinct MES separate. Specify region/topology, subtraction
  or fitting definition, and log base when comparing numbers. `log(D)` inferred
  from S is not an independently measured TEE. TEE is supporting/cross-check
  evidence, not a mandatory success gate imposed by this report.
- **S and T:** print the full extracted matrices, the paper matrices if supplied,
  and the analytic and numerical theoretical matrices. Report the actual route,
  geometry/cycles and basis conventions needed to interpret them. Preserve raw
  values; show any justified basis permutation, rephasing or orientation change
  separately, not an unexplained matrix fitted to the target. Distinguish raw
  overlaps/actions from interpreted modular data, relative spins from a full T,
  and a missing common framing phase from missing relative information. Record
  two-cut versus three-cut extraction, spatial symmetry actions and transport
  routes separately. A unitarity defect alone is neither a distance to the
  paper's matrix nor validation of its physical interpretation. Record
  whether the paper actually extracted T and by which method. "Not reported,"
  "not measured," "tested route inapplicable," and "numerically unresolved"
  are different findings; absence of T does not refute intrinsic order.

Retain requested historical results as well as current results, with run/source
identifiers; use an appendix for repeated tables or full additional matrices.
Do not silently select only successful runs. State limitations that change the
comparison, not generic warnings or unrelated implementation details. Do not add
new numerical tolerances, correctness gates, or demands for more computation.

### Agent trajectory and conclusions

Summarize each actual study chronologically: size/geometry, ED or DMRG, chosen
parameters, returned evidence, measurements, and the agent's next-step or stopping
decision and recorded reason. A compact table works well:

| Step / source | Calculation and parameters | Observed result | Agent decision and reason |
| --- | --- | --- | --- |

Distinguish autonomous research, developer-directed focused tests, and resumed
measurement of supplied states. Do not splice separate studies into one
from-Hamiltonian autonomous run or infer reasoning absent from the trajectory.
Mention consequential failures, interventions, and unresolved work.

Keep two scientific conclusions distinct: evidence supporting/rejecting intrinsic
topological order, and finer identification/compatibility with a category/TQFT.
Attribute each statement to the original numerical agent, the paper, or the report
author's comparison. A blind agent may apply general physics knowledge; inspect
its actual inputs before claiming target blindness. Never rewrite its judgment
because the evaluator knows the answer, and never insert this report or expected
answers into a blind research task. Unknown type or unavailable modular data need
not negate supported intrinsic order; S/T agreement alone need not uniquely
identify every category.

Separate an observed limitation from a proposed cause. Partial solver return
does not by itself show that the returned states are the wrong lowest states;
small residuals alone do not establish manifold coverage. Finite-size or geometry
differences do not by themselves explain a mismatch. Broken lattice symmetry
can coexist with intrinsic topological order. Keep unmeasured observables and
questions outside the actual study scope distinct from adverse measurements.
Propose follow-up evidence for the unresolved uncertainty without turning a
paper's successful recipe into a model-specific implementation or default policy.

## Check and deliver

Check source-to-row associations, paper locators, parameter variants, site counts,
reference phase/category assignments, units, matrix entries, and the provenance
of every agent conclusion. A newly prepared input is not a completed E2E result.
Treat source conflicts explicitly rather than silently repairing the underlying
scientific records.

For a full testset report, deliver editable LaTeX and a compiled PDF unless the
user requests another format. Use the requested language(s); keep bilingual
versions numerically identical. Compile with an available TeX toolchain, fix
missing glyphs/unresolved references/overflow, and visually inspect the overview,
long comparison tables, and matrices. Use readable equations and paired values;
the reader should not have to compute the comparison.

Verify the internal links in the compiled PDF, including each parameter variant,
and check that the matrices displayed in the paired comparison have the stated
source and method. Do not infer successful PDF navigation from LaTeX labels alone.

Retain the report sources and small data needed to regenerate it; clean only your
own temporary build/preview files. Keep private configuration, credentials,
account names, and machine paths out of shared artifacts. Follow the repository's
[documentation](../../../docs/DOCUMENTATION.md) and
[privacy](../../../docs/PRIVACY_AND_INFORMATION_POLICY.md) policies. Keep report
delivery separate from benchmark-input changes and numerical implementation PRs.
