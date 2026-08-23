# Hard-Core-Boson Occupation Adapter

The exact ordered basis, local operators, hard-core algebra, adjoints,
distinct-factor statistics, and internal-symmetry candidates are owned by
`lattice_contract/local_hilbert_spaces/bosons/hardcore_boson.md`.

This adapter maps that contract to a Pauli-bit representation. Use bit value
zero for `|0>` and bit value one for `|1>`; these are respectively the `+1`
and `-1` eigenstates of `Z`. The representation-specific operator map is

\[
n=\frac{1-Z}{2},\qquad
b^\dagger=\frac{X-iY}{2},\qquad
b=\frac{X+iY}{2}.
\]

This is a representation of hard-core bosons and introduces no Jordan-Wigner
string. Prefer a fixed-particle occupation basis for a number-conserving
Hamiltonian. An implementation may choose any deterministic state key and row
order if it records the mapping and validates charge and dimension.
