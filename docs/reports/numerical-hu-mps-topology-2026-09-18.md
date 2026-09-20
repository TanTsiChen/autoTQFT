# Actual Hu-model MPS topology qualification

The interacting Hu models now have actual optimized, multiple-candidate MPS
controls for physical-region entropy, finite entropy subtraction and MES.
Previously qualified complete small ED archives supply the state/subspace
references. Independent direct-vector contractions check the actual retained
MPS, including fermionic signs. This closes a measurement-path qualification
gap; it does not complete these models' phase research.

The declared developer controls and ordinary-agent evaluation below are
complete. Numerical kernels and execution behavior are unchanged from the
reviewed receiving baseline `e5383be0`. The developer controls use frozen
source `0288ef154`, and the retained local
evidence root is `WORK/numerical-topology-capability-h38vq6dc`. No new solver,
model-specific production path, controller or agent instruction policy was
introduced. The cycle mistakes below prompted a clarification of the public
`boundary_cycle` field and existing design contract; validation behavior is
unchanged.

## Actual candidates and independent receiving

All calculations use binary64/complex128. The production path is the ordinary
numerical study tool, persistent C job, native TeNPy finite DMRG, original
collection and retained-state measurement. The smaller-bond MPS is reused as
the initial state for refinement. Orthogonality constraints use the existing
native method with retained reference states.

| Physical model and torus | Selected charge ED dimension | Candidate prefix | Maximum energy difference | Candidate-span difference |
| --- | ---: | ---: | ---: | ---: |
| Honeycomb hard-core boson, 4×2, N=4 | 1,820 | 2 | 2.15e-10 | 1.88e-6 |
| Honeycomb spinless fermion, 3×2, N=2 | 66 | 3 | 2.79e-13 | 2.69e-12 |
| Checkerboard hard-core boson, 2×4, N=2 | 120 | 2 | 5.39e-13 | 5.90e-11 |

These are selected-charge statements. The candidate prefix is a development
test selection, not a target GSD supplied to the research agent. In particular,
the fermion prefix contains a nondegenerate lowest level and a degenerate
excited pair. The complete degenerate pair is included in its span comparison.
The boson pair is split on this geometry. Its individual eigenvector distances
are approximately 1.20e-4, larger than its two-dimensional span error. Energy
accuracy, individual-state accuracy and candidate-span accuracy are therefore
reported separately.

No ED reference was recomputed for these controls. The boson receiving also
uses the previously constructed independent QuSpin Hamiltonian and vectors.
The fermion/checkerboard controls reuse complete ED from already qualified
production modules; they are internal composition benchmarks, not fresh
independent-package comparisons.

| Same-state receiving | Boson | Fermion | Checkerboard |
| --- | ---: | ---: | ---: |
| Maximum entropy discrepancy, nats | 8.27e-12 | 6.71e-14 | 2.62e-11 |
| Retained MES attempts checked | 32 | 72 | 48 |
| Maximum candidate/action matrix discrepancy | 1.90e-15 | 5.30e-15 | 1.78e-15 |

The entropy comparisons include non-prefix physical cuts, all seven terms of
a finite Kitaev–Preskill subtraction, and the Rényi-2 objective of every
retained MES attempt, including unsuccessful searches. The fermion reference
explicitly applies occupation-sign permutations before its Schmidt
decomposition. MES receiving uses the original normalized candidate metric
and coefficients; it does not orthogonalize selected minima or replace raw
overlaps by a fitted unitary matrix.

The 72 fermion attempts include 24 repeated starts after correcting a cycle
declaration. They are 72 retained contraction checks, not 72 independent
optimizer trials. Finite-bond changes are represented by coarse/refined
states; there is no region/width scaling claim from these tiny controls.

Detailed results are `qualification/boson-receiving.json`,
`fermion-receiving.json` and `checkerboard-receiving.json` under the evidence
root. Original archives and completed control files are unchanged.

## Physical actions and modular limits

Fermion and checkerboard controls exercise the public candidate-state action
and two-cut overlap paths. Direct graded permutations reproduce their
translation matrices. Translation has the identity action on torus homology;
these measurements are not S or T. Both two-cut analyses leave `S` unset.
The fermion MES search retains multiple finite basis choices rather than
selecting one because it resembles an expected anyon matrix.

The boson action receiving uses the original native MPS directly, avoiding
another copy of its large historical ED context. It checks translation, a
local unitary that fails candidate-span preservation, and raw two-cut overlap.
This is native action qualification; the public source-selection path is
exercised by the other two models. Details are in
`qualification/boson-actions.json`.

The original boson developer MES calls labelled coordinate axes, which did
not correctly declare the cuts' winding directions. Those immutable records
qualify entropy search only. The new action control explicitly uses cycles
`y` and `-x`. The fermion's first public overlap request was correctly refused
because its two declared cycles had intersection −1; its corrected successor
uses intersection +1 and reuses every completed MPS solve. These are control
driver errors, not production eigensolver or contraction failures.

The reused toric controls remain the positive physical S/T reference:
[MPS topology](numerical-mps-topological-measurements-2026-09-16.md) and
[stable capability](numerical-stable-capability-2026-09-17.md).
Distinguish their exact reference-state S/T controls from the actual perturbed
toric MPS episode, which qualifies candidate refinement, finite entropy/MES
and physical rotation. No rectangular Hu example is forced to produce T.
A justified physical action, trustworthy candidate span and geometric/framing
conventions remain prerequisites for a modular interpretation.

The four-model qualification consequently has different scientific scopes:

| Model | Actual solve-to-measurement evidence | Applicable modular evidence |
| --- | --- | --- |
| Toric family | Earlier actual ED and perturbed multi-candidate DMRG, refinement, finite entropy and MES | Exact reference-state S/T; actual optimized states and physical rotation have separate controls |
| Honeycomb hard-core boson | This increment's optimized pair, region entropy, finite KP and two-cut MES | Translation and a span-leaking negative action; no S/T interpretation of the rectangular control |
| Honeycomb fermion | This increment's optimized ground state plus excited doublet, graded entropy and multi-candidate MES | Graded translation and raw two-cut overlap; labels and S/T unresolved |
| Checkerboard hard-core boson | This increment's optimized doublet, region entropy, finite KP and MES, plus ordinary-role ED qualification | Translation and raw two-cut overlap; the Hadamard-like shape is not S |

This table does not claim that every model has a measured S and T, or that an
actual DMRG calculation automatically discovers every degenerate ground state.
General Hamiltonian and measurement interfaces remain shared across models.

## Execution and cost

Nine new C jobs complete and release their reservations. Their total elapsed
job time is 79.01 seconds, with 75.32 sampled CPU-seconds and 24,931,220 bytes
of declared outputs. The largest sampled process-group RSS is 309,444,608
bytes; the largest complete-job planning estimate is 648,951,800 bytes.
Sampled peaks range from 0.477 to 0.620 of their corresponding estimates.
These are observations, not exact continuous memory maxima or guarantees.
Developer setup/receiving and ordinary-agent interaction cost are separate.

Every job receives a four-thread environment before native imports. Small
native blocks can run serially within that allocation. Startup and numerical
progress are reviewed. The first boson job survives a developer logging error
and is collected in a fresh research context without being resubmitted.
Schema, logging and cycle errors remain in their original attempts.

The disk review found repeated historical archive copies. These controls
therefore read existing small ED references in place instead of copying whole
historical studies. No original scientific archive was deleted. This is a
development execution choice, not a new storage service or public admission
rule. `qualification/developer-costs.json` counts each actual job once.

## Ordinary-agent evaluation

Two physical-only follow-ups complete on the new fermion and checkerboard
trials. They expose the original numerical measurements, not the developer
reference energies, desired multiplicity, phase or modular answers. The
scientific role selects additional ED/DMRG, geometry, refinements, measurements
and stopping within its declared allocation. A supported finite conclusion
can be useful without establishing a bulk phase.

The prospective criteria and exact input bindings are retained in
`qualification/role-cohort.json`. Both roles use `gpt-6-astra` with `max`
effort. Provider-quota failures before scientific tools remain failed attempts;
changing the local credential does not change the physical input or model.
The checkerboard role uses source `0288ef154`; the fermion role uses
`b4a6445e`, whose only numerical-code difference is the cycle help text.

### Checkerboard judgment and receiving

The completed role selects three number-sector ED calculations: full 2×4 and
3×4 spectra and a robust sparse 4×4 window. It uses ED overlaps to distinguish
the accurately optimized historical doublet from the coarse MPS, whose true
ground-doublet weight is only 0.466906 despite its small energy excess.
Its weight in the lowest four-state span is 0.996126. This is a consequential
state-quality judgment; a stable energy or imposed candidate count does not
establish the desired manifold.

At the largest size, both initial k=8 solves return only four converged pairs.
The expanded k=16 solve reuses the retained initialization; an independent
start also returns sixteen. The agent retains the partial returns, unresolved
global coverage and conditional q=4 gap range. It does not substitute the
returned exterior spacing for a certified indexed gap. It measures full local
transition algebras and density products, retaining both decreased local
distinguishability and nonmonotone spectral isolation. Fixed-density widths
2, 3 and 4 with the other extent held fixed do not establish a two-dimensional
thermodynamic limit.

The historical finite KP subtraction and approximately Hadamard-shaped
two-cut MES overlap do not force a TQFT answer. The role explicitly declines
more topological measurements whose state and length-scale premises would
dominate their interpretation. It reports a finite four-state research
candidate and competing ordinary explanations, then stops after its three
allocated solves. This case does not independently qualify stopping with
unused resources; earlier accepted roles provide that separate evidence.

Independent receiving reuses the existing QuSpin Hamiltonians and reference
states. All 120 and 2,024 complete small-sector energies agree within
2.14e-14. The 4×4 sixteen-level window agrees within 2.26e-13, with tested
closed-prefix span errors below 1.00e-10. Direct contractions also check 884
density products, twenty prefix/region combinations and three MPS overlap
measurements. Maximum matrix discrepancy is 2.79e-14. All 116 original
numerical files, totalling 91,560,204 bytes, remain unchanged; receiving
launches no solve. Original producer coverage statements are not rewritten
with evaluator-only reference information.

The role takes 1,621.30 seconds including launch, with 648.27 seconds summed
over its three C jobs and 22.31 seconds in recorded tools. The largest sampled
process-group RSS is 2,613,362,688 bytes. The larger-window plan is refused
before launch and replaced by an affordable request. The longest job exceeds
its wall estimate, is reviewed while its native solver advances, and completes
without cancellation. These are complete-cost observations, not a demonstrated
feedback-latency improvement. Results are in
`qualification/checker-role-receiving.json` and
`qualification/checker-role-judgment.json`.

### Fermion judgment and receiving

The role independently selects complete 3×2 and 3×3 number-sector ED, followed
by a robust sparse 4×3 calculation. Direct overlaps identify the historical
three-candidate frame as one accurate ground state and its first excited
doublet. The coarse trial has only 0.211858 ground weight. Thus all three fine
candidates can be accurate eigenstates without constituting a degenerate
ground manifold. Further MPS refinement is unnecessary for that question.

The sparse window expands from sixteen to thirty-two states and resolves a
doublet cut by the smaller window. The role preserves its empirical coverage,
degenerate-prefix rotations and unavailable eigenvalue count. It reports
declining local distinguishability alongside nonmonotone splitting/separation
ratios. Its finite density-correlation findings remain distinct from Bragg
scaling and an inferred correlation length. It identifies the historical KP
union as a wrapped torus row, retains the nonorthogonal MES and alternative
bases, and declines further TEE/S/T inference on those premises. The wider
geometry and method recommendations remain future research questions.

Independent existing QuSpin references reproduce all 66 and 816 complete
small-sector energies within 1.60e-14, and the larger thirty-two-level window
within 1.87e-13. Tested closed-prefix span errors are below 1.11e-9. Direct
graded partial traces, 189 density products and four MPS overlap measurements
agree within 6.89e-15. All 120 original numerical files, totalling 28,034,875
bytes, remain unchanged. Receiving launches no new reference solve. Details
and the scoped judgment review are in `qualification/fermion-role-receiving.json`
and `qualification/fermion-role-judgment.json`.

The complete role takes 954.52 seconds including launch. Its three C jobs
total 193.69 seconds; recorded tool calls total 15.95 seconds. The largest
sampled process-group RSS is 2,059,239,424 bytes. Across both actual roles and
the developer controls, fifteen new numerical jobs complete and are collected.
`qualification/complete-costs.json` keeps role latency, overlapping job/tool
times, developer work and provider failures separate.

These two follow-ups qualify interpretation and allocation on the declared
histories. Neither chooses a new DMRG solve: existing MPS are already adequate
or demonstrably inappropriate for the proposed topological interpretation,
and sector ED is affordable. Earlier accepted actual roles separately qualify
new DMRG, warm refinement, adverse candidates, positive finite extraction and
stopping before all run slots are spent. The combined evidence is a supported
finite research capability, not a cold four-model autonomy trial or a causal
self-improvement result.

## Source and development checks

The two affected public/history modular-measurement tests pass on `b4a6445e`.
The DSH build passes, and the ordinary G0/G1 suite passes in 346.07 seconds
with peak child RSS 2,658,910,208 bytes. Its first attempt stops because the
local independent Julia replay environment was not supplied; that attempt is
preserved, and the complete-environment rerun changes no production source.
The supported numerical algorithms and validators are unchanged. Actual
receiving checks use the clarified source while preserving older producers.

## Delivery boundary

The existing supported ED and finite-MPS tools remain the implementation
baseline. This increment adds actual interacting-model coverage and its
explicit limitations. State, entropy/MES/action and actual-role judgment
qualification are complete at the numerical-owner boundary. The public cycle
help correction is `b4a6445e`; no new numerical algorithm, model-specific
production path, management component or mandatory research instruction is
needed by these results. Full-chain receiving/publication is a separate owner
action; this report does not assert it has occurred. Broader physical transport,
thermodynamic identification and causal learning require their own questions
and qualification, rather than repeating these closed controls at every size.
