# Routed Two-Cut Torus Geometry Contract

## Adapter ID

`two_oriented_noncontractible_cuts_v1` is a routing interface, not a geometry
formula. A run resolves exactly one concrete adapter from boundary topology,
canonical coordinates, site layout, and requested homology frames.

## Required concrete output

The selected adapter emits two `cut-spec-v1` artifacts with sorted A/B site
lists, exact cardinalities, index space, primitive orientation basis, winding,
dual, and complete/disjoint/in-range validation. The pair records which cut is
the bra and which is the ket for an overlap calculation.

Currently indexed concrete adapters include
`honeycomb_torus_two_half_cuts_v1` and
`checkerboard_torus_two_half_cuts_v1`. Selection by model ID alone is
forbidden.

## Failure semantics

If no unique concrete adapter matches, or a figure does not determine the
boundary up to an explicitly harmless translation or complement, return
`UNRESOLVED`. Do not substitute a tensor-network ordering or an even-extent
half-cut formula.
