# SDP ground-energy evidence candidate

**Status:** authority-free implementation candidate; it does not open or alter
the frozen Track-R release gate, and its focused suites are G2 declared-scope
suites, not entries of the static G0/G1 development-push inventory.

**Scope:** exact finite qubit-Pauli Hamiltonians, solver-neutral SDP problems,
exact Hermitian dual-certificate replay, and same-subject joins with
variational energy evidence.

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

## Exact Hamiltonian subject

`exact-pauli-hamiltonian@v1-candidate` contains:

- an ordered finite site set;
- a global-ground-energy scope with no implicit sector restriction;
- canonical Pauli words over `I`, `X`, `Y`, and `Z`;
- normalized rational coefficients; and
- a content-derived identifier over exactly those scientific coordinates.

Model family, geometry, boundary annotation, and provenance remain attached to
the document, but two annotations describing the same ordered finite operator
share the same Hamiltonian identifier. Site labels are identity-bearing: the
same operator on a relabelled or reordered site set is a different subject,
so every calculation that joins with the SDP bound must bind the same
labelled subject. Floating-point values are rejected everywhere in the
document, including inside annotations, as typed contract violations. The
operator convention is Pauli matrices, not spin operators `S = sigma/2`; a
caller must translate coefficients explicitly.

The common constructor surface currently includes:

| family | geometry/boundary implemented |
|---|---|
| Heisenberg | open/periodic chain, open/periodic square, arbitrary explicit graph |
| J1--J2 Heisenberg | open/periodic chain and square |
| transverse-field Ising | open/periodic chain |
| XY | open/periodic chain |
| XXZ | open/periodic chain |
| Kitaev | open honeycomb brick-wall cells; periodic cells at least 2 by 2 |
| toric code | periodic square torus |
| cluster/stabilizer | open/periodic cluster chain and explicit distinct commuting stabilizers |

Degenerate requests fail closed rather than emitting a different model: a
periodic chain or lattice too short to define each bond once, a periodic
honeycomb with a single cell row or column (its x or y bonds would wrap onto
z-bond pairs), and repeated or identity stabilizer generators (their weights
would silently merge into one term).

The exact term IR itself is not limited to these constructors. Any finite
qubit Hamiltonian with rational Pauli coefficients can enter through
`make_hamiltonian`; `exchange_graph` covers arbitrary finite XX/YY/ZZ graphs.
Qudit, fermion/CAR, and orbital/FQH profiles return
`UNSUPPORTED_PROFILE` rather than passing through a qubit encoding silently.

The structural-analysis lane on the `codex/hamiltonian-structural-v1` branch
carries its own exact `finite-qubit-pauli-sum@v1` IR with `x_sites`/`z_sites`
term supports. The two representations are in exact bijection (`X` = x only,
`Z` = z only, `Y` = both sites), so a converter is a lossless transformation
once that lane's Hermitian phase convention is bound; until both lanes share
`main`, neither identity is derived from the other.

## SDP problem and exact certificate

`sdp-ground-energy-problem@v1-candidate` encodes the Hermitian Pauli
sum-of-Hermitian-squares dual

```text
maximize L
subject to H - L I = sum_b v_b^dagger G_b v_b
           G_b = A_b + i B_b is Hermitian positive semidefinite.
```

Every `v_b` is an explicit finite list of Hermitian Pauli words. The Gram
matrices are Gaussian-rational: `A_b` is real symmetric and `B_b` real
antisymmetric. The solver variables are the upper triangle of `A_b` and the
strict upper triangle of `B_b`. Because `P_c P_r = (P_r P_c)^dagger`, each
`A[r][c]` contributes the anticommutator `{P_r, P_c}` and each `B[r][c]`
contributes `i [P_r, P_c]`; both have real Pauli coefficients, so every
compiled equation is real. A real-symmetric-only formulation would silently
discard the imaginary variables and with them every anticommuting pair, so it
could not even certify `Y >= -I` from the basis `{X, Z}`; the Hermitian form
is the relaxation the cited construction actually uses.

The basis is part of the mathematical relaxation proposition, never an
operational limit. Three policies are named explicitly:

- `identity-and-hamiltonian-support`: the identity word plus the Hamiltonian
  support in one block (the default; it is not closed under products);
- `pauli-weight-bounded`: the single block of every Pauli word of weight at
  most `pauli_weight_max`, the SOHS level in the Pauli-word hierarchy;
- `caller-explicit-gram-bases`: any explicit list of blocks.

The compiler emits every coefficient-matching equation after exact reduction
in the Pauli algebra and rejects a basis that cannot represent some
Hamiltonian term at all: such a problem is infeasible and no certificate can
exist for it, so emitting it would only defer the failure. The declared
policy is a proposition coordinate; the same words presented under a different
policy form a distinct problem with a distinct identifier. Solver status has
no authority.

`sdp-dual-certificate@v1-candidate` supplies an exact rational lower bound and
one exact Hermitian Gram matrix per block with explicit real and imaginary
parts (explicit zeros are mandatory; an omitted imaginary part is not a zero
imaginary part). The independent replayer:

1. revalidates the Hamiltonian and reconstructs the SDP equations from the
   Hamiltonian and bases;
2. checks every real part is exactly symmetric, every imaginary part exactly
   antisymmetric, and every `A + iB` is positive semidefinite through the
   exact real embedding `[[A, -B], [B, A]]` and rational Schur complements;
3. expands every ordered Gram entry through exact Pauli multiplication using
   only the matrices and basis words, never the compiled coefficient table;
   and
4. requires literal coefficient equality with `H - L I`, including a zero
   imaginary coefficient on every word.

The initial always-available certificate is the termwise bound. If
`H = c_I I + sum_P c_P P`, then `P^2 = I` gives

```text
H - (c_I - sum_P |c_P|) I = sum_P (|c_P| I + c_P P),
```

and every term on the right is a rank-one positive semidefinite Gram
contribution. This is often loose, but it is strict, solver-free, and available
for every supported common model; it is tight exactly when the terms share a
common eigenvector with every sign favourable, for example for consistent
commuting stabilizer models such as the toric code and cluster chain. A future
numerical SDP backend can only improve the proposed bound; its rationalized
dual must still pass the same exact replayer. Because SDP optima are generally
irrational, a rational certificate certifies feasibility of a nearby value,
never optimality, and `optimality_claimed` is constrained to `false`.

The current candidate does not claim SDP optimality and ships no numerical
solver. It also does not yet implement translation, point-group, spin-rotation,
Fourier, chordal, or RDM reductions. Those optimizations can change the
feasible relaxation if applied incorrectly, so each must enter with a
round-trip equivalence check and model hypotheses rather than a family-name
switch.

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

> for this exact finite Hamiltonian in this exact full-Hilbert-space scope,
> the ground energy is no smaller than the replayed rational lower bound.

It does not establish a spectral gap, topological degeneracy, a TQFT,
thermodynamic scaling, modular data, or a realization correspondence. Gap
certification needs a separately bound excited-state or orthogonal-sector
problem; observable bounds need their own energy-assisted SDP contract.

## Focused replay

From a configured repository environment:

```sh
"$AUTOTQFT_PYTHON" prototype/pauli_hamiltonian_candidate_test.py
"$AUTOTQFT_PYTHON" prototype/sdp_ground_energy_candidate_test.py
python3 scripts/scientific_reference_check.py
```

The tests cover all listed common constructors, compare every termwise lower
bound with small exact diagonalization and assert exact tightness on the
commuting stabilizer models, validate every schema, and exercise the replayer
beyond the termwise path: a tight rank-one certificate for the two-site
Heisenberg singlet, a rational certificate for `X + Z` that beats the termwise
bound while staying below the irrational ground energy `-sqrt(2)` (with the
over-claim `-7/5` rejected), a two-block certificate, and a Hermitian-only
certificate of `Y >= -I` from `{X, Z}` together with its conjugate, real-only,
and non-PSD failures. Mutations cover Gram positivity, coefficient identities,
bindings, policy relabelling, stale identifiers, authority fields, malformed
shapes, forged receipts, injected implementation failures (which must
propagate), and the rule that DMRG estimates cannot be relabelled as certified
upper bounds. The floating-point diagonalization is a test cross-check only and
is never evidence.
