# SDP ground-energy evidence candidate

**Status:** authority-free implementation candidate (v2 documents, 2026-09-04); it does not open or alter
the frozen Track-R release gate, and its focused suites are G2 declared-scope
suites, not entries of the static G0/G1 development-push inventory.

**Scope:** exact finite qubit-Pauli Hamiltonians over `QQ` or a real quadratic
tower, spinless fermions by exact Jordan--Wigner, global and fixed-particle-
number energy scopes, solver-neutral SDP problems, an optional untrusted
numerical proposer, exact Hermitian dual-certificate replay, same-scope joins
with variational energy evidence, and a bridge to the `lattice_numerics`
artifact envelope.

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
[structured follow-up](https://arxiv.org/abs/2604.01555) informed the extension
boundary. Their current implementation specializes several reductions to the
one- and two-dimensional Heisenberg/J1--J2 setting. No source code was copied.
This candidate first separates the reusable Pauli algebra, finite Gram bases,
solver boundary, and certificate replayer; model-specific symmetry reductions
are deferred until each reduction has its own exact confirmer.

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
(`prototype/schemas/external/lattice_numerics/`, commit `8cda9f42`).  Spectrum
energies enter as literal decimal estimates.  An estimate below the certified
bound by more than its declared residual is a refuted estimate, never a
refuted bound; without declared residuals the consistency outcome stays
`UNRESOLVED`.  The environment declaration path in the envelope is a
placeholder recorded in `limitations`, because the stage runs in the pinned
Python environment rather than a Julia project.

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

## SDP problem and exact certificate

`sdp-ground-energy-problem@v2-candidate` encodes the Hermitian Pauli
sum-of-Hermitian-squares dual with subspace multipliers

```text
maximize L
subject to H - L I - sum_k mu_k C_k = sum_b v_b^dagger G_b v_b
           G_b = A_b + i B_b is Hermitian positive semidefinite.
```

Every `v_b` is an explicit finite list of Hermitian Pauli words.  The Gram
matrices live over the declared field: `A_b` is symmetric and `B_b`
antisymmetric.  Because `P_c P_r = (P_r P_c)^dagger`, each `A[r][c]`
contributes the anticommutator `{P_r, P_c}` and each `B[r][c]` contributes
`i [P_r, P_c]`; every compiled equation is real and carries one coefficient
per multiplier.  The Hermitian form is the relaxation the cited construction
actually uses; a real-symmetric-only form could not certify `Y >= -I` from
`{X, Z}`.

The basis is part of the mathematical relaxation proposition, never an
operational limit.  Three policies are named explicitly:

- `identity-and-hamiltonian-support`: the identity word plus the Hamiltonian
  and constraint-operator supports in one block (the default);
- `pauli-weight-bounded`: the single block of every Pauli word of weight at
  most `pauli_weight_max`, the SOHS level in the Pauli-word hierarchy;
- `caller-explicit-gram-bases`: any explicit list of blocks.

The compiler emits every coefficient-matching equation after exact reduction
in the Pauli algebra and rejects a basis that cannot represent some
Hamiltonian term at all.  The declared policy and the declared scope are
proposition coordinates: the same words under a different policy or scope form
a distinct problem with a distinct identifier.

`sdp-dual-certificate@v2-candidate` supplies an exact lower bound, one exact
multiplier per constraint operator, and one exact Hermitian Gram matrix per
block (explicit zeros mandatory).  The independent replayer:

1. revalidates the Hamiltonian, the scope, its invariance, and reconstructs the
   SDP equations from the Hamiltonian, scope, and bases;
2. checks exact symmetry/antisymmetry and positive semidefiniteness of every
   `A + iB` through the exact real embedding `[[A, -B], [B, A]]` and Schur
   complements over the declared ordered field;
3. expands every ordered Gram entry through exact Pauli multiplication using
   only the matrices and basis words; and
4. requires literal coefficient equality with `H - L I - sum_k mu_k C_k`,
   including a zero imaginary coefficient on every word.

The always-available termwise certificate bounds `H' = H - sum_k mu_k C_k` by
`c_I - sum_P |c_P|`; it is tight exactly for consistent commuting stabilizer
or projector models and otherwise loose.

## Numerical proposer

`sdp_numerical_backend_candidate.py` is the untrusted numerical side.  It
solves the compiled relaxation with Clarabel or SCS through `cvxpy`
(optional dependencies pinned in `requirements-sdp-solver.txt`; the exact
replayer never imports them), then

1. rationalizes every Gram variable, multiplier, and the bound with a bounded
   denominator (a `search_control`);
2. makes each coefficient equation exact by absorbing its residual into one
   Gram variable (or one multiplier) that appears only in that equation, which
   is possible because each Gram entry pair produces exactly one Pauli word;
3. makes each block exactly positive semidefinite by a diagonal shift, which
   adds a multiple of the identity word and is paid for by lowering the bound;
4. hands the result to the unchanged exact replayer.

Solver status and optimality are recorded but carry no authority; an
unavailable solver or a failed repair is an operational state.  On the small
controls the certified value agrees with exact diagonalization to about
`1e-6` for the two-site Heisenberg, `X + Z`, and `(X + Z)/sqrt 2` models, to
`1e-4` for the weight-two transverse-field Ising chain, and within `5e-2` for
the weight-two sector problems of a hard-core boson ring and a Jordan--Wigner
fermion chain.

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
positivity repair, and the vendored-envelope validation of the bridge output.
The floating-point diagonalizations are test cross-checks only and are never
evidence.
