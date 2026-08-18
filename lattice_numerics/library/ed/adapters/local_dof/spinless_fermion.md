# Spinless-Fermion Occupation Adapter

Each canonical site is one fermionic mode with local occupations `0` and `1`,

\[
\{c_i,c_j^\dagger\}=\delta_{ij},\qquad
\{c_i,c_j\}=0,\qquad n_i=c_i^\dagger c_i\in\{0,1\}.
\]

The canonical many-body phase convention is

\[
|n_0,\ldots,n_{N_s-1}\rangle=
(c_0^\dagger)^{n_0}\cdots(c_{N_s-1}^\dagger)^{n_{N_s-1}}|0\rangle.
\]

Canonical mode order is the model's zero-based site order. An implementation
may use another bit endianness or row order only through a complete
bidirectional `lattice-mapping-v1` mapping whose content hash is retained by
all operator, symmetry, reconstruction, and purity artifacts.

This adapter is not the hard-core-boson adapter. Occupation dimensions agree,
but exchange, translation, and subsystem-reordering signs do not.
