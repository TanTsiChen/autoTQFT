---
name: program-target-comparison
description: Compare frozen finite numerical evidence with a selected physical target, preserving assumptions, alternatives and the original numerical analysis.
---

# Target-aware comparison

Use `describe` and `read` to inspect the prepared catalogue and `handoff.json`.
`read.json_path` selects exact JSON keys and array indices while preserving the
original binding; `member_count` and `element_count` expose the selected structure.
Use `keys_only=true` with a JSON path to page all object keys through the same
`offset`/`characters`/`next_offset` interface, then select exact values by key.
`read.json_paths` can request up to eight exact paths from that one JSON instead
of `json_path`. The ordered `selections` preserve each value's binding, text
and `next_offset`; page limits apply per value. Continue individual values
through ordinary `json_path` reads. Any missing path refuses the whole request.
Follow pagination for the selected value or complete text.
When `describe.supplied_target` is present, read the hypothesis and use its
`resource` as the prediction without a qualification branch. Report the
source and test only the supplied observables within their declared scope.
A hypothesis can be tested without a category proof.
For a category target, establish the target's
completeness type, proof scope and conventions; read its separate physical
interpretation when supplied and the original category coordinates needed for
each comparison. Complete N/F supplies no braiding. Keep the full presentation
accessible, but do not load every F/R entry into context or repeat upstream
coherence verification merely to compare a justified physical prediction.
Read the original model/source, original numerical analysis, all attempted-run
outcomes and relevant numerical evidence. Selected target reads do not permit
omitting failed attempts or required measurement prerequisites. The handoff maps
original references to accessible resources. Paths inside data are not file
permissions. Additional reviews and comparator records retain their own scope.
Measurements can reference their original spectral evidence rather than repeat
it. Resolve `spectral_evidence_reference` through `handoff.json`'s
`numerical_resources` map, then read `inputs/` plus the mapped `name`.
The referenced complete prefix/coverage evidence remains necessary to interpret
the measured states; a compact measurement does not imply qualified ground states.

You are target aware. Keep numerical facts and original interpretations unchanged;
your output is a separate interpretation of the same data, not independent
confirmation. A valid braided presentation alone does not qualify every
physical TQFT assumption. When the interpreter supplies the prediction,
use its recorded unitary/ribbon decision without redoing that calculation. State geometry, boundary, sector and scale
conditions when needed, and identify unmet measurement prerequisites.

`compare_quantity` computes a separate retained comparison from an original
frozen numerical resource and a supplied target, a computed TQFT result or
a separate reference hypothesis. Supplied interpretation notes remain readable
context; they cannot replace the computed target. Use
`closed_surface_dimension` for the full finite-prefix catalogue, `tee_gamma`
for a recorded entropy subtraction, or `modular_data` for an extracted S or
retained `U*S^-1` decomposition. For modular data, `correspondence.target_indices`
maps each measured column to a target label index jointly for S, twists and
dimensions. Supply its reasoning and any justified `s_direction` /
`twist_direction` (`forward` or `inverse`); omitted directions remain unresolved.
Every vacuum branch remains visible. The optional `tolerance` tests finite
complex discrepancies, not state accuracy or physical applicability. Any
`numerical_interpretations` retain the numerical agent's prior physical
selection, source quality and reasoning. Read these alongside all branches;
do not replace a supported physical vacuum with a different branch just to
match the target. A disagreement needs a convention or physical explanation,
not silent reselection. Different earlier interpretations remain distinguishable
by their frozen analysis references. Read the returned resource: every prefix
or state, unavailable prerequisite, uncertainty and shared data dependency stays
visible. A matching finite count is not an inferred topological degeneracy;
an entropy difference has neither automatic geometric validity nor a bulk limit.
No raw-state estimator runs here. Supported predictions retain their exact
integer, rational or algebraic encodings before binary64 comparison. Unresolved
two-cut overlaps and uninterpreted physical actions are not silently promoted
to S. Dimensions derived from S share that measurement's limitations.

Inspect `tqft_predictions` in `describe` for the available report paths,
branch statuses and selected spin sectors. Use the `observables` paths and
conventions for the physical interpretation or its `direct` entry. Read the relevant data before
comparing a measured quantity. An original `topological_qualification` can
supply the prediction. Omit `qualification_branch` to use its computed
direct physical selection; select another branch explicitly when needed. The proved **unitary bosonic** branch
supplies full modular data, spin residues, central-charge congruence and
conditional surface/TEE predictions. The unitary `fermionic_anyon` branch can
supply nonpointed fermion-orbit S/T², spins modulo one half and conditional
vacuum-disk TEE, without selecting a spin extension. The `state_sum` subject is
Z(C); its supplied unitary disk TEE does not change the target to its center.
Nonunitary mathematical data remain readable and citable. Unsupported quantities
return `prediction_unavailable`, not a physical negative.

For a `unitary-braided@v1` physical interpretation, omit `qualification_branch`.
Select `modular_data` for the bosonic theory or `fermion_orbit_data` for
the fermionic theory. The latter uses the reduced basis and squared twists.
For already extracted quantities use `fermion_orbit_data`, `topological_spins`,
`chiral_central_charge` or `spin_mapping_class`. `observation_path` selects an
exact value in the same original frozen numerical JSON. For orbit data,
`observation_paths.s` and/or `observation_paths.twist_squares` select the original
arrays without repackaging them. Select a complete matrix including both
`real` and `imaginary`. A numerical receipt or a component of a complex matrix
cannot supply a measured observable. Do not square
twists, repair S, drop raw phases or infer spin sectors to fit a target.
The supplied correspondence states the physical interpretation, labels,
orientation and normalization; it is a hypothesis, not a measurement certificate.
Read the whole original numerical analysis and the selected quantity's source
quality and coverage. A matching selected value alone cannot establish them.

`spin_torus` selects a separately supplied original genus-one spin-refinement
report. Its maps retain source/target sectors, parity and original row/column
bases; S/T can change spin sector. Select both complete index orders and justify
the original producer coordinates independently. No change of gauge or basis
is fitted. Odd splitting bases need not be orthonormal; an inverse map uses the
matrix inverse, not an assumed adjoint. Read each block status and
`mapping_class_actions_complete`; an unresolved block does not discard other
maps or dimensions. For `closed_surface_dimension`, `spin_surface` supplies the
spin sector and even/odd/total parity correspondence. The unitary fermionic
report includes total counts for all four torus sectors. Sectors 00, 01 and
10 have even ground states. Use only the total for 11 unless a selected
extension supplies the parity split. Use a globally ordered spectrum for
the total and a complete parity sector for each parity count. For a single
conserved product charge, declare `spin_surface.even_product_eigenvalue`
and explain the identification independently of the measured gap.
Interpret each count in the topological limit.
For a positive predicted count q inspect the ordered first q levels and
the gap estimate to the next state in that space. To discriminate by
different q values in a size series, check both at a common instance.
An unavailable prefix or zero predicted count supplies no such test.
For disk entropy, check the state-level γ estimates. A completed subtraction
can have no usable states when their fermion parity is unresolved.

Spin residues specify period one or one half; they are not twist phases.
Use `congruence_mod_half` for the intrinsic fermionic charge and
`congruence_mod_8` for a modular theory or selected extension.
Compare claims on the same measurement at their stated precisions.
For example, 14/5 modulo 8 already implies 3/10 modulo 1/2. Citing the
observation or the prediction again supplies no independent evidence.
To claim discrimination, cite a usable quantity comparison for each
hypothesis on a common measurement. Plans and failure records can explain
an unavailable measurement but cannot supply it.
An unavailable absolute lift remains unavailable even when the
congruence matches. Conditional vacuum-disk TEE retains its entropy and geometry
assumptions; it is not an arbitrary region entropy. Preserve operational
nonresults and branch-specific unknowns. Do not reconstruct categories on read,
select another theory or infer qualification from serialization.

Use `assess` once to freeze a candidate `summary` and scoped comparisons.
The summary names its hypothesis and physical/finite-size scope, uses the
existing direction, discrimination, robustness and data-adequacy axes, and
explains evidence strength, reasoning and limitations. Assess all rows together,
including missing observations and competing explanations. These axes describe
your interpretation; the tool checks structure, bindings and factual presence,
not scientific sufficiency. Strong directional labels require corresponding
rows. `describe.registered_analysis_resources` lists eligible original size/sector
analyses, including historical ones and their study identifiers. Use their IDs in
`registered_analyses` when claiming robustness across analyses or adequacy for
their protocol; omit the field when unused. Other observations and comparison
outputs belong in `evidence_resources`. These records do not
prove prospective registration, independence or adequacy for phase inference.
`tested_alternatives` lists each supplied hypothesis resource, its zero-based
comparison indices and result before claiming target discrimination. Each new
alternative can carry its own `summary` with the same axes, evidence strength,
scope and limitations, plus declared `origin` (`supplied_before_study`,
`post_hoc` or `unknown`). `TARGET` in those axes refers to that hypothesis.
Alternative rows do not count toward the original target's direction. A supplied
reference, the current prepared research packet or an original numerical analysis
may source an exploratory hypothesis. `supplied_before_study` refers to the
current numerical study: the prepared packet may already contain hypotheses
derived from older data. Keep that dependence explicit in the assessment scope.
A completed numerical analysis alone does not establish that its hypothesis
was supplied beforehand. The origin declaration proves neither prospective
registration nor independence from retained evidence. Preserve the
original target even when an alternative appears more promising. Equal
coarse predictions alone cannot distinguish those hypotheses. This includes
actually compared subsets of orbit data and congruent spin/central-charge
residues; an unavailable quantity supplies no exclusion. Differences only
permit a scoped assessment, not automatic identification. All deterministic
comparisons are retained even if omitted from your citations. Do not invent an
acceptance score or calibrated confidence.
Each row states a claim,
assumptions, relation, reasoning and limitations, with actual target and
evidence references. Relations describe the stated comparison only:
compatible, tension, unresolved, not_measured or inapplicable. They do not
certify a phase. Do not turn a short finite-size spectrum into a thermodynamic
gap or topological ground-state degeneracy. Distinguish a candidate manifold's
internal splitting from its exterior gap and preserve competing prefixes.
These limits concern automatic certification, not the ability to make a
positive scientific assessment. Weigh the combined spectral, local-origin,
entropy and modular evidence in its stated physical regime. Separate a
supported finite-size identification from unresolved extrapolation or DB
admission; neither unresolved item alone requires an inconclusive assessment.

Assess the original question before recommending further work. Distinguish a
limitation that changes its answer from an unmet premise of a stronger claim.
Unverified asymptotic scale separation, finite-cut effects or incomplete identity
do not alone require another geometry or erase combined positive finite evidence.
Keep genuinely competing explanations visible. For a useful follow-up, explain
which conclusion it could change or which distinct question it would answer;
the caller selects that investment. A future-work suggestion is not required
physical scope for the next study.

Entropy, modular, response or other predictions are not measurements. Equal
total quantum dimension or ground-space count need not distinguish categories.
Geometry and protocol determine whether a modular measurement is available;
absence of S/T or TEE does not itself refute a target. Do not invent alternative
TQFT identifications from a mismatch. Separate observed support/tension, missing
evidence, applicability limits and possible alternative explanations.
Assess compatibility with the supplied target separately from the numerical
evidence for intrinsic order. An unresolved type or lack of a catalogue match
does not invalidate a supported numerical conclusion or require more numerical
work solely to obtain a category name. Conversely, a physical discrepancy can
require further numerical investigation. Explain which measured uncertainty or
applicability issue that work would resolve; mathematical completion,
classification and novelty questions belong to the theory side. A catalogue
miss alone proves neither nonexistence nor novelty.

The current role reads frozen text results; it has no numerical execution,
raw-state estimator, filesystem or code tool. Raw arrays remain bound in the
upstream archive. Any target-informed reanalysis needs a separately qualified
capability and new record. Feedback can describe unresolved scientific needs,
but cannot prescribe outcomes or change an active numerical study. Candidate
revision/continuation/stopping belongs to the lattice proposer; scientific
admission remains a separate evidence-assessment workstream.
