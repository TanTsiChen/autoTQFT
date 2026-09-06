# SDP ground-energy evidence candidate

**Status:** authority-free implementation candidate (v2 documents, 2026-09-04); it does not open or alter
the frozen Track-R release gate, and its focused suites are G2 declared-scope
suites, not entries of the static G0/G1 development-push inventory.

**Scope:** exact finite qubit-Pauli Hamiltonians over `QQ` or a real quadratic
tower, spinless fermions by exact Jordan--Wigner, global and fixed-particle-
number energy scopes, lossless symmetry block reductions for weight-bounded
SOS, a CAR-informed U(1)-graded fermion level, solver-neutral SDP problems,
an optional untrusted numerical proposer,
exact Hermitian dual-certificate replay, same-scope joins with variational
energy evidence, and a bridge to the `lattice_numerics` artifact envelope.

## Result

The candidate adds a usable lower-bound lane beneath RV1. A selected lattice
model is first compiled to one exact finite Hamiltonian subject. DMRG, PEPS,
exact diagonalization, and SDP must bind that same subject identifier and the
same energy scope. SDP contributes a lower bound; a variational state may
contribute an upper bound. Neither contribution identifies a phase.

```text
lattice model
    -> exact finite Pauli Hamiltonian
       -> variational calculation -> upper estimate or replayed upper bound
       -> SDP/SOHS problem         -> exact replayed lower bound
                                      |
                                      v
                         same-subject finite-energy bracket
```

The construction follows the complementary lower/upper-bound architecture in
Wang et al., Sections II.2--III, and the Pauli moment-matrix construction of
Section IV.1, while all certificate authority comes from the repository's
local exact replay rather than the numerical optimizer.
scientific-ref:Wang_et_al_ground_state_SDP@arxiv_2310_05844v5

The user-supplied
[QMBCertify repository](https://github.com/wangjie212/QMBCertify) and its
[paper](https://arxiv.org/abs/2310.05844) informed the extension boundary.
QMBCertify specializes to one- and two-dimensional Heisenberg/J1--J2 models
and reduces its moment problem using sparse monomial selection, sign sectors,
translations/reflections, optional SU(2) relations, and finite-cluster RDM
positivity. No source code was copied. The reusable lossless idea adopted here
is symmetry decomposition: fixed-number Pauli SOS uses exact adjoint U(1)
charge, translation characters and shared translation-equivalent local cones.
Full continuous adjoint SU(2) multiplicity blocks are additionally available
for declared spin-invariant global problems. For a shared complete charge
span they compose with exact lattice translations; different magnetic
components share a multiplicity matrix across the original charge blocks.
This global proposal can be lifted to a declared fixed-Sz certificate and
replayed there; it does not average a fixed-Sz scope under SU(2). No
full-system RDM implementation is used by these levels.
The [four-model structural audit](../reports/2026-09-05-structured-sos-model-audit.md)
records exact symmetry assumptions, matched costs, conditioning failures,
and remaining local-constraint directions without claiming 1e-4 accuracy.
The [local-enrichment experiment](../reports/2026-09-05-local-sos-enrichment.md)
records the added bond/path/star/corner cones and independent charge-family
repair, including inconclusive numerical solves and the remaining gaps.

## Inputs and outputs, aligned with `lattice_numerics`

The `lattice_numerics` module (branch `hu/lattice-numerics-architecture`) takes
as INPUT a Markdown Hamiltonian specification (`model.md` under
`lattice_contract/hamiltonian_specs/STANDARD.md`, snapshotted with its cited
contract files and bound by a bundle hash) plus a TOML/JSON run configuration
(`run-config-base-v2`: run, `model_source`, workflow, resource, outputs, solver
controls).  Its OUTPUT is a set of typed JSON artifacts in the
`artifact-base-v1` envelope: run and producer identity, method, implementation
hash and registry status, environment declaration, the exact
`model_snapshot_sha256`, direct parent hashes, numerical controls with semantic
roles (`physical_scope`, `lossless_transform`, `search_control`,
`operational_stop`), status, limitations, hashed payloads, and a type-specific
`data` object.  Its Markdown model input is human-readable and structurally
validated only; no machine-readable term list is persisted.

The SOS lane therefore sits one step downstream of a resolved term list:

```text
lattice_numerics model snapshot + parameters
    -> exact term document (Pauli, or fermionic CAR compiled by Jordan--Wigner)
       with model_binding = the run's model_source block
    -> SDP problem in a declared energy scope (global, or U(1) number sector)
    -> numerical proposer (optional) -> rounded and repaired exact certificate
    -> exact replay -> receipt
    -> certified-energy-bound-v1 artifact in the artifact-base-v1 envelope,
       joining low-energy-spectrum-v1 energies as estimates
```

`lattice_numerics_energy_bound_bridge_candidate.py` emits that envelope as a
`common`-method stage under `<run>/outputs/sos/`; its test validates the
result against the vendored `artifact-base-v1` schema
(`prototype/schemas/external/lattice_numerics/`, commit `8cda9f42`).  The
payload writer accepts only SOS output paths of the envelope's run that
resolve strictly inside the target root.  The artifact validator replays
fail-closed: envelope schema, fixed producer/method/environment identity, the
implementation hash over the verifier's source closure (canonical identity,
exact field, Pauli subject, SDP verifier, bridge), fresh receipt replay, byte
equality of the problem, certificate, and receipt payloads with the supplied
documents, every bracket document and summary row, the spectrum-consistency
checks, controls, parents, and limitations; any mismatch is a rejection.
Spectrum energies enter as literal decimal estimates.  An estimate below the certified
bound by more than its declared residual is a refuted estimate, never a
refuted bound; without declared residuals the consistency outcome stays
`UNRESOLVED`. The environment declaration is
`lattice_numerics/environments/sos-python/Project.toml`: a Python descriptor
at the filename required by the common envelope, with pinned dependencies
in `requirements-sos.txt`. Runtime versions are recorded in the run sidecar.

The same module consumes the unchanged ED/DMRG `run-config-base-v2` in
`run.toml` or `run.json`. It replays the exact model dependency-bundle hash,
loads explicit `inputs/exact_hamiltonian.json` and `inputs/energy_scope.json`,
and checks operator/scope invariance. It neither interprets model Markdown
as operator terms nor changes the parent ED/DMRG configuration. An unbound
exact operator acquires the validated model binding in memory; its original
input bytes and subject identity remain recorded. See the
[operating command](../INSTALL_AND_OPERATE.md#sos-common-stage).

The common run stage uses `auto` structural selection and retains exact
problem/certificate/receipt documents before opening an optional spectrum
reference. That reference must validate against the common envelope and
`low-energy-spectrum-v1`, match the model bundle, and bind the exact
`hamiltonian_id` and `energy_scope` in numerical controls. The minimum listed
energy remains an untrusted estimate even if spectrum coverage is incomplete.
A missing/mismatched reference leaves target comparison `UNRESOLVED` while
allowing the independently certified lower bound to be exported.

The operational `sos-result-v1` sidecar records run/resource/environment,
input paths and hashes, selected complete method dimensions, solver overrides,
per-level bounds, artifact hashes, validation and timing. Its ED-style
`smoke_seconds` or `production_seconds` measures construction including the
first exact replay; `validation_seconds` measures export and fresh validation.
`total_seconds` also includes input preparation and evidence retention, through
result assembly before final sidecar I/O. These are wall times, not additive
CPU counters. It labels comparison as `WITHIN_TARGET`, `OUTSIDE_TARGET`,
`INCONSISTENT_ESTIMATE`, or `UNRESOLVED`, using exact arithmetic for the
absolute total-energy difference to the replayed bound and the target.
A comparison pass does not certify a two-sided bracket. Output attempts are
fresh; an existing SOS directory is never overwritten or partially resumed.

## Exact Hamiltonian subject (v2)

`exact-pauli-hamiltonian@v2-candidate` contains:

- an ordered finite site set;
- a declared ordered real coefficient field: `QQ` or a real quadratic tower
  `QQ(sqrt D_1)(sqrt D_2)...` (`exact_real_field_candidate`), whose radicands
  are exactly checked to be positive non-squares so every comparison is exact;
- canonical Pauli words over `I`, `X`, `Y`, and `Z`;
- coefficients that are exact elements of the declared field; and
- a content-derived identifier over exactly those scientific coordinates.

The energy scope is no longer part of the operator: it is a coordinate of
each piece of evidence.  Model family, geometry, boundary, parameters,
provenance, and the optional `model_binding` (mirroring the `lattice_numerics`
`model_source` block: source kind, model id or `repo://` URI, model snapshot
hash, exact model parameters) remain annotations outside the identity.  Site
labels are identity-bearing, the declared field is identity-bearing even when
every coefficient is rational, and floating-point values are rejected
everywhere.  The operator convention is Pauli matrices, not spin operators.

The common constructor surface is unchanged (Heisenberg, J1--J2,
transverse-field Ising, XY, XXZ, Kitaev honeycomb, toric code,
cluster/stabilizer, explicit exchange graphs).  The fields needed by the
repository's examples are provided by name: `QQ(sqrt 2)` (checkerboard
`t' = 1/(2 + sqrt 2)` and the `pi/4` phase), `QQ(sqrt 5)` (Fibonacci scales,
`cos(2 pi/5)`), `QQ(sqrt 5)(sqrt(10 + 2 sqrt 5))` (`sin(2 pi/5)`, the
`phi = 0.4 pi` Haldane hopping), and `QQ(sqrt 5)(sqrt phi)` (unitary Fibonacci
`F`-symbols).  Qudit local spaces and infinite bosonic Fock spaces remain out
of scope.

## Fermions by exact Jordan--Wigner

`fermion_hamiltonian_candidate.py` presents a finite spinless-fermion operator
as CAR monomials with complex coefficients over the declared field
(`exact-fermion-hamiltonian@v1-candidate`) and compiles it losslessly to the
Pauli subject under the convention `jordan-wigner-z-string@v1`:
`c_j = Z_0 ... Z_{j-1} (X_j + i Y_j)/2`, occupied state `Z = -1`,
`n_j = (I - Z_j)/2`.  The mode order is identity-bearing.  Hermiticity is
decided on the exact Pauli image.  The local proof of the anticommutation
relations is recorded in the module docstring, and the focused test replays
them symbolically for up to four modes and cross-checks the full spectrum
against an independent occupation-basis construction with explicit CAR signs.
A `jordan-wigner-representation@v1-candidate` record binds the fermionic and
Pauli identifiers, and `replay_jordan_wigner` recompiles the image.  Under this
convention the fermion number is exactly the sector number operator below.

## Energy scopes and sector bounds

Two scopes are released:

- `global-ground-energy`: no constraint operators.
- `u1-number-sector`: `N_hat = sum_s (I - Z_s)/2` over declared sites equals a
  fixed `particle_number`.  The problem compiler emits one constraint operator
  `C = N_hat - N I`, which vanishes identically on the sector, and the dual
  gains a free real multiplier `mu`:

  ```text
  H - L I - mu C = sum_b v_b^dagger G_b v_b,   G_b Hermitian PSD.
  ```

  For every sector state `<C> = 0`, so `<H> >= L`.  The compiler additionally
  requires `[H, N_hat] = 0` exactly (replayed by Pauli-sum commutation), so the
  sector is an invariant subspace and `L` bounds the sector ground eigenvalue;
  a Hamiltonian that does not conserve the number fails closed.  Sector upper
  witnesses must lie in the sector, and a bracket requires both sides in one
  scope.  Hard-core bosons at fixed filling and Jordan--Wigner fermions at
  fixed particle number are the intended consumers.

An optional `number_localizing: true` problem field adds all `C Z_i` for
counted sites. The default omits that field and preserves legacy problem
bytes. These Hermitian operators annihilate every vector in the declared
sector because `[C,Z_i]=0`; they need not commute with H. They imply
`<C n_i>=0`, `sum_{j != i}<n_i n_j>=(N0-1)<n_i>` and `<C^2>=0`.
The compiler and exact verifier reconstruct the complete list from the scope;
caller-supplied arbitrary equalities are not accepted.

An optional `number_hopping_localizing` algebra selector additionally emits
`C B` for both Hermitian quadratures of every hopping between counted sites.
It requires `number_localizing`; the profiles are `hard-core-boson` and
`jordan-wigner-fermion`. The latter retains the full intervening JW string.
Each B commutes with C, including for a subset number operator, hence C B
annihilates every sector vector. Only identically zero polynomials are omitted.
The verifier reconstructs all these constraints from the scope and profile.
This expresses number contraction identities directly instead of relying on
the PSD matrix's exactly null C direction to imply them at a numerical limit.

The occupation-pair level supplements the U(1) charge-one (or CAR-linear)
blocks with a separate neutral `{I,Z_i,Z_j,Z_i Z_j}` Gram block for EVERY
unordered pair. The four two-site occupation projectors belong to this span
and square to themselves, so their probabilities must be nonnegative in the
primal moment relaxation. This is stronger than the weight-one density
covariance matrix alone. The pair blocks can overlap in operator words but
remain independent positive cones; exact repair preserves that independence.
The level combines these blocks with number localization. It does not claim
full two-site RDM positivity, full N-representability, or hierarchy completeness.

The explicit `sdp-u1-bond-coherence` and `sdp-u1-car-bond-coherence` levels
retain the occupation-pair level and add independent four-word blocks
`{a_i,Z_j a_i,a_j,Z_i a_j}` and their adjoints on every nonzero physical
hopping bond. The exact Pauli subject determines all endpoints; the CAR
profile verifies the full intervening JW string and does not count it as
physical support. Unsupported higher-body terms are refused. All Hamiltonian
multiplicities and coefficients remain unchanged. The additional cones imply
`|<a_i^dagger a_j>|^2 <= <n_i(1-n_j)><(1-n_i)n_j>` by positivity of
`q_i=a_i(1-n_j), q_j=a_j(1-n_i)`. Their eight diagonal squares sum to exactly
`4 I` per pair; the adjoint blocks preserve the common-shift repair boundary.

The `sdp-u1-path-coherence` and `sdp-u1-car-path-coherence` levels instead
include EVERY pair at hopping-graph distance at most two. The radius is a
declared local hierarchy coordinate, not a sampled subset. Local cones still
have four words per charge, with no inter-pair Gram entries. Their count is
O(n) at fixed hopping degree, although the retained old occupation-pair
baseline already has O(n^2) separate diagonal blocks. A small torus of graph
diameter two may include every pair; this remains independent two-mode cones,
not a full-sector representation or a global quadratic D/Q/G cone. Zero
extension embeds every old certificate in the new problem. These levels
require a U(1) scope counting all sites, and remain explicit CLI choices.

The `sdp-u1-star-coherence` and `sdp-u1-car-star-coherence` levels retain
the entire path-coherence level and couple all bonds incident to each
physical hopping center j. The new minus block is
`{a_j} union {a_i, Z_j a_i, Z_i a_j : i adjacent to j}`, with its adjoint
plus block. All neighbors enter, without sampling. Cross-products between
different incident bonds introduce conditional three-site correlations absent
from independent pair cones. A degree-d center has `1+3d` words per charge;
the two diagonal sums total `(1+3d) I`. Degree-zero centers add nothing and
degree-one stars are exactly the existing pair cone, so these duplicates are
omitted. At fixed hopping degree the added cone count is O(n), with bounded
cone sizes; the old occupation-pair baseline remains O(n^2). This does not
introduce a full local-cluster operator algebra, global quadratic D/Q/G
blocks, or a fixed-particle-sector basis. Exact zero extension preserves all
old certificates. CAR prefixes remain algebraic strings, not physical stars.

The explicit `sdp-u1-particle-degree-2` and `sdp-u1-car-degree-2` levels
include I, all single creation/annihilation operators, all densities, and all
distinct-mode quadratic products. They retain the full two-particle,
two-hole and particle-hole Gram blocks (D/Q/G), including coherences between
different pairs, and the number/hopping localizers above. The basis has
`2 n^2+n+1` words for n modes, with charge-block sizes
`n(n-1)/2, n, n^2+1, n, n(n-1)/2`. This degree is fixed independently of
particle number and total system size; no full-sector basis or ED input is
used. In the fermionic profile the quadratic words contain JW strings
between endpoints; replacing them by endpoint-only operators would change
the algebra. The hard-core profile is contained in full Pauli weight two,
but the new localizers can improve numerical conditioning and dual attainment.
There is no claim that fixed degree two reaches a prescribed precision for
arbitrary fillings or models. A six-site N=3 control exercises the same degree
outside the two-particle case.

## SDP problem and exact certificate

`sdp-ground-energy-problem@v2-candidate` encodes the Hermitian Pauli
sum-of-Hermitian-squares dual with subspace multipliers

```text
maximize L
subject to H - L I - sum_k mu_k C_k = sum_b v_b^dagger G_b v_b
           G_b = A_b + i B_b is Hermitian positive semidefinite.
```

Every `v_b` is an explicit finite list of operator words. Ordinarily these are
Hermitian Pauli words. In the U(1)-graded policy they use `I`, `Z`,
`+ = (X-iY)/2`, and `- = (X+iY)/2` on numbered sites. The Gram matrices live
over the declared field: `A_b` is symmetric and `B_b` antisymmetric. For
ordinary Pauli words, each `A[r][c]` contributes the anticommutator and each
`B[r][c]` contributes `i` times the commutator. For charge words the compiler
expands `Q_r^dagger Q_c` exactly into Pauli words. Every compiled equation is
real and carries one coefficient per multiplier. The Hermitian form is the
relaxation the cited construction actually uses; a real-symmetric-only form
could not certify `Y >= -I` from `{X, Z}`.

Ordinary charge-word products use the complete exact one-site multiplication
table before tensor expansion. Every resulting Pauli coefficient is a dyadic
number times a power of i; no coefficient or equation is sampled. The same
kernel accelerates Hermitian matrix expansion after checking its symmetry
exactly. Non-Hermitian inputs and Hamiltonian-dependent optimality forms retain
the general expansion. Full operator replay still derives the polynomial from
the declared bases and Gram matrices without reading the compiled coefficient
rows; the shared local kernel does not constitute algorithmic independence.
Qualification requires exhaustive small-word products, nonsolution matrix
expansions, frozen complete problem bytes, and retained exact receipt replay.

The basis is part of the mathematical relaxation proposition, never an
operational limit. Five policies are named explicitly:

- `identity-and-hamiltonian-support`: the identity word plus the Hamiltonian
  and constraint-operator supports in one block (the default);
- `pauli-weight-bounded`: the single block of every Pauli word of weight at
  most `pauli_weight_max`, the SOHS level in the Pauli-word hierarchy;
- `u1-charge-graded-pauli-weight-bounded`: the same weight-bounded operator
  vector space after an invertible exact Pauli-to-ladder basis change, split
  into one PSD block for each adjoint charge;
- `u1-charge-graded-caller-explicit-gram-bases`: caller-supplied ladder/CAR
  words, with every block required to have one adjoint charge and with an exact
  invertible change to the induced Pauli span checked by the proposer;
- `caller-explicit-gram-bases`: any explicit list of blocks.

The U(1) policy does **not** restrict the Gram basis to number-conserving
operators. It retains all charge sectors: a charge-`q` word appears in the
charge-`q` block, and `v_q^dagger G_q v_q` is number conserving. Exact U(1)
twirling removes only Gram entries between unequal charges. Thus it is a
lossless representation of the same finite weight-bounded Pauli relaxation,
not a quotient by the fixed-number Hilbert space. The explicit charge-graded
policy is different: its declared operator span can be a genuinely
CAR-informed finite relaxation.  For the spinless-fermion comparison its
charge-minus and charge-plus blocks are the Jordan--Wigner images of all
single-mode annihilation and creation operators, while the neutral block is
the identity and all on-site `Z` words.  Gram products therefore express every
quadratic hopping and density-density term without replacing fermions by
local hard-core bosons. The 8-site hard-core-boson weight-two basis still has
277 words, but its
single 277-word PSD cone becomes blocks of sizes `28, 64, 93, 64, 28`.

Global U(1) grading counts every site and requires exact full-site number
conservation. It introduces no sector equation; number localization still
requires a declared number sector. Its charge words use I/Z/+/- everywhere.
This allows global SU(2) multiplicity reduction to retain the original
charge blocks, sharing one matrix among all magnetic components of each
operator irrep. Every support must contain its full spin-one tensor product,
and every magnetic component and multiplicity is accounted for.

The joint translation option projects all highest-weight multiplicities onto
every lattice character and applies each exact linear combination to every
magnetic descendant. Site permutations commute with the spin ladders.
Independent projected columns are selected by exact elimination within
support orbits; both nonreal momenta retain complete Hermitian matrices.
The implementation checks translation invariance, exact character actions
and the full operator dimension. Its selected domain is a rational global
Hamiltonian, one shared ordinary block per charge, and translation orders
dividing twelve. Character coefficients lie in QQ(sqrt(3),i); transformed
coefficient rows cancel exactly before conversion to floating point.
All original coefficient equations remain in the problem and full replay.
Assembly streams each congruence contribution into these equations using
separate rational/radical integer components and a common denominator.
Cancellation uses arbitrary precision integers before float conversion;
the complete intermediate map of original Gram entries is not materialized.
For the global profile, exact signed Pauli-row orbits under
proper signed axis permutations and lattice translations further compress
the numerical equations. These actions preserve every qualified joint Gram
polynomial. A negative stabilizer, or an absent word in the complete original
coefficient table, proves its whole orbit zero. Other orbits are accumulated
with signs and divided by their full cardinality. Every original row and its
exact right-hand side is checked and accounted for; the original problem and
certificate replay retain all equations. No threshold selects an equation.
When scalar free operators are present, each is first averaged over the same
translation group with an exact lift to the original operator list. Every
averaged operator column is checked exactly against every signed row identity,
including proved-zero rows, before numerical folding. Exact rational column
elimination selects a complete independent free-operator span and scales each
retained operator by its largest exact coefficient; its original multiplier
lift is composed with the translation lift. No numerical rank threshold
selects a multiplier. SU(2) Gram invariance
alone never authorizes dropping a free-operator equation.

The `sdp-su2-connected-triples`, `sdp-su2-connected-plaquettes` and
`sdp-su2-weight-3` comparison profiles use this global proposal. For a supplied
number scope, the numerical Gram proposal is injected with zero sector
multipliers into the original-scope problem before ordinary exact correction,
repair and verification. The returned certificate therefore states that
original scope explicitly. A global bound is valid on every sector;
equality of global and minimal-|Sz| ground energies additionally uses the
Heisenberg model's exact SU(2) multiplet argument. No singlet selection or
fixed-level accuracy guarantee is imposed.

The `sdp-su2-weight-3-scalar-optimality` proposal adds ground-state optimality
on every scalar spin-pair probe `Q_ij = ZZ + 2(+-) + 2(-+)`. The canonical
D block retains all `3*binomial(n,2)` ambient neutral ladder words. The
numerical proposal explicitly restricts this block to the `binomial(n,2)`
independent scalar-pair columns; `scalar_ground_probes` is a search control,
not a lossless reduction of the unrestricted ambient D problem. Spin acts
trivially on these columns and translations permute all pairs, so the joint
character reduction and signed equation compression remain exact within the
declared proposal span. Every ambient D cross-entry and coefficient row
remains available to full exact correction and verification.

Each ambient probe is two-local and number preserving. For two-local H,
every D entry is at most five-local, inside the ordinary full weight-three
Gram-product span. The original-sector lift retains the SAME D block and
adds only zero sector multipliers; every ambient probe is valid for ground
optimality in that sector. It refuses unexplained global free multipliers.
The full ordinary weight-three hierarchy and this scalar proposal restriction
are explicit choices, with no ground spin, ED input or accuracy guarantee.

`sdp-su2-weight-3-plaquette-optimality` retains that complete ordinary
weight-three span and global scalar-pair D block, then adds one local D block
on every four-cycle support of the exact nonzero bond graph. Each block has
all 69 nonidentity neutral ladder words; the numerical proposal explicitly
selects all 13 independent SU(2) scalars. Exact spin-zero templates on each
support generate six pair channels, four three-site chirality channels and
three four-site contraction channels. Hermitian complex multiplicities retain
every cross term. These are scalar probes, not a claimed SU(2) decomposition
of the unrestricted neutral ambient space. Local probes need not individually
be Hermitian; a phase change of a chirality channel preserves its Gram span.

Translations share local cones only after averaging every support-stabilizer
image with its exact positive rational weight. Every ambient equation is
retained in the original-sector certificate. For two-local H, a local D entry
on four sites involves at most five sites, already inside the ordinary
weight-three product span. The nine-site square has nine such supports and
one shared 13-dimensional local cone. Missing ambient words, duplicate local
blocks and incomplete translated block families are rejected. This is a
nested enrichment of the scalar-pair proposal, with no accuracy guarantee.

`sdp-su2-weight-3-stationary-optimality` adds exact closure and a quotient of
the conserved scalar-pair directions. For rational couplings, all pair probes
`Q_ij=XX+YY+ZZ` enter the complete rational linear system `[H,K]=0`.
Its full nullspace gives independent Hermitian conserved combinations K;
every resulting commutator is replayed exactly. No many-body state or energy
reference enters this construction. For each K and every Q, the Hermitian
stationarity probes `A=i[K,Q]` and `B={K,Q}` supply both cross terms:
`Herm D(K,Q)=-i[H,A]/4` and `ImHerm D(K,Q)=-i[H,B]/4`.
Each required free operator is checked for exact presence before quotienting.
Two-local K and Q produce probes of support at most four and stationarity
terms of support at most five, within the ordinary weight-three product span.

Since `[H,K]=0`, the entire conserved D subblock is identically zero. An exact
invertible change of probe basis exposes it; its complementary principal Gram
is PSD and all removed cross terms are absorbed by the checked free operators.
Conversely the quotient injects with zero conserved rows and columns. Exact
pivot columns choose a complete complement before any floating conversion.
The current qualified translation domain requires all conserved directions
to lie in the trivial character; unsupported conserved characters are rejected.
Empty quotient cones retain the full original ambient zero-Gram dimensions.
This is a lossless quotient after the declared free-operator closure, not a
numerical cutoff on small eigenvalues. The global-to-sector lift retains the
identical stationarity operators and multiplier values, and adds only zero
number-scope multipliers. The nine-site model has two conserved pair-scalar
directions. No claim that these exhaust every source of numerical conditioning
or suffice for the target precision follows from that count.

The compiler emits every coefficient-matching equation after exact reduction
in the Pauli algebra and rejects a basis that cannot represent some
Hamiltonian term at all.  The declared policy and the declared scope are
proposition coordinates: the same words under a different policy or scope form
a distinct problem with a distinct identifier.

The optional `sparse_multipliers: true` encoding replaces each row's dense
`multiplier_coefficients` array by sorted nonzero `multiplier_terms`, containing
the exact `operator` index and field `coefficient`. Absent indices mean exactly
zero, not unknown or numerically small. Every multiplier variable, Gram term
and coefficient equation remains; no equation set is clipped. Full exact
regeneration rejects missing nonzeros, explicit zeros, duplicate/invalid
indices, and mixed encodings. Legacy documents without the flag retain
byte-identical dense encoding. Expanding a sparse body recovers its dense
body exactly; the encoding flag and resulting problem identity differ.
The numerical compiler and affine repair consume either representation, and
their matched controls retain identical Gram matrices and lower bounds.
`--sparse-multipliers` exposes this lossless storage option for the shared,
connected and quadratic comparison levels. This avoids allocating and hashing
millions of repeated exact zero scalar objects in particle-sector problems;
it does not strengthen their mathematical relaxation.

`sdp-dual-certificate@v2-candidate` supplies an exact lower bound, one exact
multiplier per constraint operator, and one exact Hermitian Gram matrix per
block (explicit zeros mandatory).  The independent replayer:

1. revalidates the Hamiltonian, the scope, its invariance, and reconstructs the
   SDP equations from the Hamiltonian, scope, and bases;
2. checks exact symmetry/antisymmetry and positive semidefiniteness of every
   `A + iB` through rigorous complex Schur intervals, with complete exact
   real-embedding elimination over the declared ordered field as fallback;
3. expands every ordered Gram entry through exact Pauli multiplication using
   only the matrices and basis words; and
4. requires literal coefficient equality with `H - L I - sum_k mu_k C_k`,
   including a zero imaginary coefficient on every word.

The always-available termwise certificate bounds `H' = H - sum_k mu_k C_k` by
`c_I - sum_P |c_P|`.  It is tight exactly when the Pauli words of `H'` share a
common eigenvector on which every coefficient takes its favourable sign
(consistent commuting stabilizer models such as the toric code) and is loose
otherwise, including for projectors that are not Pauli-diagonal: for
`P = (I + (X + Z)/sqrt 2)/2` the ground energy is `0` while the termwise bound
is `1/2 - 1/sqrt 2`.

Dense exact PSD checks first try integer-interval Schur elimination at 128
and 256 fractional bits. Every field entry has a rigorously outward-rounded
dyadic enclosure: rational leaves use integer floor/ceiling division, and
positive tower radicals use integer square roots. Every Schur update encloses
the exact update; a strictly positive lower pivot permits elimination.
All positive pivots prove positive definiteness, while a negative upper
diagonal after positive pivots refutes semidefiniteness. An interval containing
zero gives no verdict. Inconclusive cases always continue to complete exact
fraction-free elimination, including singular PSD and arbitrarily small
negative eigenvalues. Thus these bit counts are acceleration parameters, not
tolerances in a scientific acceptance test. No numerical eigenvalue enters
the replayer. Qualification controls compare the interval path with the
retained exact elimination, test rational and quadratic-tower Gram matrices,
and cover singular and unresolved near-boundary inputs.

After exact direct-sum and diagonal-unitary real-gauge checks, mixed complex
matrices of dimension at least 12 use complex interval Schur complements
directly. For a positive real pivot, the update product is
`(x+iy)(u-iv)=(xu+yv)+i(yu-xv)`. Both components use outward integer product
and quotient bounds; diagonal products use squared-interval bounds and the
imaginary diagonal stays exactly zero. Simultaneous row/column permutations
and conjugate interval mirroring preserve the enclosure. This avoids doubling
the matrix dimension. An inconclusive result at both precisions falls back
to the complete real embedding. Progress exposes start, exact entry count,
pivot count and return decision/time; observer failure cannot change a verdict.
Independent controls compare with complete real fraction-free elimination,
including mixed complex rank-one PSD and a negative perturbation of size
`2^-300`. An algebraic hopping proposal retains identical certificate, receipt
and repair-log bytes. A deterministic diagonally dominant 180-dimensional
complex control took 2.372 seconds versus 6.317 seconds for its 360-dimensional
real embedding; this is a kernel measurement, not a whole-model speed claim.

The ordinary Gram coefficient compiler uses QQ for the basis-operator products even
when H has algebraic hopping coefficients: Pauli/ladder multiplication has
rational-complex coefficients independently of H's field. H, the constraint
coefficients and the certificate remain in their original exact field. The
retained eight-site honeycomb D/Q/G problem was reproduced byte for byte with
this kernel, including every coefficient equation and its problem identifier.

## Ground-state optimality and continuous SU(2)

The opt-in `ground_state_optimality` problem field extends the proof, not the
Hamiltonian or a solver stopping tolerance. Legacy documents without it retain
their formulation and bytes. New documents use
`hermitian-pauli-ground-state-optimality-dual` and retain:

- Explicit Hermitian Pauli probes A for the equations `<i[H,A]>=0`. Each
  resulting nonzero commutator has the role
  `vanishes-in-energy-eigenstate-expectation`, distinct from an operator that
  annihilates an entire number sector. Only exactly zero commutators are
  omitted; their original probes remain in the problem. The compiler and
  validator reconstruct these equations from the original H.
- Explicit PSD probe bases Q and the boundary `psd_block_start` after ordinary
  SOHS blocks. Every subsequent block is marked
  `quadratic_form=ground-state-local-optimality`. Its operator matrix is
  `D_rc=(Q_r^dag[H,Q_c]+[Q_r^dag,H]Q_c)/2`.

For a ground eigenvector of energy E0, `<D_rc>=<Q_r^dag(H-E0)Q_c>` is PSD.
For a sector ground state this requires every Q to preserve the sector;
the exact number-commutator check enforces that condition. Charged creation
or annihilation probes are rejected here, though they remain valid in
ordinary SOHS blocks. D is not an operator-valued PSD matrix on all states.
The certificate identity is
`H-L-sum(mu C)-sum(lambda i[H,A])=ordinary SOHS+sum(G_rc D_rc)` with every
Gram/multiplier matrix PSD. Taking the ground expectation proves E0>=L.
There is no assumed ground energy, spin, frustration-free condition, or ED
input. Gram coefficients for D inherit H's exact coefficient field.

The numerical repair freezes exactly PSD rationalized D multipliers first,
then absorbs their complete operator expansion in the ordinary SOHS affine
projection. It does not treat a shift of D's Gram as a scalar identity shift.
An offset outside the declared repair span is an operational failure, never
an omitted equation or accepted bound. Original-H stationarity is retained
through the U(1) basis change; graded stationarity is limited to exactly
number-neutral constraints. Final replay checks the original matrices and
the complete Pauli identity independently of compiled coefficient rows.

Translation assembly for nonbinary rational or algebraic D coefficients reads
the original exact coefficient rows. It cancels in `F+F sqrt(3)` for the
supported Fourier characters, reducing in F first when sqrt(3) already belongs
to H's field. A coefficient such as 1/6 no longer forces floating assembly.
Other Fourier-character fields retain their explicitly untrusted fallback.

`sdp_su2_reduction_candidate.py` decomposes each declared Pauli support into
all adjoint spin-one tensor-product irreps. Exact rational highest-weight
kernels and complete ladder chains retain every multiplicity and magnetic
component. For `q_r=ad(S_-)^r h/r!`, an invariant Gram is
`sum_r q_r^dag G_J q_r/binom(2J,r)`. All `G_J` are unrestricted Hermitian
PSD multiplicity matrices; coefficient cancellation is exact before floating
normalization. Highest-weight dimensions and ladder identities are replayed.
This is continuous SU(2), not just spin-axis permutations or an assumption of
a singlet. Rotationally incomplete spans, non-SU(2) H, fixed-Sz scopes, and
non-scalar constraint lists are outside this implementation's qualified
reduction domain and are rejected. Full constraint multiplets, a simultaneous
translation/SU(2) decomposition, and a separate antiunitary reduction of the
multiplicity blocks are not yet implemented. Final certificates reconstruct
the original Gram coordinates; exact zero-pattern direct sums accelerate
their PSD replay without numerical thresholds.

The comparison profiles are explicit:

- `sdp-su2-triangle`: global energy, the same Pauli span as the old
  triangle-augmented basis. Its 514 words on 3x3 decompose into multiplicities
  43,63,48,6 at J=0,1,2,3; `(2J+1)`-weighted dimensions sum to 514.
- `sdp-su2-triangle-stationary` adds scalar chirality probes on every connected
  triple. `sdp-su2-triangle-optimality` also adds every bond's 15 nonidentity
  two-site Pauli probes, decomposed into multiplicities 1,3,1 at J=0,1,2.
- `sdp-u1-triangle-optimality` keeps the old number-localized triangle level
  and adds the same stationarity plus each bond's five nonidentity neutral
  probes `Z_i,Z_j,Z_i Z_j,+_i -_j,-_i +_j`. It can retain translations and
  the real-Gram reduction; it does not change the original sector.
- `sdp-u1-star-optimality` and `sdp-u1-car-star-optimality` keep the old star
  levels. They add every site's density and both hopping quadratures on
  every hopping bond as stationarity probes, plus `{Z_i,Z_j}` PSD probes on
  every hopping bond. CAR quadratures keep complete Jordan--Wigner strings.

Probe support is bounded and selection is complete within each named profile;
no full-system or full-sector operator basis is used. The global triangle
span grows polynomially at fixed degree. Symmetry reduction alone preserves
the optimum; optimality constraints can strengthen a finite relaxation but
do not promise an absolute total-energy gap of `1e-4`. U(1) and global SU(2)
levels must be compared separately: for SU(2)-invariant spin-half H, minimal
|Sz| contains a member of every spin multiplet, hence the true ground energies
coincide, but their truncated SDP optima need not.
The [QMBCertify audit and bounded comparison](../reports/2026-09-05-ground-optimality-su2.md)
records the actual results, including the unchanged best Heisenberg incumbent
and the exact-field Fourier follow-up. Implementation is not a `1e-4`
precision result.

## Numerical proposer

The optional `sdp-u1-triangle-weight-3` comparison level retains every
weight-at-most-two operator and adds every three-site `Z/+/-` word on every
triangle of the exact Hamiltonian's two-site support graph. Equal charges are
grouped globally, including all cross-products. Thus it contains the former
weight-two relaxation but is not the full weight-three level. On the 3x3
periodic Heisenberg rectangle, the six triangles are its three rows and three
columns; the basis has 514 words in blocks `6,54,117,160,117,54,6`. No ground
total-spin assumption or ED-derived constraint enters the selection.
The [nine-spin triangle experiment](../reports/2026-09-05-heisenberg-triangle-sos.md)
records the matched numerical proposals and exactly certified improvements.

The explicit `sdp-u1-triangle-corners` level retains the entire triangle
basis and adds separate full three-site charge-graded cones on every open
two-bond wedge in the exact hopping support graph. Exact spin SU(2) invariance
is checked, but no isotropic-state expectation or global-spin selection is
imposed. Triangles are excluded from the added local list because their span
is already present. On the 3x3 torus this adds all 36 corner triples, each
with 64 words in seven charge blocks, largest size 20. Translations share
these local cones rather than joining them to the global charge blocks.
The cluster size stays three; this is not a full global weight-three basis.
Zero extension proves inclusion of the previous relaxation. The full-site
U(1) scope is required, and the checked real-Gram reduction is enabled by
default as for the original triangle level.

The opt-in `sdp-u1-connected-triples` level instead joins the complete
weight-two span and every connected triple into one shared block per charge.
The triple supports are every pair of incident hopping edges, including
triangles and open corners. `sdp-u1-connected-plaquettes` additionally includes
all four-vertex supports containing a four-cycle of that exact graph, with
every nonidentity Pauli/ladder word on each support. These spans have 1,486
and 2,215 words on the 3x3 Heisenberg torus. No nonlocal triple is added unless
it has the declared graph support. At fixed graph degree and support size the
added words scale linearly with sites, above the retained quadratic baseline;
the shared Gram matrices and their cross-products still grow polynomially.
Both levels preserve the full-site number sector and admit the existing
translation and real-Gram reductions. They do not impose a singlet state or
change the fixed-Sz problem into a global SU(2) relaxation.

The opt-in `sdp-u1-shared-particle` and `sdp-u1-car-shared-particle` levels
join the quadratic D/Q/G span, all occupation-pair words, and all distance-two
conditional hopping words into one block per charge. Every previous star
span is contained. Full number/hopping localizers remain. The CAR variant
keeps exact JW strings; a string's length is not physical support size. On a
diameter-two hard-core graph the span happens to equal full Pauli weight two,
not the complete system algebra. The basis is independent of particle number;
low-particle-number tests can be unusually easy and cannot establish accuracy
at larger or fixed-density systems.

The opt-in `sdp-u1-shared-particle-density-3` and `-density-4` levels
(also with the `sdp-u1-car-` prefix) retain that entire shared span and add
every product of up to three or four distinct Z operators to its neutral
Gram block. The integer density degree is independent of particle number.
These are nested density hierarchies, not complete Pauli weight-three/four
hierarchies: all former certificates inject by zero extension while the new
cross entries correlate higher density products with the retained hopping
operators. All number/hopping localizers and original Hamiltonian terms
remain. Translation acts on the complete selected span, including the CAR
signs of the old words. On twelve hard-core sites the spans have 851 and
1,346 words, versus 631 at degree two. No sector states or ED data select
the words, and inclusion alone implies no fixed-level accuracy guarantee.

The `sdp-u1-shared-particle-optimality` and
`sdp-u1-car-shared-particle-optimality` variants keep those same ordinary
charge blocks and number/hopping localizers, add the declared density and
hopping stationarity probes, and use one ground-state optimality matrix
`D[Q]` on `Q = {Z_i: every counted site i}`. This n-dimensional probe span
contains every previous two-density bond span. Embedding and summing bond
dual PSD matrices in this common span exactly reproduces the old D expansion;
the new cross-bond entries can strengthen the relaxation. All probes preserve
N. This is positivity in a sector ground state, not operator positivity on
all states, and not a full occupation-sector or full n-site operator basis.
Only the extra density-perturbation subspace is complete here; these variants
do not claim all ground-state optimality constraints. Translation reduction
retains the whole D matrix, including its complex entries. Focused controls
replay old/new D expansions for arbitrary PSD bond multipliers, compare
reduced and unreduced boson/CAR solves, and replay the final certificate.

The hard-core-only `sdp-u1-shared-hopping-optimality` profile uses the complete
ordinary weight-two charge span and retains the shared density D block.
It adds the full 19-dimensional nonidentity neutral I/Z/+/- span on every
connected three-site support of the exact hopping graph. Each two-local
Hamiltonian term that contributes to a probe commutator intersects that
support, so every D entry has support at most four. It therefore lies in
the complete ordinary weight-two Gram-product span used for affine repair.
The old ordinary and D matrices inject by zero extension, and all original
stationarity/number localizers remain. All added probes preserve number;
CAR and Hamiltonians with support above two are rejected for this profile.
The nested `sdp-u1-shared-bare-hopping-optimality` profile first uses the nine
probes `{Z_i,Z_j,Z_k}` and all six directed hopping words on each same triple.
It retains every triple and the global density D block; zero extension
embeds it in the 19-probe level. The smaller level explicitly omits density
products and density-dressed hopping from its declared D probe span, without
omitting any equation or cross-entry of that span. It has 1,992 D probes on
twelve sites and supplies a cheaper first strengthening, not the full neutral
three-site span or an accuracy guarantee.
The compiler and independent coefficient-table-free Gram replay each reuse
exact single-probe commutators within a call. No partial commutator state is
persisted, and every D cross-entry remains in compilation and replay.

These are genuine strengthenings, not lossless block reductions. For every
old block b, its word-injection matrix P_b embeds its Gram G_b in the new
charge block. The sum `sum_b P_b G_b P_b^dagger` is PSD and reproduces all old
polynomial coefficients, even when words overlap. This proves inclusion;
the shared cross-entries need not be sums of independently supported blocks.
Focused controls replay this injection exactly and compare reduced/unreduced
solves for spin, hard-core and CAR examples. No level is declared to reach
`1e-4` before its own numerical solve and exact certificate are retained.

`--real-gram` is a separate lossless numerical reduction. It requires the
Hamiltonian to be real in the computational basis, checked exactly by even
Pauli-Y parity, and each sector constraint to have definite conjugation parity.
Each basis word is first multiplied
by `i^(Y-count mod 2)` to make it real; the charge ladders are already real.
Complex conjugation preserves the identity and PSD, so averaging in this
phased basis permits an `n x n` real cone instead of a `2n x 2n` embedding.
The proposal inverts the diagonal unitary gauge and retains every coefficient
equation; the original Gram matrices can have imaginary entries. Multipliers
of conjugation-odd constraints average to zero and are fixed exactly to zero
in the proposal. Non-real H or mixed-parity constraints are refused. The exact PSD checker independently reconstructs
a consistent real/imaginary phase gauge when one exists, otherwise uses the
complete real embedding. Both paths decide the same exact PSD proposition;
neither drops matrix entries. Document formats are unchanged. The reduction
is a recorded proposal control, not a relaxation-strength claim.
The triangle comparison level enables this reduction automatically when H is
real; other levels retain their former default unless `--real-gram` is given.

`--translation-shape LxxLy` (or `LxxLyx(cell sites)`) optionally splits
each Gram space into momentum subspaces with the declared ordinal site order
`cell_sites*(x+Lx*y)+sublattice`. Before constructing numerical congruences it
checks exact H invariance, invariance of the counted site set, closure of the
signed constraint list, and closure of the Gram block FAMILY under the complete
finite translation group. Orbit stabilizers decide compatible characters by
integer arithmetic; their dimensions must account for the entire basis.
Complex Hamiltonians retain every complex momentum separately. Real problems
use real paired-momentum subspaces, retaining an unrestricted real cone on
each pair: this contains every translation-invariant Gram and is a subset
of the original PSD cone, so conjugation/group averaging proves equality of
the optima. Every original coefficient equation remains accounted for. Numerical Fourier entries
remain untrusted; reconstruction, exact repair and complete replay use the
original declared Gram matrices. Translation-equivalent local blocks share
one representative PSD matrix, transported by signed coset representatives;
they are never combined into a larger cone. Every invariant Gram family has
this form, and every reconstructed block is PSD. Together with averaging of
the original problem, this proves equality of the optimum. Full coefficient
matching remains mandatory even when a representative has a nontrivial
stabilizer and its shared variable is not itself stabilizer-averaged.

For complex qubit translations whose exponent divides 12, the exact assembly
path additionally sums every local stabilizer image of the shared cone. This
makes every reconstructed Gram family invariant; the common positive group
factor is absorbed by the free PSD variable. It averages each free constraint
operator over the same frozen translation group, retains all distinct nonzero
averages up to sign, and records their lift to the original signed operator
list. This spans exactly the invariant part of the original multiplier space,
including dependent or repeated operators. Each complete Pauli equation orbit
then has identical coefficients, bound coefficient and exact RHS, so one
representative suffices. Missing orbit members or inconsistent RHS values are
rejected. No numerical threshold selects equations. All original multipliers
and Grams are reconstructed before ordinary exact repair and replay. The
fallback floating, real-Gram and CAR routes retain their full equations.
Four-site rational and algebraic controls compare every same-column equation,
every lifted operator coefficient, generic complex Gram invariance under a
nontrivial local stabilizer, full/reduced objectives and complete certificates.

`--translation-algebra qubit|fermion` explicitly selects qubit-site or CAR
mode permutations. The latter maps every Pauli/ladder word with exact JW
signs, using the identity `b_i = (prod_{j<i} Z_j) c_i`, without enumerating
any occupation-sector basis. Signed stabilizer characters are included in
the Fourier decomposition. A four-mode control checks every Pauli/ladder
word under all 24 permutations against an independent Fock-sign unitary;
numerical controls check shared local cones, signed pair stabilizers and
exact certificates. No reflection symmetry is assumed from a lattice label,
and opposite momenta are not identified for a chiral Hamiltonian.

For translation groups whose exponent divides 12, Fourier coefficient
matching retains its existing exact arithmetic path. The optional
`--real-momentum-irreps` refinement requires real Gram coordinates and an
exactly validated translation action. Within each non-self-conjugate momentum
pair the cosine/sine columns are ordered `c0,s0,c1,s1,...`. Instead of an
unrestricted real symmetric matrix on this 2m-dimensional space, the proposer
uses the complete Hermitian m-dimensional multiplicity K, with realification
`R(K)[even,even]=R(K)[odd,odd]=Re K`,
`R(K)[even,odd]=-Im K`, `R(K)[odd,even]=Im K`.
This is the full real commutant of that character pair and is PSD exactly when
K is PSD. Complex imaginary multiplicities are retained. Group averaging
proves equality of optima with the former unrestricted-pair relaxation.
Self-conjugate momenta and translated local cones retain real PSD variables.
An exact integer packed-coordinate map is composed before Fourier cancellation;
the complete original coefficient row set and exact certificate replay remain.
This reduces redundant variables, not the declared operator span or hierarchy.
The option is separate from continuous SU(2) reduction. Focused controls check
integer realification/factorization, all imaginary directions, matched
old/new solves at cyclic orders 3,4,6, exact certificates and invalid options.

For translation groups whose exponent divides 12, Fourier coefficient
matching is assembled as rational plus sqrt(3) times rational. Characters
are initially unnormalized, so no orbit-normalization radicals enter the
exact map. The rational Gram system and
both Fourier components are multiplied with exact integer accumulation,
after checking binary representability and an int64 no-overflow bound.
Only then are coefficients converted to solver floats and multiplied by the
positive diagonal scaling for unit-norm character columns. Reconstruction
uses the same normalized congruences. This restores numerical conditioning
without combining rounded character entries before cancellation. It is an
invertible PSD congruence, not an additional constraint. This cancels exact
zero rows; it does not threshold small coefficients, delete equations, or
infer exactness from proximity to a root of unity. Other group exponents or
unsupported arithmetic ranges use untrusted floating assembly and the same
mandatory exact certificate replay. Complex reduced cones use directly
parameterized Hermitian variables, avoiding redundant equalities between the
four blocks of a freely parameterized real embedding. A reduced cone is not
a solver-success guarantee: the 12-mode CAR control exposed an interior-point
numerical failure even after exact zero-row cancellation. First-order and
interior-point proposals remain separate, explicitly selected experiments.

Translation reduction neither changes the selected operator span nor the
energy scope. In particular it does not replace the odd Heisenberg torus's
fixed-Sz problem by a global SU(2)-averaged one: those finite relaxations
need not have equal optima, despite equality of their true ground energies.
The comparison CLI exposes `--solver`, `--solver-tolerance` and
`--solver-max-iterations`; the recorded iteration limit is passed unchanged
to the selected solver. A numerical tolerance is not a certified energy gap.
`--solver-progress` exposes native iterations without changing mathematical
controls. Exact projection phases, PSD block numbers, and completed interval
or fraction-free pivots are observable. Disconnected Python output streams
and failing exact-observer callbacks do not change certificate/receipt bytes;
the focused controls exercise observed, unobserved and failed observers.

`sdp_numerical_backend_candidate.py` is the untrusted numerical side.  It
solves the compiled relaxation with Clarabel or SCS through `cvxpy`, modelled in
vectorized form (one sparse linear system over the concatenated Gram variables,
bound, and multipliers, and one PSD embedding variable per block linked by a
sparse selection matrix, so problems with many blocks compile in memory)
(optional dependencies pinned in `requirements-sdp-solver.txt`; the exact
replayer never imports them), then

1. rationalizes every Gram variable, multiplier, and the bound with a bounded
   denominator (a `search_control`);
2. makes each ordinary-Pauli coefficient equation exact by distributing its
   residual over all its Gram variables with minimum total squared Frobenius
   norm (diagonal weight one, off-diagonal weight two), or adjusting a
   multiplier when the equation has no Gram variable; each Pauli Gram
   variable belongs to only one equation, so these corrections do not disturb
   the other rows;
3. for a U(1)-graded proposal, transforms the numerical Gram matrix to the
   ordinary Pauli basis for that affine projection and then transforms it back
   exactly and drops unequal-charge entries by U(1) twirling;
4. makes the Gram matrices exactly positive semidefinite by a diagonal shift
   whose full operator expansion is replayed and paid for by lowering the
   bound; charge blocks use a common shift within each independent
   charge-complete family because ladder words are not unitary individually;
   separate families no longer pay for the worst block's defect; and
5. hands the result to the unchanged exact replayer.

For explicit local charge bases, projection keeps charge-complete families
independent. Consecutive non-diagonal blocks close a family only when every
`+/-` completion of its support is present, with no repeated word and at most
one block per charge. Diagonal I/Z blocks remain independent. This makes
Pauli conversion and charge twirling invertible within a family; repeated
operators in different local families never become the same Gram coordinate.
Unsupported interleaved or incomplete families are refused by the proposer,
not accepted with a different relaxation. Family counts are exposed during
projection. The mathematical problem/certificate formats are unchanged.

For PSD repair, every family's diagonal sum is reconstructed from the exact
operators `Q^dagger Q` and must be a positive scalar identity. A failure to
establish this causes a proposer failure, never a scalar assumption. Only
that family's matrices receive its shift, with the exact scalar loss paid in
the lower bound. The explicit repair-iteration cap is per family, and the
repair log labels this scope; total iterations can exceed the per-family
cap. Full PSD and operator-identity replay still decide the certificate.

The opt-in `--sector-diagonal-repair` instead proves, separately for every
ordinary charge block, the exact polynomial identity
`sum_a Q_a^dagger Q_a = s_b I + sum_k alpha_bk C_k`, with `s_b >= 0`.
Only declared subspace-annihilating diagonal equalities enter this proof;
stationarity is not a sector identity. An unresolved block is refused, never
assigned a price by sampling states. Adding `epsilon I` to that Gram block
is compensated by `L <- L - epsilon s_b` and
`mu_k <- mu_k - epsilon alpha_bk`. Other charge blocks need not pay for its
defect. For the complete quadratic D/linear/G/linear/Q spans on n modes or
hard-core sites, the exact fixed-N costs are respectively
`N(N-1)/2`, `N`, `1+n+N(n-N)`, `n-N`, `(n-N)(n-N-1)/2`.
These identities hold at all allowed N, including zero-cost endpoint blocks;
no occupation-sector basis is constructed. The per-block operational cap is
labelled in the repair log. This changes certificate construction, not the
relaxation. It can also be used by retained-certificate refinement below;
the exact replayer and the acceptance conditions remain unchanged.

Exact affine residual evaluation indexes every nonzero coefficient of the
declared constraint operators by Pauli word. It does not multiply all absent
coefficients by zero in every equation, including when the input uses legacy
dense row encoding. The operator table and nonzero test are exact; no small
coefficient is thresholded. Multiplier counts must still agree. A matched
six-site pentagonal-field optimality proposal reproduces the frozen dense
evaluation's complete certificate, receipt and repair log exactly.

The proposer can also refine a fully retained charge certificate without
repeating the numerical solve. It first replays the incumbent completely.
For an explicitly requested exact search target T, subtracting
`delta=(T-L)/scalar` from every Gram diagonal and replacing L by T preserves
the polynomial identity; PSD is no longer assumed. Per-family repair then
restores PSD, followed by a full new certificate replay. The valid incumbent
is retained if the candidate is weaker. The target has no spectral or
optimality authority. This is a new certificate proposal from immutable
complete evidence, not a resume of partial solver/verifier state; original
artifacts are never modified.

Solver status and optimality are recorded but carry no authority; an
unavailable solver or a failed repair is an operational state.  On the small
controls the certified value agrees with exact diagonalization to about
`1e-6` for the two-site Heisenberg, `X + Z`, and `(X + Z)/sqrt 2` models, to
`1e-4` for the weight-two transverse-field Ising chain, and within `5e-2` for
the weight-two sector problems of a hard-core boson ring and a Jordan--Wigner
fermion chain. The ring test solves both the ordinary and U(1)-blocked forms,
checks equality of their numerical optima, and exactly replays the blocked
certificate.

## SOS versus DMRG on the example lattice models (experiment)

`sos_dmrg_comparison_candidate.py` runs both sides on ONE exact operator for each
example model family in the repository: the toric code (hu built-in, xiao DMRG),
the transverse-field Ising rectangle (hu DMRG example), the anisotropic
Heisenberg square (hu spec example), the honeycomb hard-core-boson Haldane model
at `phi = 0.4 pi` and filling one half, the checkerboard hard-core-boson model at
`phi = pi/4` and filling one quarter, and the honeycomb spinless fermion at
filling one third through Jordan--Wigner.  The lattice geometries follow the
`lattice_contract` support classes literally (`GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY`
on small tori).

* SOS side: `auto` selects a structural route using exact operator symmetries
  and complete dimensions, independently of numerical references or model
  names. Small rational SU(2)-invariant operators use spectral algebra with
  a positive SOS multiplier when the complete `4^n` Pauli word count fits the
  selection budget. Small fixed-number hard-core sectors use complete particle
  SOS when supported and `binomial(n,N)` fits its budget. These are distinct
  proof families, not ordinary local SDP convergence.
  Commuting operators use termwise certificates. Fixed-number fermions use
  degree-two CAR with sparse multipliers and checked translations within the
  basis budget, or the cheaper CAR/occupation-pair level. Other operators use
  affordable number-localized or parity-graded Pauli hierarchies; a basis
  budget too small even for those selects an explicit termwise bound.
  The selected Heisenberg minimal-`|Sz|` scope contains a global ground-state
  representative by exact SU(2) invariance. A general model's sector has no
  such inferred global meaning. Selection budgets choose complete methods;
  they never truncate coefficient equations or promise accuracy/runtime.
  Explicit `--levels` remain available. Numerical SDP profiles use Clarabel
  for small bases and SCS for larger ones, exact rational/field repair and
  complete positivity replay. The established interacting fermion profile
  uses SCS, tolerance `1e-8`, denominator limit `1e9` and 30000 iterations.
  Spectral and complete-particle tolerances select a candidate search width
  rather than a numerical PSD acceptance threshold. A public
  `verify_energy_lower_bound` dispatches to the complete verifier of each
  declared proof family; bracket/bridge consumers use the same dispatch.
* DMRG side: TeNPy finite two-site DMRG on the float image of the same operator,
  converted word by word into `Sp`/`Sm`/`Sz` couplings (the identity word is an
  exact constant added back to the energy), with `Sz` conservation implementing
  the fixed particle number of a sector scope.  ITensors.jl was not available in
  this environment; both engines are untrusted variational proposers in the
  repository's semantics.
* ED: dense diagonalization up to fourteen qubits as a cross-check.

Every SOS entry retains its exact problem, certificate, and receipt; the driver
writes them as canonical JSON under `<out>/exact/<case>/<size>/<level>/` and
records path and hash in the results JSON, so a table row is reopenable
evidence rather than a float summary.  A failed case makes the driver exit
nonzero.  Pre-call and return events for every SDP solve, exact replay, DMRG
bond-dimension pass, and diagonalization go to standard error.  The DMRG side
refuses a sector declared on a strict subset of sites, which the exact lane can
express but `Sz` conservation over the whole chain cannot.

The symmetry reductions are exact for their declared finite relaxation: group
averaging deletes only Gram entries between inequivalent characters/charges.
They do not assert that a weight-one or weight-two relaxation is complete.
Using the minimal-`|Sz|` sector for the Heisenberg rows additionally relies on
the exact SU(2) symmetry of this Hamiltonian and must not be copied to a merely
U(1)-invariant spin model.

SOS produces lower bounds and DMRG upper values, so they bracket the exact energy
and are not expected to coincide; the gap measures the relaxation level, not an
error.  For commuting stabilizer models the termwise bound is already exact
(toric code: `-2 L^2`).  The per-model test
(`sos_dmrg_comparison_candidate_test.py`) asserts only the bracket ordering,
the byte-exact replay of every retained problem, certificate, and receipt, and
the DMRG-versus-ED agreement at tiny sizes, plus an observed closeness lock
(`1e-3`) for the weight-two level on the two four-qubit instances.  That lock is
empirical: the weight-two basis on four qubits has 67 words, not the 256 of the
full Pauli algebra, and no completeness theorem is claimed for it.  The
operators themselves are validated independently of SOS, ED, and DMRG by
`sos_dmrg_comparison_models_test.py`, which rebuilds every hu-branch model from
the literal contract tables in the occupation basis (hard-core bosons without
strings, fermions with Fock-order signs and no Jordan--Wigner), compares matrix
elements sector by sector, checks the contract's circumference-two
multiplicities and the fillings, exercises the source-bound constructor, and
locks the operator identities.  The comparison test requires TeNPy and the
solver environment and exits with `DEPENDENCY_MISSING` otherwise; the
reconstruction test needs only the pinned environment.

Results of the 2026-09-04 run, with the U(1)-blocked honeycomb certificate added
on 2026-09-05 (energies; every SOS value is an exactly replayed certificate,
DMRG at the largest bond dimension, ED dense where available):

| model, size (qubits) | termwise | local-block | bond-pair block | weight-2 / U(1)-blocked | DMRG | ED |
|---|---|---|---|---|---|---|
| toric code 2x2 (8) | -8 | -- | -- | -- | -8.000 | -8.000 |
| toric code 3x3 (18) | -18 | -- | -- | -- | -18.000 | -- |
| TFIM 2x2 (4) | -3 | -2.2362 | -2.1551 | -2.13611 | -2.13578 | -2.13578 |
| TFIM 2x3 (6) | -4.75 | -3.4731 | -3.3247 | -3.24770 | -3.24696 | -3.24696 |
| TFIM 3x3 (9) | -7.5 | -5.4090 | -5.1505 | -- | -4.94853 | -4.94853 |
| Heisenberg 2x2 (4) | -2.5 | -2.5000 | -1.71655 | -1.71535 | -1.71525 | -1.71525 |
| Heisenberg 2x3 (6) | -4.25 | -4.2501 | -2.8443 | -2.65589 | -2.65503 | -2.65503 |
| Heisenberg 3x3 torus (9) | -11.25 | -11.2502 | -3.7673 | -3.8435 (numerical -3.6485) | -3.32623 | -3.32623 |
| honeycomb boson 2x2, N=2 (8) | -23.41 | -11.7055 | pending | -4.74641 (U(1), numerical -4.74328255) | -4.74328 | -4.74328 |
| honeycomb boson 3x2, N=3 (12) | -48.81 | -22.5340 | -- | -- | -7.16381 | -7.16381 |
| checkerboard boson 2x2, N=1 (8) | -90.63 | -6.0009 | -3.2824 (numerical -3.2642) | -- | -2.00000 | -2.00000 |
| checkerboard boson 4x2, N=2 (16) | -181.25 | -12.0013 | -- | -- | -4.09018 | -- |
| honeycomb fermion 3x2, N=2 (12) | -55.81 | -- | -- | -- | -4.78058 | -4.78058 |

The weight-two level is within `4e-4` of the exact energy on four qubits and
within `9e-4` on six qubits; both are observations on these instances (the
residue includes the fixed-denominator rounding), not a completeness property
of the level.  On the 3x3 Heisenberg torus its unrounded optimum is
`-3.6485` against exact `-3.3262`, so level two closes most but not all of the
frustrated two-dimensional gap at nine sites, and its certified value `-3.8435`
lost a further `0.2` to certification: the first-order solver returns a
near-boundary Gram matrix, fixed-denominator rounding pushes a few eigenvalues
slightly negative, and the uniform diagonal repair costs the bound the shift
times the 352-word basis size.  Finer denominators (at higher replay cost) or a
symmetry-reduced basis remove that loss; it is not a property of the
relaxation.  The bond-pair-block level, one 64-word block per pair of bonds
sharing a site, is the cheapest level that represents bond competition
(monogamy): it moves the 3x3 Heisenberg bound from `-11.25` to `-3.767` and
TFIM 3x3 from `-7.5` to `-5.15` in about a minute each, so it is the practical
validation level for frustrated non-commuting models until symmetry reduction
makes weight two affordable.  The local-block level improves on termwise wherever the
Hamiltonian words on one bond do not already share a common eigenvector (it
coincides with termwise for the isotropic Heisenberg bonds), and the termwise
level alone is far below the sector energies of the boson and fermion models,
whose density terms and Jordan--Wigner strings inflate the sum of absolute
coefficients.  Closing those brackets needs the weight-two (or symmetry-reduced)
relaxation at larger sizes, which the exact field replay currently makes the
cost-limiting step.  A diagnostic on the 2x2 honeycomb boson confirms this: the
termwise and local-block levels contain no Gram block coupling the multiplier's
`Z` words to the hopping words, so they bound every particle-number sector at
once (global exact minimum `-7.83` at `N = 4`), and termwise additionally sums
one bond minimum per coupled pair (28 pairs, 7 per site) while the exact energy
scales with the two particles.  The unreplayed weight-two SDP objective is
`-4.740` in the `N = 2` sector (exact `-4.743`) and `-7.854` globally (exact
`-7.831`), so the level-two relaxation closes the gap in both scopes. The U(1)
decomposition retains all 277 words but lowers the largest exact PSD check from
277 to 93 and the real embedded cone entries from 306,916 to 73,636. On the
fixed-number problem SCS returned `-4.74328254883`; rational projection, common
PSD repair, and exact degree-four-field replay certified `-4.746411895`.

## Verdict semantics

- `CERTIFIED_LOWER_BOUND` is issued only after all four replay checks pass.
- `REJECTED` records which check failed and carries no negative scientific
  meaning: the artifact is not accepted as proof, nothing more.
- Only typed contract rejections become receipts. Any other exception is an
  implementation failure and propagates; it is never folded into either
  status.
- A receipt is not evidence by itself: `replay_lower_bound_receipt` re-runs
  the verifier and requires byte equality with the supplied receipt.

## Variational upper evidence and the DMRG join

`variational-ground-energy-upper@v1-candidate` distinguishes two grades:

- `VARIATIONAL_UPPER_ESTIMATE`: a DMRG/PEPS value with provenance, but without
  an independently replayed normalization and outward-rounded expectation;
  the caller states the value as an exact rational (for example a decimal
  string) rather than passing a binary float;
- `CERTIFIED_VARIATIONAL_UPPER`: currently emitted only by the exact
  computational-basis witness replayer.

A plain floating-point DMRG result is therefore useful comparison evidence but
does not close a rigorous bracket. `ground-energy-bracket@v1-candidate` emits:

- `CERTIFIED_FINITE_ENERGY_BRACKET` when both endpoints replay;
- `CERTIFIED_LOWER_WITH_UPPER_ESTIMATE` when only the SDP endpoint is strict;
- `INCONSISTENT_EVIDENCE` when a supplied *estimate* lies below the strict
  lower bound (the estimate, not the bound, is refuted); or
- a hard rejection when Hamiltonian or scope bindings differ.

A certified upper value below a certified lower bound is mathematically
impossible; the bracket constructor raises an implementation contradiction in
that case instead of reporting a status.

The bracket constructor consumes the Hamiltonian, SDP problem, and certificate
and reruns the exact lower-bound verifier. A standalone receipt is not accepted
as proof merely because its content hash is internally consistent.

The next DMRG integration should add a state/contraction receipt that proves
normalization and an outward-rounded energy enclosure. It should not upgrade
an existing run merely because the algorithm is variational in exact
arithmetic.

## Claim boundary

All new artifacts carry false scientific, RV1, phase-identification,
thermodynamic-limit, correspondence, admission, release, writer, and product
authorities. A successful receipt says only:

> for this exact finite Hamiltonian in this exact declared scope (the full
> Hilbert space, or one invariant U(1) number sector), the ground energy is no
> smaller than the replayed exact lower bound.

It does not establish a spectral gap, topological degeneracy, a TQFT,
thermodynamic scaling, modular data, or a realization correspondence. Gap
certification needs a separately bound excited-state or orthogonal-sector
problem; observable bounds need their own energy-assisted SDP contract.

## Focused replay

From a configured repository environment:

```sh
"$AUTOTQFT_PYTHON" prototype/exact_real_field_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/pauli_hamiltonian_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/fermion_hamiltonian_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/sdp_ground_energy_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/lattice_numerics_energy_bound_bridge_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/sos_dmrg_comparison_models_test.py
python3 scripts/scientific_reference_check.py
```

and, in a separate environment with `requirements-sdp-solver.txt` installed,

```sh
python prototype/sdp_numerical_backend_candidate_test.py
```

which exits with status 3 and prints `DEPENDENCY_MISSING` when the solver is
absent instead of reporting a pass.  The suites cover exact field arithmetic
and sign decisions, all common constructors, field-sensitive identities,
Jordan--Wigner anticommutation relations and spectrum cross-checks, sector
soundness for every multiplier against sector diagonalization, sector
invariance rejection, certificates with irrational Gram entries, rejection of
wrong-field, wrong-scope, and tampered documents, numerical rounding and
positivity repair, the fail-closed replay and path containment of the bridge
output, and the contract-table reconstruction of the example operators.
The floating-point diagonalizations are test cross-checks only and are never
evidence.

When a comparison output root is selected, each completed solver return is
retained before exact repair under `proposals/<case>/<size>/<level>/`.
`numerical_candidate.json` contains the exact Hamiltonian and complete original
problem, requested energy scope, all ambient real/imaginary Gram coordinates,
all original multipliers, and the numerical solver diagnostics and controls.
The writer checks complete finite dimensions, performs byte readback and refuses
overwriting a completed candidate. The public reader revalidates the original
problem from its algebra and scope; its output remains untrusted. A new exact
consumer repeats scope injection, all rounding, repair and complete verification.
No partial solver iteration, repair, or verifier state is retained or resumed.
A candidate file alone supplies no lower bound or completed run receipt.

The optional `number_neutral_degree` (1, 2 or 3) replaces the legacy number
localizer flags with C times a complete Hermitian neutral qubit ladder basis
through that support weight, on all counted sites. It includes all density
products and both quadratures of every density-dressed hopping monomial.
Adjoint word pairs supply their real and imaginary Hermitian parts; only
identically zero operators are omitted. At twelve sites and N=3, degree three
supplies 1,751 operators of support at most four. Exact field column reduction
after translation averaging removes only linear dependencies, with a full
original multiplier lift. The original problem retains every operator.

`sdp-u1-shared-hopping-number-kernel-optimality` combines this complete cubic
closure with ordinary full weight two and all 19 neutral nonidentity probes
on every connected hopping triple. Its `number_kernel` transform constructs
`C`, `Z_i C`, `sigma_i^+ C` and `sigma_i^- C` by exact right multiplication.
For a same-charge ordinary word R, `(P C)^dagger R = C P^dagger R`; the latter
is a linear combination of declared neutral localizers of weight at most
three. This also covers kernel-kernel terms: expand the extra C as a sum of
one-site densities and a constant before counting each summand's support.

Each known kernel is projected into exact translation characters over
QQ(sqrt(3),i) and reconstructed completely. Exact complex elimination chooses
pivot coordinates in each character; removing those original character
columns leaves a complete complement to the kernel. An invertible probe
basis change makes the complementary principal Gram PSD, while every removed
cross term moves to the checked free-operator span. Conversely, every quotient
Gram injects through the surviving original columns into the original ambient
matrix. Deleted columns need not themselves lie in the kernel. No numerical
rank threshold, sector-state enumeration or momentum-sector assumption enters.
The transform currently requires full counted-site scope, ordinary full
weight two, complex qubit characters of order dividing twelve and complete
neutral closure through `min(3,n)`.

The global density D block has the additional conserved probe `K=sum_i Z_i`.
For Q=Z_i, `D(K,Q)=K[H,Q]/2` and `D(Q,K)=D(K,Q)^dagger`; the latter is generally
nonzero. Since `K=(n-2N_0)I-2C`, its cross terms are combinations of the explicitly
retained density stationarity operators and C times their two-local summands.
The transform checks those stationarity operators, then removes one trivial
character coordinate. Local triple D blocks are unchanged. Twelve-site N=3
has 37 independent ordinary right-C directions and one global density
D direction. This is a lossless quotient after full free closure, not a
promise of strict feasibility, numerical convergence or target accuracy.

The problem factory validates its Hamiltonian, scope, constraints and basis
inputs and constructs the complete canonical coefficient table once. It does
not immediately rebuild that same table with its own implementation. Public
problem validation and ordinary final certificate verification remain unchanged
and replay the full table from the algebra. No trusted tag, cached mutable
table or skip-verification option is introduced. The algebraic full19 control
has identical complete problem bytes before and after this change and under
two independent Python hash seeds; the complete exact rejection suite passes.

Exact Pauli-sum multiplication checks all coefficient fields, then omits
only zero quadrature products. The commutator kernel uses the Pauli reverse
phase to cancel commuting word pairs before coefficient multiplication;
anticommuting pairs contribute twice the forward product. Every pair still
passes word validation. Exact tensor-matrix controls over rational and
pentagonal fields qualify complex phases and cancellation, while complete
algebraic local-optimality problem bytes remain unchanged. No coefficient
threshold or equation removal is introduced.

## Complete fixed-particle hard-core SOS

`sdp-complete-particle-sos` is a separate candidate hierarchy with its own
problem, certificate and receipt. It uses EVERY N-fold hard-core annihilation
monomial. This is equivalent to the complete fixed-number space, not a local
low-degree relaxation or an assertion of favorable asymptotic scaling. At
twelve sites and N=3 its dimension is `binomial(12,3)=220`. The earlier local
profiles' statements about avoiding full-sector representations describe
those profiles; they do not describe this complete hierarchy.

The current domain is an all-site number scope `N_hat=k`, `2 <= k < n`, and
an exactly reconstructed two-local hard-core hopping/density Hamiltonian over
the declared real quadratic tower. With `b=(X+iY)/2`, `n=b^dagger b=(I-Z)/2`,
write

```text
H = c I + sum_i e_i n_i + sum_{i<j} V_ij n_i n_j
        + sum_{i != j} t_ij b_i^dagger b_j,  t_ji = conjugate(t_ij).
```

The constructor rebuilds every original Pauli coefficient and refuses a
nonzero residual. This checks equal XX/YY and opposite XY/YX coefficients,
all constant and density corrections, and absence of unsupported strings.
Hard-core operators commute on different sites; no fermionic permutation
rule is substituted. Any qubit Hamiltonian passing this exact reconstruction
and all-site scope check satisfies the declared algebraic proposition.

For every k-subset S let `A_S=product_{i in S} b_i`. Define the Hermitian K by
`K_SS=c+sum_{i in S}e_i+sum_{i<j in S}V_ij`, and `K_ST=t_ij` when
`S\T={i}` and `T\S={j}`. All other off-diagonal entries are zero. The exact
certificate supplies lambda and the complete nonzero upper triangle of
`G=K-lambda I`; the verifier reconstructs every entry, including all implicit
zeros. No selected subset, momentum block or sampled coefficient is allowed.
The list of all annihilator words and the exact binomial dimension are bound
in the problem. The representation is explicitly labelled as the full sector.

The sector SOS identity follows from commuting number projectors. Write
`f_r(x)=binomial(x-r,k-r)` for r=0,1,2, using the rational falling-factorial
polynomial, including at negative arguments. Then globally,

```text
sum_ST A_S^dagger G_ST A_T
  = (c-lambda) f_0(N_hat)
    + (sum_i e_i n_i + sum_{i != j} t_ij b_i^dagger b_j) f_1(N_hat)
    + (sum_{i<j} V_ij n_i n_j) f_2(N_hat).
```

For the hopping identity, `b_i^dagger b_j` vanishes unless `n_i+n_j=1`;
its spectators therefore contribute `binomial(N_hat-1,k-1)`. Each `f_r(k)=1`.
The problem retains each exact rational polynomial and its quotient
`(f_r(x)-1)/(x-k)`; complete reconstruction checks them. Thus the displayed
SOS equals `H-lambda` on the declared sector. Outside that sector it generally
differs. The k=1 case is excluded because the pair polynomial would have
negative degree; no unstated convention is used for that case.

Exact Hermitian PSD of G proves the bound. The existing qualified verifier
uses outward rational enclosures in the declared real embedding, direct
complex interval elimination and exact fallback. An undecided interval
calculation alone is never a PSD result. Unexpected implementation errors
propagate. Numerical Cholesky bisection proposes an exact rational lambda
with explicit slack; its floating decisions and slack carry no authority.
The exact PSD and full coefficient reconstruction must still pass. No retained
ED/DMRG reference or eigenvector enters construction. Such references are used
only after verification for the scoped finite-energy comparison.

Qualification checks all small-system matrix entries against independent
Pauli tensors and every annihilator matrix unit in a fixed tensor convention.
Exact full-Pauli expansion checks the global counting identity for k=2 and
k=3, including a complex pentagonal hopping phase and nonzero interaction.
Missing entries, transposed phases, unsupported terms, wrong scope, wrong
counting polynomials and false bounds must not pass. Observer failure leaves
scientific bytes unchanged; proposal/implementation failures are nonterminal.

## Exact spectral algebra with a positive SOS multiplier

`sdp-krylov-sos-multiplier` is a separate candidate method, with its own
versioned problem, certificate and receipt. It is an exact spectral-algebra
calculation with an SOS-form witness, not a claim that the ordinary low-degree
SDP hierarchy converged. The current domain is rational finite Pauli H
invariant under all global signed spin-axis permutations and the declared
lattice translations. Signed axis maps are unitary or antiunitary; both
preserve Hermitian Jordan multiplication. All `4^n` Pauli words enter exact
signed orbit accounting, including every proved-zero orbit. This avoids
state-vector and RDM construction, but does not remove the general exponential
operator-algebra cost. The problem records both the original coordinate count
and the exact symmetry group; the receipt reports the reduced dimension.

The kernel sets `A=s H`, where s is the least common multiple of the actual
rational coefficient denominators. For each output representative w, its
Jordan coefficient is computed from every input Hamiltonian term t and the
signed orbit of `t w`; anticommuting contributions cancel exactly. The full
orbit-sum basis has diagonal Hilbert--Schmidt metric proportional to orbit
size. Every matrix entry additionally obeys
`size_i M_ij = size_j M_ji` exactly. Independent small controls compare every
reduced column with a full dense tensor-product action, check trace moments
by a second integer-matrix route, and evaluate the returned annihilator by
full integer matrix Horner on four, five and six sites.

Modular trace moments and Berlekamp--Massey propose a monic integer
annihilator. Chinese remaindering and a declared prime budget are proposal
operations. Only complete exact integer Horner `p(A)=0`, rebuilt from the
Hamiltonian and complete Pauli orbits, authorizes the annihilator claim.
Budget exhaustion is nonterminal. Minimality is unnecessary; an extra real
root may weaken a bound. No ED value, eigenvector or numerical reference enters
construction. The method does not claim an independent algorithm merely
because its final verifier repeats the exact operator construction.

The certificate supplies rational alpha and positive beta with
`P_0=1` and `P_{k+1}=(x-alpha_k)P_k-beta_k P_{k-1}`. Backwards exact Euclid
from a monic p and `p'/degree` is an untrusted way to find this recurrence;
collapsed degrees or nonpositive beta are refused. The verifier reconstructs
P_d, requires a monic integer polynomial, and proves `P_d(A)=0` from scratch.
It explicitly reconstructs positive weights `w_0=1`, `w_i=w_{i-1}/beta_i` and
checks their symmetrizing identities. Thus `R(A)=sum_i w_i P_i(A)^2 >= I`.

For scaled bound l, all exact pivots
`sigma_0=alpha_0-l`,
`sigma_i=alpha_i-l-beta_i/sigma_{i-1}` must be positive. They give an exact
LDL factorization of the symmetric tridiagonal B with diagonal
`w_i(alpha_i-l)` and off-diagonal `w_i`. Writing `v=(P_0,...,P_{d-1})`,

```text
(x-l) R(x) = v(x)^T B v(x) + w_{d-1} P_{d-1}(x) P_d(x),
v^T B v = sum_{i<d-1} w_i sigma_i (P_i + P_{i+1}/sigma_i)^2
          + w_{d-1} sigma_{d-1} P_{d-1}^2.
```

The tests independently expand this entire polynomial identity and compare
its pivot condition with an exact rational PSD check. Substitution of A kills
the last recurrence term. The strictly positive R(A) commutes with A, so the
SOS identity proves `H >= (l/s) I` globally and therefore on the recorded
invariant scope. The problem and receipt explicitly state the global proof
scope; no fixed-number spin averaging occurs. Exact bisection proposes l,
but the full recurrence, positive pivots and Pauli annihilator determine
acceptance. New schemas reject wrong bindings, scales, recurrence dimensions,
inexact values and nonpositive pivots. Observer failure changes no scientific
bytes; unexpected implementation failures propagate without a receipt.
