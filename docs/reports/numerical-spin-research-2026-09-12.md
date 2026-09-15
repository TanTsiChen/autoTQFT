# Anonymous spin-1 numerical research qualification, 2026-09-12

A real numerical role on receiving source `592cdd23` receives an anonymous
spin-1 Hamiltonian and a resource policy, without benchmark labels, expected
multiplicities, geometry recipes or external answers. It completes eight
experiments, six measurements and one size comparison before freezing its
analysis. Independent reference work begins after that freeze.

## Research behavior

The role identifies the declared exchange and single-ion operators. It chooses
open 2x2, 3x2, 2x3, 4x2, 2x4 and 3x3 geometries, plus periodic 2x2 and 3x3,
at the supplied couplings. Complete small spectra establish finite-size
uniqueness; the four larger iterative returns retain unresolved lowest-index
coverage in the role's original analysis.

The role distinguishes a ground-plus-excited-doublet span from ground-state
degeneracy. It follows complete local-region algebra witnesses with explicit
quadrupole, oriented spin-chirality and connected magnetic products. In the
periodic 3x3 close pair, strong imaginary off-diagonal chirality would be missed
by inspecting only individual-state density matrices. It distinguishes a
transition between split levels from spontaneous order.

It preserves both strip orientations, doubled bond occurrences on length-two
periodic directions, odd-cycle frustration and the shortage of commensurate
two-dimensional sizes. It declines a thermodynamic gap fit and premature
TEE/MES/modular inference, and proposes translated chirality correlations,
symmetry measurements, boundary controls and perturbations as follow-ups.
These are useful evidence-driven choices, not a demonstrated phase or a
general autonomous-research success rate.

## Independent spectrum and measurement assessment

The independent Hamiltonian uses native QuSpin spin-1 ladder and diagonal
operators, explicit geometric bond occurrences, and an adapter checked against
every native local Sz diagonal. It uses neither the production local-operator
definitions nor its Hamiltonian/sector compiler.

For the four larger cases, all total-Sz blocks are accounted for, every
off-block matrix entry is zero, and standard real Hermitian LAPACK `evd`
diagonalizes every block completely. Merging all block spectra supplies the
complete unrestricted energy denominator. Only needed reference columns are
expanded into the full physical space; every cluster intersecting the requested
boundary is retained completely. Small cases use unreduced complete dense
references. The underlying dense library is shared; independent physical
assembly does not mean an independent LAPACK implementation.

The common evaluator at `be4d6a45` now accepts those complete energy arrays
with only the needed reference clusters. It still refuses a shortened physical
denominator or a missing boundary-cluster direction. Its 42 focused controls
pass, including incorrect energies, states, multiplicities and degenerate cuts.

All **8/8** actual returns pass against **54,108** complete reference energies,
covering all **1,668** returned columns. Comparison tolerances were fixed before
assessment: energy 2e-10, subspace 1e-7, cluster separation 2e-10.

| Quantity | Largest discrepancy |
| --- | ---: |
| Independently assembled Hamiltonian entries | 0 |
| Ordered returned energies | 4.89e-14 |
| Resolved eigenspaces / boundary-cluster containment | 5.04e-9 |
| All six actual measurements | 3.47e-15 |

Products and connected correlators use native QuSpin actions on the **same
retained state columns**. Region diagnostics use native partial traces,
polarization of coherent superpositions to recover transition density matrices,
and an independently assembled complete Hermitian operator basis. They check
the induced norm, upper estimate, mean density and explicit distinguishing
witness. No basis alignment is fitted to improve a measurement comparison.

The original analysis is unchanged by these later reference results. All 147
original numerical files survive assessment and public reopen unchanged, with
every eigensolver and Hamiltonian compiler disabled during reopen.

## Costs and limitations

All Hamiltonians, states, work arrays and reference solves use float64; complex
observables and physical coherent superpositions use complex128. Integer
coordinates and charges remain exact.

Each actual C job has two explicitly allocated threads. The 3x3 open and
periodic jobs take 3.27 and 9.38 seconds, including their declared execution
stages, with sampled peaks of 401 and 464 MB. Actual job launches do not overlap
in this short workload; it does not qualify concurrent heavy-job throughput.
The eight-case external assessment takes 12.50 seconds at four allocated
threads and peaks at 1.164 GB across the process. Its complete-sector algorithm,
allocation and execution scope differ, so these timings do not select a
winning backend.

The role takes 1,484.8 seconds and makes 187 tool calls, including 138 reads.
Scientific interpretation and evidence access dominate the short ED work.
A future improvement should address a demonstrated evidence-consumption need
in the existing tools. Neither a wall-time kill nor another manager follows
from this observation. One refused text-resource lookup is retained and
corrected; failed native solve attempts remain in the original run records.

Work key `numerical-ed-release-_jba1xca` retains the frozen role, complete
reference spectra/columns, native Hamiltonians, comparison records and costs.
The reference driver hash is
`800b13750e882f08aed39aa873a889ec6b29ee0013920ec9786a012bb3f220f1`;
the frozen analysis hash is
`8c8e870d6e57e757bec91c7781d15cce2c6522f95547b1c62d1f7459d8736774`.

Next, connect global accounting of retained conserved-sector spectra to ordinary
numerical research. Interacting adiabatic paths, useful perturbation/geometry
continuation, difficult forward-precision cases and broader autonomous research
remain open. This bounded qualification does not establish general numerical
release or product admission.
