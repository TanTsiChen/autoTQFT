# Pauli-String Operator Adapter

Represent each resolved qubit/spin term by a complex coefficient and canonical
local Pauli factors. Aggregate identical keys after geometry multiplicity is
resolved. Apply each string matrix-free through bit/state-map operations and
verify the complete coefficient map is Hermitian.

Pauli strings represent operators, not a universal ED basis. This adapter does
not force a full `2^N` basis when an exact conserved-subspace adapter is
available.
