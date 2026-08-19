# Physical-Site to MPS Mapping Stage

Select an applicability-matched adapter and build both directions between
canonical physical labels and one-based MPS positions. Validate uniqueness,
complete coverage, local-space types, coordinate bounds, and round trip before
constructing sites or an MPO. Emit `lattice-mapping-v1` and retain the complete
mapping in compact JSON or a content-addressed payload.

An alternative ordering is allowed only when explicitly selected, recorded,
and validated. It changes representation, not the physical model.
