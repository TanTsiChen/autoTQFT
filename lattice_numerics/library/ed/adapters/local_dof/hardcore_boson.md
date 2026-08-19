# Hard-Core-Boson Occupation Adapter

Use local order `|0>`, `|1>`, with occupation zero and one. In a Pauli
representation where these are the `+1` and `-1` eigenstates of `Z`,

\[
n=\frac{1-Z}{2},\qquad
b^\dagger=\frac{X-iY}{2},\qquad
b=\frac{X+iY}{2}.
\]

This is a representation of hard-core bosons and introduces no Jordan-Wigner
string. Prefer a fixed-particle occupation basis for a number-conserving
Hamiltonian. An implementation may choose any deterministic state key and row
order if it records the mapping and validates charge and dimension.
