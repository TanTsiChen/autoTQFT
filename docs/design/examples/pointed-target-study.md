# Verified targets, a lattice candidate and a staged request

Generated development example. The logical sections reuse the existing target and realization contracts; they are not released schemas or admission records.

This study view presents three separate inputs together: category/TQFT targets and predictions, a physical lattice model, and numerical requests. The model file remains usable without either target or measurement data; the combined study is not a lattice contract.

## Category inputs

The complete N/F/R, source parameters, origins and exact evidence references are retained in `pointed-target-proposal-input.json`. Unit coordinates follow the explicitly stated source convention.

| Target | Origin | Twists | c mod 8 | Lagrangian subgroups | Z(Vec(Z2)) relation |
|---|---|---|---|---|---|
| toric_code | deterministic_enumerator | `[1, 1, 1, -1]` | 0 | `[['0', 'e1'], ['0', 'e2']]` | complete N/F/R match in stated gauge |
| three_fermion | untrusted_worker | `[1, -1, -1, -1]` | 4 | `[]` | does not produce this target |

### toric_code

Labels: `['0', 'e1', 'e2', 'e12']`; coordinates: `[[0, 0], [1, 0], [0, 1], [1, 1]]`.
Fusion table: `[['0', 'e1', 'e2', 'e12'], ['e1', '0', 'e12', 'e2'], ['e2', 'e12', '0', 'e1'], ['e12', 'e2', 'e1', '0']]`.
All admissible F values are 1. Complete R table: `[[1, 1, 1, 1], [1, 1, 1, 1], [1, -1, 1, -1], [1, -1, 1, -1]]`.

Normalized S in that label order:

| Row / column | 0 | e1 | e2 | e12 |
|---|---|---|---|---|
| 0 | 1/2 | 1/2 | 1/2 | 1/2 |
| e1 | 1/2 | 1/2 | -1/2 | -1/2 |
| e2 | 1/2 | -1/2 | 1/2 | -1/2 |
| e12 | 1/2 | -1/2 | -1/2 | 1/2 |

The retained verifier receipt covers braided N/F/R. This example additionally checks the stated positive pointed ribbon convention, balancing, nondegeneracy and projective modular relations.

Requested but missing:

- `absolute_chiral_central_charge_and_invertible_response`: REQUEST_NOT_RUN. No complete physical-TQFT or invertible-stacking identification.
- `registered_target_interpretation_and_admission`: REQUEST_NOT_RUN. This is an exploratory interface example, not production admission.
- `numerical_topological_observations`: REQUEST_NOT_RUN. Predictions and construction guidance supply no measured lattice evidence.

### three_fermion

Labels: `['0', 'e1', 'e2', 'e12']`; coordinates: `[[0, 0], [1, 0], [0, 1], [1, 1]]`.
Fusion table: `[['0', 'e1', 'e2', 'e12'], ['e1', '0', 'e12', 'e2'], ['e2', 'e12', '0', 'e1'], ['e12', 'e2', 'e1', '0']]`.
All admissible F values are 1. Complete R table: `[[1, 1, 1, 1], [1, -1, 1, -1], [1, -1, -1, 1], [1, 1, -1, -1]]`.

Normalized S in that label order:

| Row / column | 0 | e1 | e2 | e12 |
|---|---|---|---|---|
| 0 | 1/2 | 1/2 | 1/2 | 1/2 |
| e1 | 1/2 | 1/2 | -1/2 | -1/2 |
| e2 | 1/2 | -1/2 | 1/2 | -1/2 |
| e12 | 1/2 | -1/2 | -1/2 | 1/2 |

The retained verifier receipt covers braided N/F/R. This example additionally checks the stated positive pointed ribbon convention, balancing, nondegeneracy and projective modular relations.

Requested but missing:

- `absolute_chiral_central_charge_and_invertible_response`: REQUEST_NOT_RUN. No complete physical-TQFT or invertible-stacking identification.
- `registered_target_interpretation_and_admission`: REQUEST_NOT_RUN. This is an exploratory interface example, not production admission.
- `numerical_topological_observations`: REQUEST_NOT_RUN. Predictions and construction guidance supply no measured lattice evidence.

## Topological entanglement entropy prediction

For the stated unitary modular interpretation, D = sqrt(sum_a d_a^2) and gamma = ln(D). The exact `gamma_nats` record encodes the logarithm by its base and argument, independently of the Hamiltonian scalar grammar.

- `toric_code`: D = 2; gamma = ln(2) nats.
- `three_fermion`: D = 2; gamma = ln(2) nats.

The positive gamma enters disk entropy as S(A) = alpha*boundary_length - gamma + corrections. Its use requires an appropriate ground state, a vacuum contractible region and adequate scale separation. See [Kitaev and Preskill](https://arxiv.org/abs/hep-th/0510092v2).

Both targets have the same TEE prediction: it checks total-dimension consistency but cannot discriminate this pair. For the quantum-double route, use dimensions of its output Z(Vec(Z2)), not those of its Vec(Z2) constructor input. A fitted finite-size constant is not automatically gamma.

## Construction and candidate

The target fusion group `(Z2)^2` differs from the `Z2` input to the selected quantum-double construction. Centering the entire underlying `Vec((Z2)^2)` instead produces rank 16. The three-fermion target is not produced by this quantum-double seed; this does not exclude general two-dimensional lattice constructions.

The physical candidate is [the explicit edge-qubit family](toric-code-lattice-model.md). At zero fields it implements the reference star/plaquette formula. Nonzero fields define a candidate requiring assessment; the source theorem is not a verdict about that parameter point.

## Numerical request

The separate [request](pointed-target-study-request.json) supplies no target S, twists, TEE value or expected ground-space dimension to the numerical consumer. Parameter points and initial allocations are explicit design choices. The numerical implementation is not selected.

| Stage | Instances / requested work | Required return |
|---|---|---|
| definition | `[{'shape': [2, 2], 'point': 'reference'}, {'shape': [2, 2], 'point': 'perturbed'}]`; construction_conformance | input and implementation identities; construction agreement or precise mismatch; unsupported capabilities; separate assembly and solve cost estimates |
| screen | `[{'shape': [2, 2], 'point': 'reference'}, {'shape': [2, 2], 'point': 'perturbed'}]`; full_spectrum_and_local_observations | raw spectrum and states; achieved quality and coverage; candidate clusters and unresolved alternatives |
| region_entropy_conformance | `[]`; ordinary_region_entropy_conformance | source run and state identity for each estimate; resolved region and complement; reduced state on the region and Schmidt weights; total region and complement entropies; achieved checks and any precision correction |
| size_followup | `[{'shape': [2, 3], 'point': 'reference'}, {'shape': [2, 3], 'point': 'perturbed'}]`; conditional_low_energy_comparison | achieved spectral coverage; size dependence with uncertainties; remaining alternative explanations |
| topological_entanglement | `[]`; conditional_entropy_measurement | raw region entropies with state and region bindings; entropy-constant estimate and uncertainty, or an explicit reason it is not extractable; scale-dependence checks and unresolved state/sector ambiguities |
| target_discrimination | `[]`; conditional_topological_observation | selected extraction method and applicability evidence; identified low-energy states with leakage/coverage checks; method-specific cycles, regions or excitation paths; microscopic state actions or transport with endpoint and phase/framing conventions; twist-diagonal versus framed-T convention and the applicable projective modular relation; label and gauge matching with uncertainty |

The definition checks compare all 256 columns at each of two parameter points. Larger planned instances are only interpreted for their dimensions. No spectrum, eigenvector, entanglement or modular matrix was numerically computed by this export.

The requested state output is a D by K complex array of pure-state columns in the model's reference product basis (last local index varying fastest). State IDs, energies and residuals follow column order; the consumer retains its native-to-reference conversion. A square array is still a collection of states, not a density matrix.

The ordinary region request uses the literal physical factors `[[[0,0],"h"],[[0,0],"v"]]` and their complete complement. It requests total von Neumann entropy in nats for each retained screen state individually. The exporter resolves these bindings without computing entropy:

| Source point / shape | Region indices | Complement indices | Regrouped coefficient shape |
|---|---|---|---|
| reference / `[2, 2]` | `[0, 1]` | `[2, 3, 4, 5, 6, 7]` | `[4, 64]` |
| perturbed / `[2, 2]` | `[0, 1]` | `[2, 3, 4, 5, 6, 7]` | `[4, 64]` |

The [worked handoff](../lattice-contract-consumer-requirements.md#worked-pure-state-and-region-handoff) defines row indexing, partial trace, quality checks and the physical meaning of every selector. This is an interface test, not an area-law fit or TEE estimate. Different bases of a degenerate subspace need not have the same individual entropies.

TEE and modular/anyon discrimination are separate conditional follow-ups. An unavailable S/T method does not block an otherwise applicable entropy study. TEE still needs explicit regions and unions, state/sector choice, an estimator and size/correlation-length checks; the ordinary test region does not establish these requirements.

## Discrimination and review points

The two exact targets share fusion rules, dimensions, TEE and labelled S. Agreement with these predictions would leave both in consideration; twists distinguish this pair. Their predictions are not lattice observations, and the pair is not an exhaustive list of physical phases.

The initial study asks about anyon/ribbon data. Absolute chiral response and invertible stacking remain unresolved; a full physical TQFT is not silently selected. The S/T follow-up remains incomplete until a method, microscopic state actions or paths, phase conventions and applicability evidence are supplied.

The concrete choices for review are the target's inference scope, the reference/perturbed model points, and the staged requests and quality tolerances. No universal contract fields or phase-acceptance thresholds are introduced by these examples.
