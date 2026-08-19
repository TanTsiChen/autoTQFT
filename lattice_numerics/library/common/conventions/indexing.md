# Indexing and Mapping Convention

Canonical model labels define physical objects. A numerical implementation may
use any deterministic row, tensor, bit, or array order, but it must emit both
directions of a bijection between canonical labels and implementation indices.

Every mapping artifact records its convention version, domain and codomain
sizes, complete or content-addressed mapping payload, and checks for uniqueness,
coverage, bounds, and round-trip identity. A name such as `cut_I`, a momentum
label, or an HDF5 row number never substitutes for the mapping.

Index bases are explicit at every boundary. Canonical mathematical labels are
normally zero-based; Julia arrays and MPS positions are normally one-based.
Conversion occurs only through the recorded map. Implementation-specific bit
endianness is versioned implementation metadata, not a model fact.
