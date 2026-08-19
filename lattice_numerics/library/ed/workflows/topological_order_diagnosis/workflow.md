# ED Topological-Order Diagnosis Workflow

## Purpose

Provide one ED-first global workflow from a normalized model source through a
resource-aware multi-size torus campaign, competing-order diagnostics,
homology-driven Modular routing, and an evidence-graded diagnosis of gapped
intrinsic topological order.

## Applicability

The target is a two-dimensional local Hamiltonian on a torus and the requested
claim is gapped intrinsic topological order. Built-in, normalized `repo://`,
and external model sources are accepted under `MODEL_SPEC.md`; every source is
snapshotted and hashed before routing, and downstream stages read only that
snapshot.

The workflow does not silently cover SPT or invertible phases, gapless
topological phases, fracton order, open-boundary-only evidence, boundary-only
phenomena, or unreviewed anyon-permuting symmetry-enriched sequences. ED is the
screening method. Insufficient ED sizes produce `INCONCLUSIVE` or
`RESOURCE_UNAVAILABLE`; a DMRG continuation is a separate workflow plan.

## Required artifacts

One `model-snapshot-v1`. Before campaign construction, normalization validates
the lattice, torus boundary, local Hilbert space, canonical labels,
Hamiltonian, parameters, filling or charge, candidate symmetries,
geometry-dependent multiplicities, and Hermiticity.

## Produced artifacts

Unconditional outputs are `ed-size-campaign-v1`,
`finite-size-scaling-v1`, `ground-space-series-v1`, `modular-route-v1`,
`topological-order-diagnosis-v1`, and `validation-report-v1`. Selected optional
paths may add local-indistinguishability, twist-flow, cut, purity, MES,
mapping-class, Modular-S, or Modular-T artifacts. Per-size spectra, ground
spaces, symmetry fingerprints, and large states are bound through campaign
entries and run-local payloads.

## Algorithm stages

1. Resolve the source kind, normalize and snapshot it, derive capabilities,
   and revalidate every candidate symmetry from the resolved coefficients.
2. Resolve a compatible implementation and environment. If no promoted
   implementation exists, a calculation request may create one ignored
   run-local parameterized implementation; any source change invalidates its
   smoke evidence.
3. Pass parse, schema, index bijection, basis dimension, matrix-free versus
   independent dense action, Hermiticity, periodic multiplicity, symmetry,
   sector orthonormality and dimension sum, residual, global coverage,
   artifact readback, and smallest-legal-smoke gates.
4. Estimate exact dimensions and storage before proposing shape-compatible
   `spectrum_size_set` and `modular_size_set` ladders. Prefer increasing
   shortest physical noncontractible cycle and legal filling over raw site
   count.
5. Run each admitted size independently, retain all relevant sectors and at
   least one state above every candidate group, measure symmetry fingerprints,
   and compute the per-size `delta`, edge `g`, bottom-to-excited `G`, and
   uncertainty-bounded ratios.
6. Assemble cross-size dimension and sector correspondence, test
   commensurability classes, fit finite-size trends without overfitting, and
   assign a calibrated evidence grade.
7. When feasible, project mechanically generated local operators and/or track
   the full low-energy subspace under U(1) twists. Spectral degeneracy alone
   cannot identify topological order.
8. Emit `modular-route-v1` from exact microscopic homology action and cut/MES
   evidence. `workflow-manifest-v2` executes exactly one selected route branch,
   or no branch for `UNRESOLVED`, before diagnosis.
9. After the selected route branch completes or explicitly resolves to no
   branch, emit an ED validation report over every available raw artifact.
   Validate Modular matrices, fusion diagnostics, and every retained gauge,
   vacuum, chirality, or T/U branch, then synthesize the seven-level diagnosis
   without benchmark input.

The conditional route table is:

| Selector value | Branch | Expected boundary |
| --- | --- | --- |
| `ORDER_6_MAPPING_CLASS_COMPOSITE` | `modular_t_mapping_class` | Mapping-class composite and all admissible T/U candidates |
| `ORDER_4_MODULAR_S` | `modular_s_two_basis` | S or inverse-orientation candidate, not an independent T |
| `TWO_CUT_MODULAR_S` | `two_cut_torus_fci_topology` | Two-cut MES Modular-S and quality evidence |
| `THREE_CUT_MODULAR_S` | `modular_s_three_basis` | Three-cut symmetry-independent Modular-S |
| `MAPPING_CLASS_WITHOUT_MES` | `modular_t_mapping_class` | Projected action retained without forced MES interpretation |
| `UNRESOLVED` | none | Diagnosis records missing route evidence |

## Numerical controls

Every finite bound has a semantic role. Controls include requested state count
and extension policy, residual and coverage tolerances, resource operational
stops, size and shape policy, candidate-group screening policy, uncertainty
aggregation, fit families and resampling, local-operator support, twist path,
MES multistart and conditioning, mapping-class invariance and leakage, and
Modular quality policy. No control comes from candidate topology or an oracle.

## Validation gates

Campaign parameter and implementation-family hashes agree; all size IDs and
parent mappings replay; per-size formulas and conservative bounds recompute;
positive evidence has excluded states and complete sectors; fit parameter
counts leave at least two residual degrees of freedom; sector mappings carry
derivations and residuals; commensurability periods retain supporting sizes and
competing periods; route branches are mutually exclusive and acyclic; branch
outputs agree with both the selected route and component contract; no
benchmark is a raw parent; and diagnosis evidence is a direct-parent closure.

## Ambiguity and failure semantics

Multiple candidate dimensions, unexplained momentum shifts, model-dependent
fits, uncertain commensurability, missing excluded states, incomplete sectors,
excessive mapping leakage, or several Modular branches remain `AMBIGUOUS` or
`UNRESOLVED`. A unique finite-size ground state is not a general no-go result.
A resource, dependency, or implementation failure is operational. The final
outcomes are the seven values defined by `topological-order-diagnosis-v1`, not
a Boolean.

## Resource model

The feasibility stage evaluates exact basis and conservative vector, Krylov,
and retained-state storage before execution. It runs the smallest legal smoke
first and re-estimates larger work from fresh evidence and a fresh local probe.
No paper-scale production calculation is part of this tracked workflow change.

## Benchmark hook

Raw artifacts are computed, validated, sealed, read back, and hashed before an
explicitly selected oracle opens. A separate report may compare dimensions,
momenta, energies, MES bases, or Modular gauge classes. It cannot select a
ground group, fit, sector mapping, route, vacuum, chirality, or diagnosis.

## Composition examples

The default user intent "determine whether this model supports intrinsic
topological order" routes here. An FCI with valid U(1) charge can request twist
flow and two- or three-cut MES evidence. A rotation-symmetric finite cluster
uses a mapping-class route only after exact coefficient and homology checks.

## Scientific source binding

The source roles and boundaries are recorded near the owning common workflows:
arXiv:1001.0344v1 for the restricted TQO-1/TQO-2 stability motivation;
arXiv:1111.2342v2 for MES modular extraction; arXiv:1305.2255v1 PDF page 3 for
the convention-specific honeycomb `U S^-1` overlap; arXiv:1412.0677v2 Section
III for the three-cut symmetry-independent S route; arXiv:2211.00299v3 for
size-dependent topological degeneracy; and arXiv:1105.4867v2 for an FCI example
combining spectral flow and competing charge-order checks. None is used as a
benchmark oracle or a universal theorem outside its hypotheses.

## Implementation status

The composite is `specification_only`. All required ED and common capabilities
currently have empty entry points. Therefore an actual request first reaches
implementation resolution and returns `UNRESOLVED` unless a run-local
implementation is generated and passes every dense-reference, property,
artifact, privacy, and smoke gate. This workflow does not promote ED, MES,
finite-size fitting, routing, or diagnosis code merely by specifying it.
