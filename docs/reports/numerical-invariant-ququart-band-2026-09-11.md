# Exact invariant-band reduction and the original 5-by-3 ququart input

The original physical input has dimension 1,073,741,824. Exact Pauli algebra
isolates its complete lowest 65,536-dimensional invariant band. A standard
complex Hermitian PRIMME solve in exact Clifford coordinates agrees with an
independent complete physical spectrum for that band. This qualifies one
finite input and a restricted algebraic reduction, without a phase conclusion.

Evidence uses work key `numerical-local-control-xa0bkrwz`. The original model
is the unchanged identity-periodic square-ququart input with Lx=5, Ly=3,
m=-1, epsilon=1/10 and K=100, transported from the checked full-chain
continuation under `lattice-physical-mechanism-xvqs70k8`.

## Algebra and complete denominator

`pauli_count.rational_pauli_terms` now recognizes exact scalar Pauli words
inside power-of-two local Hilbert spaces. Every entry is checked in the
complete declared local basis. A tiny nonzero defect, arbitrary local matrix,
unsupported dimension or non-rational final coefficient is refused. Local
basis bits retain the original tensor-factor order. This coordinate change
does not remove microscopic states or turn a general qudit into a qubit.

`interval_counts` accepts an optional exact coefficient floor for its
commuting reference. Every unselected physical term remains in the rigorous
norm bound. The reference is an allocation choice, not a physical truncation
or a claim of optimality. All reference characters are counted.

For this input, the floor 50 selects all fifteen terms of magnitude 100.
Their rank is fourteen. Complete enumeration covers 16,384 characters, each
of multiplicity 65,536, accounting for all 1,073,741,824 physical states.
The other 165 terms have total norm bound 129/4. The reference lowest band is
at -1500 and the next reference band is at -1100. Weyl bounds therefore give

    lowest-band upper edge <= -5871/4
    all other states       >= -4529/4
    band-exterior gap      >= 671/2 = 335.5.

This is a band count and band-exterior bound, not a 65,536-fold ground state.
All 2,700 strong-term/physical-term commutators also vanish exactly.

`isolated_reference_block` requires those commutations, one complete lowest
reference character and a positive full-H exterior bound. It reconstructs a
Clifford circuit, checks every transformed physical term preserves the fixed
character, and retains the complete Hamiltonian on the remaining coordinates.
Failure of invariance or separation returns unavailable. For this input the
204-gate circuit leaves sixteen binary coordinates and 166 combined terms.
No eigensolver result chooses the character or supplies the exterior bound.

## Actual ED and independent spectrum

The reduced Hamiltonian remains genuinely complex Hermitian, and the solve
uses `complex128` states/work with `float64` energies. A single full original
vector would require 16 GiB; no such vector or original global matrix is
allocated. Coordinate-local observables are disabled: physical operators must
be transported through the isometry before an observable is interpreted.

The C-managed job has four threads and a 4-GiB planning allocation. It returns
32 states in 193.09 s, with sampled peak RSS 3,451,666,432 bytes. Matrix action
uses up to four workers. The native policy starts with eight states, has a
sixteen-state observation floor, a 64-state allocation, two independent
starts, 160 nominal iterations and a 384-column basis allocation. Actual
window growth stops at a workspace limit; it does not pretend to cover the
whole 32-state frame. Prefixes q=1,2,3 have retained empirical support.

The separately qualified full-chain parity/BdG dictionary is preserved in a
byte-bound copy of `lattice-physical-projection-results-2026-09-11.md` in the
work root. It supplies an independent reference, after the ED result exists.
All fifteen positive modes and all physical occupations are enumerated in
each of the four holonomies. The required parity is

    p = (-1)^(V+Lx+Ly) wx^Ly wy^Lx.

Each holonomy contributes 16,384 states; their union contains all 65,536
band energies. The maximum difference from the 32 indexed ED energies is
3.64e-12. An independent column-scatter Pauli action checks the returned
vectors: maximum residual is 3.64e-10, and the largest leakage estimate for
the three supported prefixes is 1.81e-9. Public reopening preserves all
fifteen original computation files.

| Holonomy (wx, wy) | Required parity | Lowest physical energy |
| --- | --- | ---: |
| (+1, +1) | Odd | -1511.093264111051 |
| (+1, -1) | Even | -1512.078271082584 |
| (-1, +1) | Even | -1512.158815968648 |
| (-1, -1) | Odd | -1511.413590520411 |

The numerical first gap is 0.080544886064. Ignoring physical parity would
instead select the unphysical (-1,-1) vacuum at -1512.213590520411. This
negative control shows why a minimizing auxiliary vacuum cannot replace the
complete physical projection. The finite first gap is neither the 335.5
band-exterior bound nor a thermodynamic gap.

## Qualification and limits

The count/reference tests pass 35 cases in 1.56 s, including twelve independent
dense Clifford/isometry comparisons, actual two-ququart full matrices,
invariance failures, insufficient allocation/separation and a frustrated
reference with three equally low characters, which must not be reduced to
just one character. Prior counting controls also pass. Scalar-word tests cover
every one-, two- and three-bit Pauli word
at several exact scales and mixed factor orders. Frozen `source-numerical-v1`
passes G0/G1 in 289.93 s.

The reusable delivery is the exact algebra/count/block-coordinate API. Its
output does not replace an original-space state archive or authorize physical
observables on coordinate factors. The actual ED and independent complete
band oracle are retained experiments. The BdG dictionary remains a separately
qualified physical input, not a general recognition algorithm. No universal
local-space construction, infinite-size flux selection, TQFT match, robust
topological degeneracy or unconditional phase result is claimed.
