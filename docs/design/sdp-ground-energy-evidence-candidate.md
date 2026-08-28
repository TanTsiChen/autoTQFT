# SDP ground-energy evidence candidate

**Status:** authority-free implementation candidate; it does not open or alter
the frozen Track-R release gate.

**Scope:** exact finite qubit-Pauli Hamiltonians, solver-neutral SDP problems,
exact dual-certificate replay, and same-subject joins with variational energy
evidence.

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
Wang et al., Sections II.2--III, while all certificate authority comes from
the repository's local exact replay rather than the numerical optimizer.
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
- a content-derived identifier over those scientific coordinates.

Model family, geometry, boundary annotation, and provenance remain attached to
the document, but two annotations describing the same ordered finite operator
share the same Hamiltonian identifier. Floating-point couplings are rejected.
The operator convention is Pauli matrices, not spin operators
`S = sigma/2`; a caller must translate coefficients explicitly.

The common constructor surface currently includes:

| family | geometry/boundary implemented |
|---|---|
| Heisenberg | open/periodic chain, open/periodic square, arbitrary explicit graph |
| J1--J2 Heisenberg | open/periodic chain and square |
| transverse-field Ising | open/periodic chain |
| XY | open/periodic chain |
| XXZ | open/periodic chain |
| Kitaev | open/periodic honeycomb brick-wall cells |
| toric code | periodic square torus |
| cluster/stabilizer | open/periodic cluster chain and explicit commuting stabilizers |

The exact term IR itself is not limited to these constructors. Any finite
qubit Hamiltonian with rational Pauli coefficients can enter through
`make_hamiltonian`; `exchange_graph` covers arbitrary finite XX/YY/ZZ graphs.
Qudit, fermion/CAR, and orbital/FQH profiles return
`UNSUPPORTED_PROFILE` rather than passing through a qubit encoding silently.

## SDP problem and exact certificate

`sdp-ground-energy-problem@v1-candidate` encodes the real-symmetric Pauli
sum-of-Hermitian-squares dual

```text
maximize L
subject to H - L I = sum_b v_b^T G_b v_b
           G_b is positive semidefinite.
```

Every `v_b` is an explicit finite list of Pauli words. The basis is part of
the mathematical relaxation proposition, not an operational limit. The
compiler emits every coefficient-matching equation after exact reduction in
the Pauli algebra. Solver status has no authority.

`sdp-dual-certificate@v1-candidate` supplies an exact rational lower bound and
one rational symmetric Gram matrix per block. The independent replayer:

1. reconstructs the SDP equations from the Hamiltonian and bases;
2. checks every matrix is exactly symmetric and positive semidefinite using
   rational Schur complements;
3. expands every ordered Gram entry through exact Pauli multiplication; and
4. requires literal coefficient equality with `H - L I`.

The initial always-available certificate is the termwise bound. If
`H = c_I I + sum_P c_P P`, then `P^2 = I` gives

```text
H - (c_I - sum_P |c_P|) I = sum_P (|c_P| I + c_P P),
```

and every term on the right is represented by a rank-one positive
semidefinite Gram contribution. This is often loose, but it is strict,
solver-free, and available for every supported common model. A future
numerical SDP backend can only improve the proposed bound; its rationalized
dual must still pass the same exact replayer.

The current candidate does not claim SDP optimality. It also does not yet
implement translation, point-group, spin-rotation, Fourier, chordal, or RDM
reductions. Those optimizations can change the feasible relaxation if applied
incorrectly, so each must enter with a round-trip equivalence check and model
hypotheses rather than a family-name switch.

## Variational upper evidence and the DMRG join

`variational-ground-energy-upper@v1-candidate` distinguishes two grades:

- `VARIATIONAL_UPPER_ESTIMATE`: a DMRG/PEPS value with provenance, but without
  an independently replayed normalization and outward-rounded expectation;
- `CERTIFIED_VARIATIONAL_UPPER`: currently emitted only by the exact
  computational-basis witness replayer.

A plain floating-point DMRG result is therefore useful comparison evidence but
does not close a rigorous bracket. `ground-energy-bracket@v1-candidate` emits:

- `CERTIFIED_FINITE_ENERGY_BRACKET` when both endpoints replay;
- `CERTIFIED_LOWER_WITH_UPPER_ESTIMATE` when only the SDP endpoint is strict;
- `INCONSISTENT_EVIDENCE` when the supplied upper value lies below the strict
  lower bound; or
- a hard rejection when Hamiltonian or scope bindings differ.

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
bound with small exact diagonalization, validate every schema, mutate Gram
positivity/coefficient identities/bindings/authority fields, and confirm that
DMRG estimates cannot be relabeled as certified upper bounds.
