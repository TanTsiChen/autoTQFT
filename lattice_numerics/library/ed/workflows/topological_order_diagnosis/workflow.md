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

Unconditional scientific outputs remain `ed-size-campaign-v1`,
`finite-size-scaling-v1`,
`topological-order-diagnosis-v1`, `validation-report-v1`,
and `numerical-validation-summary-v1`. An explicit audit or debug request may
add `numerical-summary-rendering-receipt-v1`; the receipt is not produced or
surfaced by default. Candidate sets, candidate ground spaces, branch-specific
ground-space series and Modular routes are conditional on the corresponding
spectrum and candidate evidence. Selected optional paths may add v1 raw
local-indistinguishability, twist-flow, cut, purity, MES, mapping-class,
Modular-S, Modular-T, or independent `fusion-rules-v1` artifacts together with their applicable v2 campaign,
twist, MES, Modular, `modular-data-series-v1`, benchmark-eligibility,
`observable-diagnostic-v2`, `claim-ledger-v2`,
`comprehensive-topology-report-v2`, `report-rendering-receipt-v2`, and export
artifacts. Per-size spectra, ground spaces, symmetry fingerprints, and large
states remain bound through campaign entries and run-local payloads; the v2
harness never rewrites those parents.

## Default result surface

The default user-facing result contains only the concise summary files under
the run-local `outputs/summary/` directory:

- `numerical_validation_summary.json`;
- `numerical_validation_summary.md`.

The summary assembly and rendering stages run unconditionally. Missing or
inapplicable optional Modular parents are represented by explicit availability
states rather than by skipping summary generation. The comprehensive diagnostic
chain does not run for an ordinary concise-output request. A caller must set the
explicit `full_diagnostics` request flag to activate the optional chain from
`diagnostic_assembly` through `diagnostic_export_optional`; its output remains
`diagnostic-export-manifest-v1` and is not folded into the concise summary.

## Algorithm stages

1. Resolve the source kind, normalize and snapshot it, derive capabilities,
   and revalidate every candidate symmetry from the resolved coefficients.
2. Compare capability-compatible methods and environments at every requested
   size. Promoted implementations, external numerical packages, and ignored
   run-local generated implementations are eligible on the same independent
   validation basis. A source change invalidates its smoke evidence. Missing
   promoted code does not terminate planning. Preserve candidate costs,
   rejection reasons, reconstruction requirements, and the selected method in
   the existing workflow plan.
3. Pass parse, schema, index bijection, basis dimension, matrix-free versus
   independent dense action, Hermiticity, periodic multiplicity, symmetry,
   sector orthonormality and dimension sum, residual, global coverage,
   artifact readback, and smallest-legal-smoke gates.
4. Estimate exact dimensions and storage before proposing shape-compatible
   observable-specific size roles. Build a canonical campaign index and emit
   replayable role-selection receipts for spectrum, Modular, competing-order,
   twist, TEE, and smoke uses. Prefer increasing shortest physical
   noncontractible cycle and legal filling over raw site count.
5. Run each admitted size independently, retain all relevant sectors and at
   least one state above every candidate group, measure symmetry fingerprints,
   and use the callable spectrum post-processor to compute per-size `delta`,
   edge `g`, bottom-to-excited `G`, residual-role summaries, and conservative
   uncertainty bounds. Independently record lowest-level multiplicity within
   numerical tolerance, retaining uncertainty when residual intervals cross
   the equality threshold. Enumerate every low-energy prefix from q=2 through the
   declared search maximum with a converged first excluded state. Preserve
   rejected and unresolved prefixes, and materialize one `ground-space-v1`
   for every candidate passing the predeclared follow-up policy. A numerically
   unique lowest state never suppresses a covered multi-state candidate.
   Insufficient states for the declared maximum leave overall enumeration
   unresolved without discarding already eligible smaller prefixes. The
   manifest binds the campaign spectrum and execution method plus the preceding
   metrics stage's sealed coverage validation for each size; the candidate
   executor authenticates these inputs before enumeration and materialization.
6. Use the callable correspondence, spectrum-series, and scaling modules to
   assemble separate same-dimension, compatible-shape candidate series with
   validated sector correspondence, test commensurability classes, fit finite-size trends without overfitting, and
   assign a calibrated evidence grade.
7. When feasible, project mechanically generated local operators and/or track
   the full low-energy subspace under U(1) twists. The callable analysis layer
   preserves projected matrices and worst operators, parallel-transports the
   twist subspace, and adaptively refines failed path segments. Spectral
   degeneracy alone cannot identify topological order.
8. Emit `modular-route-v1` from exact microscopic homology action and cut/MES
   evidence for each `(size_id, candidate_ground_space_artifact_id)`.
   `workflow-manifest-v2` executes exactly one selected route within each
   eligible candidate, or no route for `UNRESOLVED`. Multiple eligible
   candidate dimensions receive independent calculations; rank them only by
   estimated cost and candidate ID if operational resources are limited.
   Persist every failed or unexecuted branch with its reason. Two MES bases
   must bind the same candidate ground space. T additionally requires an
   independently validated microscopic mapping-class action.
   Dispatch capabilities follow the selected manifest branch: MES/S routes
   require valid spatial cuts, while mapping-class T routes do not. Every
   selected route is authenticated and validated before dispatch; absence of
   cuts cannot waive action, subspace, homology, or leakage validation.
9. After the selected route branch completes or explicitly resolves to no
   branch, run the callable MES minima/branch, blind Modular-alignment,
   Modular-quality, and branchwise Verlinde post-processors wherever their
   typed parents exist. Every absent parent remains explicit; no oracle can
   select a branch. Activate `modular_data_series_optional` only when at least
   two per-size Modular records share a compatible shape family and satisfy the
   registered S-dimension/reversible-gauge, T-label/common-phase, or fusion-ring
   class comparison contract. Bind the series to exactly one typed ground-space
   series for its physical size metadata. Whenever T evidence is present, also
   bind exactly one passing validation report containing the versioned
   `modular_t_candidate_alignment_v1` check over the exact T parents and
   complete per-size candidate, tie-tolerance, comparison, and unresolved-pair
   ledgers.
10. Emit an ED validation report over every available raw artifact. Validate
    Modular matrices, fusion diagnostics, and every retained gauge, vacuum,
    chirality, or T/U branch, then synthesize the seven-level diagnosis without
    benchmark input. If compatible S and T parents coexist, emit the versioned
    `modular_s_t_basis_compatibility_v1` validation check with the exact series,
    parent IDs, and per-size S-record/T-candidate ledger, including candidate
    permutation, mode, and alignment-receipt ID; otherwise do not bind both
    modalities into the concise summary.
11. Unconditionally assemble `numerical-validation-summary-v1` from every
    candidate set and available ground series, finite-size scaling, evidence validation, and every available
    Modular parent, then deterministically render the concise Markdown. Generate
    the dedicated rendering receipt only for an explicit audit or debug request.
    Missing optional evidence produces partial or unavailable fields and never
    forces an incompatible Modular route. Empty candidate inventories,
    multiple candidates, resource skips, and completed failed Modular or
    fusion checks all reach summary generation. Evaluation state remains
    distinct from result quality. Candidate-specific series compare neither
    different dimensions nor incompatible shape families. Neither stage depends on benchmark
    execution.
12. Only on an explicit `full_diagnostics` request, assemble the complete v2
    criterion suites, quantify claims over their selected scopes, assemble and
    deterministically render the comprehensive report, and perform the sealed
    allowlist diagnostic export. Post-seal benchmark appendices enter only
    through role-specific eligibility receipts and never become blind-claim or
    concise-summary parents.

Candidate enumeration uses the policies in
`lattice_numerics/library/common/conventions/numerical-policies.toml`. Ratio
thresholds retain their existing values. The follow-up policy is a search
control, and a passing candidate is not a confirmed topological ground-state
manifold. The only new scientific artifact family is
`low-energy-manifold-candidates-v1`; its metrics replay from one spectrum.
Legacy ground-space artifacts retain their historical validation rules.

The conditional route table, applied independently to every candidate, is:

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
parent mappings replay; per-size formulas, residual roles, and conservative
bounds recompute; role selectors prove their scientific prerequisites;
positive evidence has excluded states and complete sectors; fit parameter
counts leave at least two residual degrees of freedom; sector mappings carry
derivations and residuals; commensurability periods retain supporting sizes and
competing periods; route branches are mutually exclusive and acyclic; branch
outputs agree with both the selected route and component contract; no
benchmark is a raw parent; diagnosis evidence is a direct-parent closure; and
the Modular series activation receipt proves at least two compatible per-size
records before cross-size comparison. Summary assembly remains runnable when
that optional series is absent, concise rendering binds only the summary parent,
and the default result surface contains exactly the summary JSON and Markdown.
The summary rendering receipt remains available outside that default surface.
When explicitly requested, the v2 diagnostic, rendering, and export receipts
continue to replay against registered source hashes and locked schemas.

## Ambiguity and failure semantics

Multiple candidate dimensions, unexplained momentum shifts, model-dependent
fits, uncertain commensurability, missing excluded states, incomplete sectors,
excessive mapping leakage, or several Modular branches remain `AMBIGUOUS` or
`UNRESOLVED`. A unique finite-size ground state is not a general no-go result.
A resource, dependency, or implementation failure is operational. The final
outcomes are the seven values defined by `topological-order-diagnosis-v1`, not
a Boolean.

## Resource model

The feasibility stage compares exact full and largest working dimensions,
vector, Krylov, retained-state, and representation costs across applicable
methods. Energy-only candidates cannot satisfy MES requests without common-basis
eigenvector reconstruction. Used symmetries must be verified on the current
Hamiltonian, and T requires a verified microscopic mapping-class action.
Fusion requires preserved S conventions and vacuum candidates.

Static estimates use current machine and explicit user limits, never hidden
array budgets. Smallest-legal independent smoke measurements update target
costs before selection. When a candidate fails, continue through verified
symmetry blocks, matrix-free and on-demand action, restarted Lanczos,
sequential sectors, capable packages, equivalent representations, and other
authorized resources. Record all decisions in the workflow plan. Unknown
models require no preinstalled model-specific program. Package preparation is
authorized separately and remains in ignored runtime environments outside
`work/`. No target scientific calculation is implied by this maintenance.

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

The composite's `specification_only` status describes reusable promotion only.
A suitable external package or a run-local scientific producer may execute
once it passes the independent dense-reference, property, state-reconstruction,
result-integrity, privacy, and smoke gates. Such a calculation produces real
numerical results without automatically promoting its implementation. The
registered campaign, correspondence, scaling, role-selection, twist-transport,
MES-branch, Modular, summary, validation, and diagnostic modules provide
callable post-processing. Quality depends on method choice, independent
validation, complete results, and correct common output, not temporary source
line counts or a catalog of model-specific programs.
