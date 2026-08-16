# Translation-Permutation Adapter

Build a canonical site permutation from a model-declared periodic label action,
lift it to basis-state keys, and record generator period and bidirectional row
mapping. The symmetry-validation stage compares the complete resolved
Hamiltonian before this adapter may construct sectors.

For sector label `q` and period `L`, the default eigenvalue convention is
`exp(-2*pi*i*q/L)`. A positive-exponent physical label is
`k = (-q) mod L`; retain both labels. Short orbits contribute only when their
stabilizer phase is compatible.
