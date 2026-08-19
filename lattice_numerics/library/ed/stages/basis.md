# ED Basis Construction Stage

Construct a deterministic finite basis from the model snapshot and local-DOF
adapter. Support full finite Hilbert spaces and exact fixed-charge or
fixed-particle subspaces. Canonical state keys and implementation row order are
separate: emit complete bidirectional mappings, dimensions, ordering identity,
and content hashes.

For fixed particle number, the dimension must equal the independently computed
combinatorial count. A bit encoding is a versioned implementation mapping; no
bit endianness is globally physical. Validate unique keys, legal local states,
charge, complete row coverage, and encode/decode round trips. Failure blocks
all sector, cut, and state reconstruction stages.
