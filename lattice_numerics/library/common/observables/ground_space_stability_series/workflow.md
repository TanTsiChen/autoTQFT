# Ground-Space Stability Series Workflow

## Purpose

Assemble a multi-size ground-space claim from measured spectra and quantum
numbers while retaining competing dimensions, commensurability patterns, and
operational uncertainty.

## Applicability

All sizes are members of one `ed-size-campaign-v1` and are compared only
within declared shape and commensurability families. At least one excluded
state is required for every candidate dimension used as positive evidence.

## Required artifacts

The campaign artifact, each selected `low-energy-spectrum-v1`, its
`ground-space-v1` and `symmetry-fingerprint-v1`, and the corresponding
`finite-size-scaling-v1`.

## Produced artifacts

One `ground-space-series-v1` containing size points, all plausible dimensions,
the selected dimension when justified, per-size metrics, explicit sector
maps, structured commensurability analysis, dimension consistency, scaling
parent, outcome, and evidence grade.

## Algorithm stages

For every size and every allowed `q` below the computed spectrum boundary,
compute

\[
\delta_q=E_{q-1}-E_0,\qquad
g_q=E_q-E_{q-1},\qquad
G_q=E_q-E_0.
\]

With conservative energy errors `u_i`, also compute

\[
\delta_q^{\rm upper}=(E_{q-1}+u_{q-1})-(E_0-u_0),
\]

\[
g_q^{\rm lower}=(E_q-u_q)-(E_{q-1}+u_{q-1}),
\qquad
r_q^{\rm upper}=\delta_q^{\rm upper}/g_q^{\rm lower}
\]

only when the lower gap is positive. Scan all admissible `q`; retain every
candidate compatible with uncertainty. A candidate at the computed spectrum
boundary triggers state-count extension or remains `UNRESOLVED` at an
operational stop.

Compare measured charge, translation eigenvalues, physical momentum,
point-group labels, and verified integrals. Cross-size mappings are limited to
recorded reciprocal-basis changes, exact point-group actions, boundary
conventions, derived affine shifts, reviewed commensurability rules, or
verified anyon-permuting translations. A visually plausible momentum shift is
not evidence.

If dimensions or sectors vary periodically, record the tested modular
variables, selected period, supporting size IDs, competing periods, and a
derivation. `VALIDATED_COMMENSURABILITY_PATTERN` requires at least four
supporting sizes; smaller samples remain `PARTIAL` or `UNRESOLVED`.

## Numerical controls

The candidate screening policy, uncertainty aggregation, relative spacing
test, maximum requested states as an operational stop, commensurability-period
search controls, and mapping residual tolerance are versioned. No threshold is
presented as a universal theorem.

## Validation gates

Per-size formulas recompute exactly within declared tolerance; `q` is below
the available state count; sector coverage is complete for positive evidence;
size and artifact identifiers resolve; affine mappings carry derivations and
residuals; commensurability support IDs resolve; and strong, moderate, and weak
grades meet their minimum four, three, and two comparable-size evidence
counts.

## Ambiguity and failure semantics

Several plausible dimensions yield `AMBIGUOUS`. Missing excluded-state
evidence, incomplete sectors, unresolved affine shifts, incompatible shape
families, or resource stops yield `INCONCLUSIVE`. A unique ground state at one
finite size does not by itself establish absence of topological order.

## Resource model

Assembly is compact. Extending a spectrum or reconstructing a missing quantum
number belongs to its ED or DMRG parent run and receives a fresh feasibility
decision.

## Benchmark hook

Only after sealing may a comparator inspect expected degeneracy or momentum
patterns. It cannot select `q`, admit a momentum shift, or define a
commensurability class.

## Composition examples

The global ED diagnosis workflow feeds this series to local-order diagnostics,
Modular route selection, and the final evidence synthesizer.

## Scientific source binding

Watanabe, Cheng, and Fuji, arXiv:2211.00299v3, abstract and Sections IV-VI,
provide a model family in which topological phases can have size-dependent and
occasionally unique torus ground states because translation permutes anyon
species. This source fixes the no-go boundary used here: finite-size uniqueness
is not a general theorem excluding topological order. It does not authorize an
anyon-permutation mapping for another model without a reviewed derivation.

## Implementation status

The workflow and assembler capability remain `specification_only`.
