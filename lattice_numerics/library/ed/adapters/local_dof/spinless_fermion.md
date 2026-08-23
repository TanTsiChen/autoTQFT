# Spinless-Fermion Occupation Adapter

The exact ordered local basis, CAR, adjoints, parity grading, and total-order
sign rule are owned by
`lattice_contract/local_hilbert_spaces/fermions/spinless_fermion.md`.

## Numerical occupation and sign mapping

Each canonical site is one fermionic mode with bit value zero or one. Canonical
mode order is the model's zero-based site order. For occupations
`n[0],...,n[Ns-1]`, the deterministic integer state key is

```text
state_key = sum(n[mode] << mode for mode in 0:Ns-1)
```

The canonical many-body phase convention is

\[
|n_0,\ldots,n_{N_s-1}\rangle=
(c_0^\dagger)^{n_0}\cdots(c_{N_s-1}^\dagger)^{n_{N_s-1}}|0\rangle.
\]

Thus applying either odd local operator at mode `m` carries the numerical sign

```text
(-1)^count_ones(state_key & ((1 << m) - 1))
```

before its occupation update. An implementation may use another bit endianness
or row order only through a complete bidirectional `lattice-mapping-v1` mapping
whose content hash is retained by all operator, symmetry, reconstruction, and
purity artifacts.

This adapter is not the hard-core-boson adapter. Occupation dimensions agree,
but exchange, translation, and subsystem-reordering signs do not.
