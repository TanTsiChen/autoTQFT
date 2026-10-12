# Six-model scientific receiving closeout

Both six-model campaigns have completed independent receiving at their stated
finite-system scope. The first allowed autonomous method selection and all six
studies selected ED. The second explicitly requested small ED followed by
finite DMRG, with the agent choosing geometries and numerical parameters.
It qualifies actual MPS optimization and measurement, not an unconstrained
decision to choose DMRG for every model.

The second campaign used frozen source `462eb7b83`, fresh outputs and the
same general research question with anonymous public lattice-contract inputs
and separate physical conditions. No theoretical target, successful geometry,
bond schedule or retained state was supplied. Operational environment and
host-continuation interventions are recorded in the original trajectories;
these are resumed studies, not a claim of uninterrupted execution.

## Received evidence

The autonomous ED campaign has 95 independent state, entropy and modular
checks over 40 commands. The explicit ED/DMRG campaign now has 3,782 independent
comparisons across all six studies:

| Model | Checks | Actual finite-DMRG evidence and interpretation |
| --- | ---: | --- |
| Toric code | 34 | Cold solves at 2x2, 3x2 and 3x3; low-manifold searches; a 4x4 entropy-region study; native MES and physical modular actions. Finite intrinsic Z2 order is supported. |
| Honeycomb HCB | 181 | Rectangular 12-, 16- and 24-site studies and a compact 24-site torus; retained-state refinement and independent constrained partner. A finite two-sector chiral interpretation is supported, with universal TEE and unique TQFT assignment unresolved. |
| Checkerboard HCB | 3,288 | 16-, 24- and 32-factor tori, momentum blocks, constrained finite MPS, local projections, boundary controls, KP entropies, MES and modular branches. The combined finite evidence supports intrinsic order; no thermodynamic-gap or unique-T claim. |
| Honeycomb spinless fermion | 116 | Independently optimized 12-, 18- and 24-site MPS, matched ED spans and graded entropies/overlaps. Finite intrinsic-order evidence is supported, with compact-window, vacuum, spin-structure and framing limitations retained. |
| Ordered Ising | 67 | Cold rays at 3x3, 3x4 and 4x4, open-boundary control, constrained excitation and warm refinement. Local magnetism explains the doublet, including on a disk: contrary evidence for interpreting that doublet as intrinsic order. |
| Disordered Ising | 96 | 9-, 16- and 36-spin observations, constrained excitations, boundary and product-state-deformation controls. A conventional paramagnet is favored; there is no supported low manifold requiring nontrivial MES/S/T. |

Counts include individual bond matrices and modular branches; they are not
separate E2E studies or framework tests. Receiving reconstructs retained states,
uses independent Hamiltonian actions/Schmidt contractions where stated, and
reproduces saved observations. No state was optimized again to make a receiver
pass. Original failed attempts and negative results remain available.

Representative quantitative boundaries are:

- Toric: four-state manifold, gap about 4, buffered subtraction `ln(2)`,
  measured S unitarity defect about `6.0e-9`, and relative
  `T = diag(1,1,1,-1)` to finite numerical accuracy. Independent bit-level
  rotation/shear projections agree within `1.3e-14`; the shear includes its
  specified CNOT action.
- Honeycomb HCB: compact-pair width `0.001480`, exterior separation `0.556532`;
  three-cut S unitarity defect `0.05134`, matched ED/MPS S difference `0.000481`.
  One conditional relative-twist branch is `-0.06469-0.99791i`; alternatives
  and the actual `T*S` rotation convention remain explicit. Finite KP values
  span roughly `0.179`–`0.422` nats and do not establish universal TEE.
- Checkerboard: candidate-window widths `0.0088253`, `0.0102051`, `0.0246030`
  and exterior separations `0.0603058`, `0.1446758`, `0.0562740` at 16, 24,
  32 factors. All 64 three-cut S branches and 256 conditional relative-spin
  branches are reproduced. S defects `0.14545`–`0.26974` exceed matched
  ED/MPS entry differences, at most `0.001525`. The separate physical
  quarter-turn overlap has defect `0.08523`. Conditional spin differences
  are at most `0.003036`; branch ambiguity prevents unique T/framing claims.
- Fermion: the smallest ED/MPS principal overlap at 24 rectangular sites is
  `0.99999998462`; the largest refined physical residual is about `1.1e-5`.
  Raw S unitarity/symmetry defects are approximately `0.0394/0.00121` for
  symmetry-related 18-site cuts and `0.1644/0.4970` at 24 rectangular sites.
  The compact instance retains an interleaved density-active level in its
  four-state window rather than discarding it to fit a triplet. No universal
  TEE plateau or complete TQFT assignment is claimed.
- Ordered Ising: projected local Z eigenvalues approximately `+/-0.9921`
  distinguish the low pair. Disordered Ising: torus first gaps about
  `5.549`, `5.444`, `5.415` at lengths 3, 4, 6 support the conventional
  interpretation together with local and boundary observations.

Small reproduction discrepancies are not physical error bars. In particular,
finite KP subtraction is not automatically universal TEE; a boundary change is
not automatically a genus test; useful low-space evidence does not prove
complete spectral coverage; and a stable native DMRG flag alone does not
certify a low-energy state. The original trajectories exhibit and recover from
false stable high-energy candidates. Finite evidence may support intrinsic
order even when it does not identify a unique TQFT.

## Source, retention and publication boundary

Original ED evidence and its independent receivers remain in
`WORK/numerical-comparison-repairs-20261009-m58aj8x0` and
`WORK/numerical-pbs-six-receiving-20261009-mqddhgmk`. The ED/DMRG inputs,
source, trajectories, retained states and six receiver outputs remain in
`WORK/numerical-six-ed-dmrg-20261009-kvbt1mhy`, including `receiving/status.json`
and `receiving/case-NNN-independent.json`. Temporary extracted review copies
were removed after successful receiving; original science remains with its
recorded owners. Private host/account configuration is not published.

Main `aae848e5a` contains the accepted numerical foundations. This documentation
update receives the final Checkerboard result and corrects the previous
five-of-six status. It introduces no algorithm, tolerance, phase gate or new
scientific result, and does not relabel these campaigns as fresh runs on main.
The main numerical operation modules match the retained delivery source;
subsequent host, PBS and parallel-action increments have separate qualification.

The complete integrated release remains a separate acceptance obligation.
The larger kagome exchange/chirality investigation retains its unresolved
scientific scope and is outside the original six-model qualification. Catalog
inclusion is not scientific acceptance. Neither that longer investigation nor
a new catalogue requires rerunning completed studies for this receiving update.
