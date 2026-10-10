# Native finite-MPS MES and modular measurements

This increment follows the independent finite-MPS operations. It publishes
the qualified `mps_mes` implementation and its scientific compositions without
adding a study protocol, a phase classifier or a new state format.

`minimize_entropy` prepares each requested cut once, uses native charge-aware
states and overlaps to form a working frame, and searches complex coefficient
space with SciPy over cached Renyi-2 contractions. The result retains that
actual frame, physical coordinates, candidate coefficients, overlaps and raw
optimizer/rearrangement diagnostics. No repeated whole-chain sum is performed
for every optimizer iteration. `combine` remains an independent native operation
when a selected physical ray is needed for another measurement.

Cross-cut measurements align actual physical frames before contracting them.
Coefficients alone do not define an overlap across independently prepared bases.
Native factor permutation is distinct from passive chain reordering. The shared
small-matrix modular formulas consume measured overlaps or a justified physical
action; no spatial symmetry automatically implies T, and missing T does not
negate supported intrinsic order. The interface retains finite nonorthogonality
and does not repair a result to a target matrix.

All 52 focused controls passed, including native/dense references, fermionic
cuts and signs, nonorthogonal candidates, explicit truncation/refinement,
source preservation, cross-frame overlaps and applicable action conventions.
The code is selected from numerical source `462eb7b83`; exact publication
commands and logs are in `WORK/numerical-split-delivery-20261010-K9fMU0`.

These checks qualify the operations and their composition. Reliable low-energy
state selection, physical cut applicability, finite-size analysis and autonomous
research conclusions remain separate scientific responsibilities. No completed
six-model DMRG campaign or general T-extraction guarantee is asserted here.
