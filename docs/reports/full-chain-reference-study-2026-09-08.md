# Known-category to finite-spectrum reference study

Date: 2026-09-08. Branch: `integration/category-realization-loop`.

## Result and scientific scope

A bounded executable chain now connects the existing complete category writer,
public retained readers, checked positive pointed interpretation, conditional
lattice construction, proposal/assembly, exact source-action conformance,
complete finite spectra and states, hu's spectrum diagnostics, local probes,
and separately bound target comparisons. It preserves the released lattice
contract and the independently developing theory and numerical owners.

The control uses known categories and an existing reference Hamiltonian.
Its result qualifies these connections, not new category discovery, a general
automatic proposer, a production ED adapter, or the low-energy TQFT of an
unknown model. The output is development evidence, not an admitted database.
No DMRG, effective-model approximation, size scaling, other-genus computation,
TEE, modular S/T, dynamics or experimental measurement is claimed.

## Existing responsibilities and their actual consumers

| Responsibility | Executed mechanism | Scope still requiring work |
| --- | --- | --- |
| Category proposal, completion, verification, identity and evidence | Existing pointed constructor and `finite_symmetry.run_real`; complete N/F/R and original retained references | Other public input profiles, external-native adapters and proposal methods remain separate |
| Category-to-target interpretation | Existing `derive_pointed_data`, with orthonormal one-dimensional fusion spaces, evaluation/coevaluation 1, positive dimensions and theta=R(a,a) | This strict pointed profile is not a generic unitary/ribbon inference or an absolute central-charge lift |
| Construction choice | Match the actual Z(Vec(Z2)) output to complete N/F/R in the declared gauge | No match means this rule offers no construction; no general gauge-equivalence search or obstruction theorem |
| `HamiltonianProposal` and `HamiltonianAssemblySpec` | New small `prepare_proposal` view binds supplied source, mechanical model, normalization notes and construction declaration | General formula conversion and source fidelity cannot be inferred from successful parsing |
| Instantiation and physical checks | Existing v2 example at three explicit points; independent coordinate/Pauli action on every basis ket; exact finite Hermiticity | No family-wide formal equivalence, symmetry reduction or effective-theory error bound |
| Compilation and implementation conformance | Existing complete lattice column action, explicit full product basis and coefficient conversion; NumPy `eigh` | Reference consumer only; no independent eigensolver or production hu adapter |
| Numerical quality and observations | All states, residuals, orthonormality, matrix reconstruction, complete spectral coverage; unchanged hu module on every prefix; one-site Pauli projections | Finite floating-point diagnostics, no rigorous interval certificate or full local indistinguishability |
| Assessment and feedback | Compare observations with each conditional target after numerical screening; retain tensions and missing discriminators | No universal phase acceptance boolean or target-conditioned selection of q |

The proposal view and category exporter are small live consumers. The numerical
reference and study runner are claim-scoped qualification tools. No live module
imports them, no private theory helper is used, and no new physical-model field
or universal workflow schema was introduced. Source prose never supplies
additional Hamiltonian semantics.

## Construction and numerical independence from desired outcomes

The two inputs are known strict pointed sign-bicharacter controls, labelled
`toric_code` and `three_fermion`. They pass the ordinary exact writer and
retained-result reader. Their input selection is explicitly literature-informed,
not answer-blind search. Each supplies full N/F/R, origin, construction parameter,
identity and proof references before physical interpretation.

The selected reference takes **Vec(Z2)** as construction input and produces
**Z(Vec(Z2))**. The four-element anyon-label group is not its microscopic gauge
group. Only the first target matches this rule's complete output. The other
target remains valid and available for another construction; no claim of
nonrealizability follows. The positive-star/face, zero-field reference uses
[Kitaev's quantum-double construction](https://arxiv.org/abs/quant-ph/9707021v1).
Perturbed and product points retain their separate roles.

The pre-run request freezes all three parameter points, complete unreduced
coverage, quality tolerance 1e-9, energy resolution 1e-8 and multiplet
splitting/isolation ratio ceiling 0.1. Those are this study's screen settings,
in the declared E0 unit, not universal phase criteria. All q=1,...,D prefixes
are analyzed, including the final prefix with no first excluded state. Target
rank, S/T and expected entropy never enter the numerical consumer. Q=1 has a
separate finite-state isolation test and is not treated as multiplet evidence.

## Actual calculations

Every point uses the existing 2 by 2 periodic edge-qubit definition, eight
local qubits and full dimension 256:

H = -Jv sum A_v - Jp sum B_p - hx sum X_e - hz sum Z_e.

| Point | (Jv, Jp, hx, hz) | Selected q | Splitting | Isolation gap | Maximum one-site scalar deviation |
| --- | --- | ---: | ---: | ---: | ---: |
| Reference | (1, 1, 0, 0) | 4 | 1.78e-15 | 4 | 2.99e-16 |
| Perturbed | (1, 1, 1/13, 1/17) | 1 | 0 | 0.0138731 | 0 |
| Perturbed | Same point | 4 | 0.0276062 | 3.565706 | 0.0394975 |
| Product control | (0, 0, 1, 0) | 1 | 0 | 2 | 0 |

Splitting is E_q-E_1; isolation gap is E_(q+1)-E_q. The local diagnostic is
the operator norm of P O P - tr(P O P) I/q, measured for X,Y,Z at every site.
The request uses the complete one-qubit Pauli basis, whose members have unit
operator norm. Q=1 projections are scalar automatically. Single-site probes
cannot establish indistinguishability for larger finite supports, and a
nonzero deviation at one small perturbed instance cannot decide the phase.

The perturbed model has one lowest state at the specified numerical resolution
and an isolated four-state cluster. Thus finite-size exact degeneracy and a
candidate low-energy manifold are different observations. Both interpreted
targets conditionally predict torus dimension four and D=2, while their twists
differ. The spectral comparison leaves both compatible with the four-state
screen and **does not discriminate them**. The product point records finite
spectral tension under the same policy. None of these comparisons establishes
a thermodynamic gap, stable phase or full physical TQFT.

Each point retains all energies, all state columns and H in `states.npz`,
physical basis metadata, residuals, coefficient-conversion error estimates and
quality checks. Numerical diagonalization uses installed NumPy 2.5.1;
[its Hermitian eigensolver](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html)
reads one triangle and ignores imaginary diagonal parts, so the consumer
checks exact Hermiticity before calling it. It never silently repairs H.
Duplicate or zero state columns cannot pass merely because their residuals
vanish: complete-basis orthonormality and reconstruction are also checked.

Hu's original `lattice_numerics/harness/src/campaign/SpectrumMetrics.jl` is
loaded unchanged from revision `7c6329ed45817c318da4cd6b2d04760374198028`,
SHA-256 `406cbb854eb91bce98529637b97792e922377614ae364da848e39de8e2019ce6`.
It supplies splitting/isolation, residual-role and coverage diagnostics for
all 768 prefixes. Only complete prefixes with a first excluded state enter
the screen. Full-basis floating-point energy-error estimates are also passed
through its interval arithmetic; residuals alone are not an ordered-spectrum
or multiplicity certificate. The estimates are below 5.5e-13 E0 in these
controls, without a rigorous outward-rounded bound claim.

## Validation, retained evidence and limitations

All 54 focused realization/lattice tests pass, including 12 new controls.
They cover complete spectral multiplicities, complex nonuniform fermion
hopping and an exceptional coupling against an independent source formula,
JW signs, subspace-basis invariance, isospectral source mismatch, non-Hermitian
and imaginary-diagonal rejection, unsupported infinite local spaces, budget
checks before basis enumeration, deficient eigensystems, coverage tails,
construction/observation separation and safe output around retained inputs.
The released physical contract and category algorithms remain unchanged.
The existing cross-cutting boundary registry classifies the reference
dimension budget as an operational stop with no terminal physical authority.

The first run, work key `fullchain-reference-20260908-a`, completed both real
category writes and all three eigensystems, then stopped because its first
bridge requested unavailable JSON3. It remains an incomplete integration
attempt, not physical counterevidence. The corrected bridge uses the existing
Julia JSON dependency; no environment dependency was added. Intermediate
work key `fullchain-reference-20260908-b` completed the chain. Final source
and the retained-output guard are qualified by
`fullchain-reference-20260908-c`, with source copies under the corresponding
`-source` work key and focused logs under `fullchain-reference-focused.log`.

The final run reopens the two complete category inputs from the first run and
preserves all 26 original files. A separate patched-process check confirms
that this category reuse starts no native process. This is immutable downstream
input reuse, not partial solver resume. The final bounded run takes 4.19 seconds
on the configured runtime. Dense assembly takes 0.052–0.118 seconds per point;
diagonalization takes about 0.011–0.012 seconds per point. These tiny-control
timings are not production ED performance claims or general size budgets.

The ordinary G0/G1 development gate passes, including its real retained-category
verticals and native scientific kernel. The budget registration also exposed
an old test's fixed registry counts; that test now checks exact coverage of the
actual nonretired entry IDs, preserving its blocker and mutation controls.
Lifecycle, gate routing, local document links and privacy checks pass. The
complete gate log is retained as `fullchain-reference-development-gate-complete.log`.
No stronger scientific or release gate is implied.

Commands are in [Install and operate](../INSTALL_AND_OPERATE.md#known-category-realization-reference-study).
The next construction or formula-normalization case should test another actual
proposal need. Numerical follow-up should address size/geometry dependence and
missing discriminators, with hu's production consumer compared to these
retained physical actions, bases and observations when ready. TEE and S/T
retain their own state/region and geometry/path prerequisites. The broader
static, dynamical and distinct experimental paths remain in the existing
realization design; this reference does not replace them.
