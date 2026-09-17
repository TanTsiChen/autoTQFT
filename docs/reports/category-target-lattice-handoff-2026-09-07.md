# Concrete category target, lattice proposal and staged request

**Date:** 2026-09-07  
**Scope:** public category input, a bounded ribbon interpretation, a reference
construction and an exploratory numerical request; no new category or phase result

## Delivered boundary

The [generated walkthrough](../design/examples/pointed-target-study.md) joins
actual complete category evidence to a mechanically defined candidate and a
separate staged numerical request. It reuses the existing logical contracts
in [Theory and realization contracts](../THEORY_AND_REALIZATION_CONTRACTS.md).
The concrete serialization is a review example, not a new production schema,
database, admission profile or generic orchestration framework.

| Review input | Content and responsibility |
|---|---|
| [Proposal-facing targets](../design/examples/pointed-target-proposal-input.json) | Complete source N/F/R, public evidence references, source origins and construction coordinates, explicit interpretation, derived discriminators and missing information |
| [Physical model](../design/examples/toric-code-lattice-model.json) and [generated view](../design/examples/toric-code-lattice-model.md) | Edge qubits, local Pauli matrices, explicit star/face supports, parameter coefficients, transverse fields and finite instance |
| [Numerical request](../design/examples/pointed-target-study-request.json) | Selected parameter points, stage dependencies, basis/precision choices, spectral coverage, quality checks and conditional follow-up |

The [exporter](../../prototype/autotqft/lattice/target_handoff_example.py) is
claim-scoped. It calls only the public `reopen`, `inspect_retained_result` and
complete-presentation validation interfaces on the theory side. Target
interpretation stays on the consumer side. The two sources retain their
deterministic/model-proposal origins; they are not relabelled as external
imports, fresh discoveries or a completed category database.

## Category evidence and interpretation

The same `deterministic-01` and `llm-guided-04` records documented in the
[earlier input audit](lattice-contract-input-and-consumer-probes-2026-09-04.md)
were reopened through the public reader at integration revision
`1d981da247a8ed00876cfa0920d9d2fc7f56e026`. Their original S1 collection source
is `e3e5edf3e3d8f729afdf3f3d852be1a058556463`. Complete spec hashes, result
references, verifier receipts, identity kernels, SP2 identities and parameter
references are retained in the generated input. No source result is modified.

Each source provides 16 nonzero fusion coefficients, 27 nonunit admissible
F coordinates and 9 nonunit R coordinates in the normalized scalar convention.
The exporter retains the actual presentation rather than replacing it with a
rank, nickname or S matrix. It states the meanings of the N rows, F/R keys,
unit normalization and exact scalar encodings. The complete R table and
fusion table are also available directly to a proposal consumer.

The retained receipts establish braided N/F/R. The additional interpretation
here is restricted to strict pointed sign-bicharacter data with F=1,
orthonormal fusion spaces, evaluation/coevaluation 1 and positive dimensions 1.
The exporter checks every fusion product and full R entry against the retained
construction coordinates, all 16 balancing equations, S unitarity and the
projective modular relation. The quadratic trace convention follows
[Braunling, Theorem 2.4](https://arxiv.org/abs/2005.05243v1); the ribbon and
Gauss-sum conventions follow
[EGNO, Sections 8.13 and 8.15](https://math.mit.edu/~etingof/egnobookfinal.pdf).

| Derived quantity | Toric-code target | Three-fermion target |
|---|---|---|
| Fusion group and quantum dimensions | `(Z2)^2`; all 1 | Same |
| Normalized labelled S | Same exact matrix | Same exact matrix |
| Twists in source label order | `(1,1,1,-1)` | `(1,-1,-1,-1)` |
| Multiplicative central charge | `+1` | `-1` |
| Chiral central charge modulo 8 | `0` | `4` |
| Transparent simple objects | Vacuum only | Vacuum only |
| Lagrangian subgroups in this pointed profile | `{0,e1}`, `{0,e2}` | None |

These are exact target predictions under stated conventions, not numerical
observations. Absolute chiral response and invertible stacking information
remain missing. The initial target scope is anyon/ribbon discrimination;
no implicit stacking quotient or complete physical TQFT identification follows.
A general target-construction/admission profile remains unimplemented.

## Actual construction input and output

The selected seed takes the fusion category `Vec(Z2)` and produces
`Z(Vec(Z2))`. Its four labels are `(charge,flux)`, with braiding convention
`R(a,b)=(-1)^(flux_a*charge_b)`. The target's complete N/F/R matches that
declared scalar presentation. In contrast, centering the entire underlying
fusion category of either source would take `Vec((Z2)^2)` and produce rank
16. The source category's fusion-group name is therefore not sufficient to
choose a microscopic gauge group.

The lattice relation uses group-element edge states `|0>,|1>`, group addition
as Pauli X and the nontrivial character as Pauli Z. Vertex and face supports
are explicit in the model. Quantum-double projectors are `(I+star_X)/2` and
`(I+face_Z)/2`; their relation to the displayed Hamiltonian includes the stated
coefficient factors and constant shift. The seed is the reference construction
of [Kitaev, Sections 1 and 3](https://arxiv.org/abs/quant-ph/9707021v1), with the
local normalization already used by the existing repository source-action
test. This is a checked relation for the selected presentation, not a newly
implemented general center constructor or registered equivalence engine.

The physical family is

\[
H=-J_v\sum_s A_s-J_p\sum_p B_p-h_x\sum_e X_e-h_z\sum_e Z_e.
\]

At `hx=hz=0`, positive `Jv,Jp` give the reference construction. The request also
selects a point with `hx=1/13`, `hz=1/17`, `Jv=Jp=1`; it does not assert that
this point or a surrounding region realizes the target. The three-fermion
target is not the output of this quantum-double seed. That does not exclude
general noncommuting, strictly two-dimensional candidate Hamiltonians. Wire,
continuum and action routes remain available without a new implementation in
this increment.

## Staged request and unresolved observations

The request specifies full product spaces without symmetry reduction or local
cutoffs. Its initial precision and residual/orthonormality tolerances are
explicit, provisional study choices. The solver input receives no target
S/twists or expected ground-space dimension.

| Stage | Concrete request | Present state |
|---|---|---|
| Definition/conformance | All 256 columns at both selected points on a `2 x 2` torus, compared with an independent coordinate/bit formula | Interpreter/source agreement executed; a numerical implementation is not selected |
| Screening | Complete spectrum and all eigenvectors on those instances; residuals, orthonormality, adjacent spacings and local X/Z expectations | Requested, not run |
| Conditional size follow-up | `2 x 3` instances; initial eight low-energy eigenpairs with explicit coverage extension rules | Dimensions counted only; requested, not run |
| Target discrimination | A twist-sensitive or otherwise justified observation addressing the paired ambiguity | Method, microscopic actions/paths, applicability and phase conventions remain missing |

The initial eight-state allocation is independent of target rank. A cluster
touching the returned spectral boundary remains unresolved. Actual cluster
selection, analysis resolution and extensions must be recorded; the design
does not silently supply a ground-space projector. The two proposed sizes
cannot establish a thermodynamic gap or stable phase region by themselves.

S-only agreement leaves both selected targets compatible. The hypothesis pair
is a control, not a complete phase catalogue: trivial, broken-symmetry,
gapless and other topological explanations remain possible. Physical
counterevidence, insufficient data, unsupported methods and resource failures
remain distinct outcomes. Hu's previously tested anonymous worker cannot
consume the new offdiagonal/intercell model; its success is not transferred to
this request. No new ED or DMRG implementation was added.

## Checks and reproducibility

The export and the focused suite pass with Python 3.12.13 and SymPy 1.14.0:

- Two public evidence reopens and exact interpretation checks.
- Two complete 256-column source-action comparisons, including nonzero fields.
- Six new controls: S-compatible distinct twists/construction inputs;
  complete braided input with degenerate S; archived coordinates inconsistent
  with R; consistently renamed labels; a changed local operator; and target
  predictions introduced into solver input.
- The existing 19 interpreter tests and all three structural checks.

No eigensolve was performed. The planned 4096-dimensional instances were only
interpreted to count their finite spaces. The command in the
[operation guide](../INSTALL_AND_OPERATE.md#lattice-definition-interpretation)
reopens the same two immutable members and exports the input, views, request
and exporter source into a fresh external directory.

| File | SHA-256 |
|---|---|
| `pointed-target-proposal-input.json` | `24a525fe00a386aa0f5e4ea008b0e04b2813a0ab1f99a5b11fd3777f41053a6f` |
| `pointed-target-study-request.json` | `ef115ed504d63daba69a7842a83d20ce6a697f4fb053b340b661699345b44fdb` |
| `toric-code-lattice-model.json` | `e8456dd0ab1c27e8699d69264c1e89e939860d15400fd302e06937720264547c` |

The review decisions are now concrete: the initial target interpretation and
its unresolved physical scope, the model/parameter choices, and the staged
requests with their data requirements. Numerical-backend selection and a
complete topological extraction method remain subsequent work. The physical
lattice contract gains no mandatory target or scientific-proof fields.
