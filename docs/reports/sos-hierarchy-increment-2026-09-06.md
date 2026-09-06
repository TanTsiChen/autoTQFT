# Higher SOS levels and exact charge-product compilation

This dated experiment tests whether larger shared operator spans improve the
two remaining finite-model total-energy comparisons to `1e-4`. The scientific
owner is the [SDP evidence contract](../design/sdp-ground-energy-evidence-candidate.md).
The exact model definitions, conventions, sectors and reference review remain
in the [local-enrichment report](local-sos-enrichment-2026-09-05.md); the prior
incumbents are retained in the [shared-correlation report](shared-correlation-sos-2026-09-05.md).
An exact SOS lower bound compared with a numerical ED/DMRG reference does not
establish a certified two-sided energy bracket. Neither higher-level trial
reaches the comparison target. No nonexistence or hierarchy impossibility
claim follows from either trial.

## Selected hierarchy increments

Commit `9d74a94e6eb4c5dd26f4261200f5788de8b2b922` extends the existing shared
particle constructor with density degrees three and four. Every existing
word remains, and every distinct-site product of Z operators through the
declared density degree enters the same neutral Gram block. Charged blocks,
all coefficient equations and all number/hopping localizers remain. This is
a nested density subhierarchy, not full Pauli weight three or four. The
twelve-site word counts are 631, 851 and 1,346; degree selection is independent
of particle number. The construction consumes no ED data, full-system RDM,
or occupation-sector state basis. The CAR versions preserve Jordan--Wigner
signs. Degree four has focused qualification but no real twelve-site trial
in this report.

The Heisenberg trial uses the already implemented connected-plaquette level:
all connected triples plus every graph four-cycle, in shared blocks by charge.
It raises the 3x3 span from 1,486 to 2,215 words. The Hamiltonian is the periodic
anisotropic nearest-neighbor model with Jx=1 and Jy=2/3, in N=4 (Sz=1/2).
No diagonal J1-J2 model or global-SU(2) scope is substituted.

Old Gram certificates embed into the enlarged spaces by exact word injection.
This proves monotonicity of the mathematical relaxation optima. It does not
prove monotonicity of incomplete numerical solves followed by exact repair.

## Frozen real computations

Both attempts consume clean persistent snapshots of `9d74a94e`, with separate
fresh external output roots. Each actual worker ran in a named tmux `compute`
window and had one read-only `progress` watcher. The declared limit was 1,800
CPU seconds per worker, one BLAS/solver thread, and at most two concurrent
distinct model units after a memory-headroom check. The initial 8 GiB memory
estimate was not an enforced limit: the Heisenberg task exceeded it. No
partial solver state was resumed and neither running snapshot was modified.

Both commands use `--sos-only --solver SCS --solver-tolerance 1e-7
--solver-progress --sparse-multipliers --denominator-limit 1000000000` with a
fresh `--out`. The remaining scientific options and resource outcomes are:

| Unit | Honeycomb hard-core boson | Heisenberg |
|---|---|---|
| Case and size | `honeycomb_hardcore_boson`, `3x2`, N=3 | `heisenberg_square`, `3x3`, N=4 |
| Level | `sdp-u1-shared-particle-density-3` | `sdp-u1-connected-plaquettes` |
| Translations | `3x2x2` | `3x3` |
| Additional options | `--sector-diagonal-repair` | `--real-gram --real-momentum-irreps` |
| Maximum iterations | 8,000 | 3,000 |
| Words / original charge blocks | 851 / 5 | 2,215 / 9 |
| Original coefficient equations | 56,894 | 91,702 |
| Reduced PSD cones / largest size | 30 / 150 | 45 / 130 |
| Wall seconds | 1,533.46 | 1,809.74 |
| Maximum resident bytes | 3,171,794,944 | 15,788,376,064 |
| Swaps | 0 | 0 |
| Exit | 0, retained exact certificate | 152, CPU-limit signal 24 |

The honeycomb numerical objective is `-7.171437071246938`, approximately
`0.007631707824` below the numerical reference. SCS returned
`optimal_inaccurate` at 8,000 iterations, with primal residual
`9.3684954174e-5`, dual residual `1.4155739692e-6` and native gap
`1.8475704637e-5`. These are diagnostics, not a certified SDP optimum.
The exact repaired lower bound is **`-7.316792040195`**, which is worse than
the prior incumbent. Per-block sector repair paid `0.145354969195` over five
repair iterations, with 11,208 residual absorptions. All exact PSD and full
operator-identity checks succeeded; all retained payload hashes and document
identifiers were reopened. Numerical preparation took 27.87 seconds, the
solver 579.27 seconds, and the complete level 1,520.44 seconds. Rounding,
repair and exact replay together took approximately 873.3 seconds. The old
incumbent is retained, rather than replacing it with this weaker certificate.

The Heisenberg compilation took approximately 586 seconds. Translation and
native-cone preparation extended the interval before `program.solve` to
approximately 916 seconds. Real momentum pairing reduced packed columns
from 98,994 to 52,038. The process exhausted its CPU budget without returning
a numerical solution or any certificate. Buffered native output prevents
attributing the remaining time reliably among CVXPY canonicalization, native
factorization and solver iterations. The result is resource exhaustion only.
The peak resident memory was about 14.7 GiB, above the initial estimate.

Commit `9653e3f5` fixes the observation issue by flushing each successful
native solver write. Disconnected observation and injected solver failure
still preserve scientific behavior. This fix did not alter the frozen trials.

## Exact implementation improvement

Commit `38acaaee06811f218619737e3c316c93514e232b` tensors complete exact
one-site charge-word Gram products before expanding Pauli sums. The prior
implementation expanded both factors first, producing avoidable intermediate
terms. Every resulting dyadic coefficient and every original constraint row
is preserved. Complete Hermitian charge-matrix replay also uses this local
table, after checking real symmetry and imaginary antisymmetry exactly.
Non-Hermitian inputs and Hamiltonian-dependent optimality blocks retain the
general expansion. Replay still uses basis operators and certificate matrices,
without consulting the compiled coefficient rows. Sharing this kernel does
not constitute algorithmically independent verification.

A matched single-thread compilation of the full 514-word 3x3 Heisenberg
triangle problem, N=4, sparse multipliers, has 18,439 equations. Frozen
`9d74a94e` took 17.3880 seconds; the new implementation took 7.3947 seconds,
about 2.35 times faster in this probe. The complete 23,548,763-byte problem
files are byte-identical, with SHA-256
`a91fe940d1fd7b10dd981df18e7c759fdfe435b56c69e40a0f20ec0850ba32ea`.
This is a compiler timing comparison, not an end-to-end solver speedup.

Qualification covers all 1,296 two-site word pairs over I/X/Y/Z/+/- and all
4,096 three-site pairs over I/Z/+/-, comparing with multiplication after
generic Pauli expansion. Complete problem bytes and nonsolution matrix
expansions over QQ and QQ(sqrt(2)) agree; a non-Hermitian mutation exercises
the general fallback. The full exact SDP suite passes. Higher-density and
existing shared-particle controls cover exact old-certificate injection,
reduced/unreduced numerical solves, boson/CAR translation signs and complete
certificate replay. Native observation/failure controls pass. Structural
inventories, scientific references and scoped privacy checks pass. No release
or full ordinary pre-push gate is claimed for this increment.

A subsequent full replay of the completed 851-word honeycomb problem and
certificate uses clean frozen `38acaaee`, one thread and a 1,200-CPU-second
limit. Its persistent run basename is `sos-charge-replay-38acaaee-20260906`.
The original Hamiltonian and sector are reconstructed and all three document
payloads reopened before verification. Every PSD block and the complete
2,191-term operator identity pass. The regenerated receipt is byte-identical
to the retained receipt below. Verification takes 136.97 seconds, including
12.19 seconds for operator expansion and identity; the whole replay command
takes 140.80 seconds, uses 1,704,722,432 resident bytes and exits zero with no
swaps. This qualifies persistence of this complete certificate under the new
implementation. It is not an independent verifier or a new energy result.
The replay excludes numerical solving and certificate repair, so its total
time must not be compared with the earlier 873.3-second combined phase.
The completed replay log SHA-256 is
`b9458769688d06526f17a7cbb919502f75208edcf2c3f389d53f636b9f083d95`.

## Retained evidence and remaining precision

The run-directory basenames are
`sos-hierarchy-honeycomb-density3-9d74a94e-20260906` and
`sos-hierarchy-heisenberg-plaquettes-9d74a94e-20260906`. Persistent source
snapshots, launch commands, progress logs and terminal exit files remain
outside the checkout. The honeycomb Hamiltonian identifier is
`exact-pauli-hamiltonian-sha256-2c98c6769cccbca8069ef3cca5f292f577ed94bbdebf13a76f74151febcabdaa`.

| Honeycomb retained document | Bytes | SHA-256 |
|---|---:|---|
| Problem | 59,698,804 | `6cba8f3879441a78ae2ca3b607f9dcfc52584303d4915bcaf61fa29eef613a13` |
| Certificate | 81,186,992 | `88f284d0ee4ec18dae16648ea17b7247072b1c6d2c9448b8a46004ad2ed5b812` |
| Receipt | 1,844 | `92c83583f10ac71743a916e4777ec58e1391dd51064edd90f73844613bbe0f5b` |

The completed honeycomb result JSON has SHA-256
`3f3683ee80da0a75f6f420d520c29b90cbf1e92efac1cf054bd2e875f78dc427`.
Its log SHA-256 is
`c4cd7d414f760a2b62766f15e261d539f4ee032e620d825c7f39aa13aff6d4f6`;
the Heisenberg log SHA-256 is
`b5ff46daf57fd266fea2d15a8fc874d741860a854b6a9f9d12b0c0fe6dec7bc8`.

| Model and fixed sector | Best certified lower bound | Numerical reference difference | Comparison target |
|---|---:|---:|---|
| Honeycomb spinless fermion 3x2, N=2 | -4.780593095405 | 0.000014631691 | met previously |
| Checkerboard hard-core boson 4x2, N=2 | -4.090232500588 | 0.000054624208 | met previously |
| Honeycomb hard-core boson 3x2, N=3 | -7.182115370621 | 0.018310007198 | unmet |
| Heisenberg 3x3, N=4 | -3.413110184524 | 0.086877042306 | unmet |

The two N=2 targets were not rerun. These experiments do not complete the
four-target task. Before another expensive level increase, the remaining
method work should address exact sector-null relations, numerical conditioning
and certificate repair, with a small exact control and a measured complete
workload. Those improvements are proposed work, not implemented results or a
guarantee of `1e-4` at any fixed level.
