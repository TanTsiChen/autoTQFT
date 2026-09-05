# Triangle-aware SOS on the nine-spin Heisenberg torus

Historical experiment, 2026-09-05, at frozen source `8c0c7b67`. This is an
improvement of a finite-Hamiltonian certified lower bound, not a proof of
SOS optimality, a certified two-sided bracket, or a thermodynamic statement.
The contract and verifier boundary are in
[SDP ground-energy evidence](../design/sdp-ground-energy-evidence-candidate.md).

## Exact subject and targeted strengthening

The unchanged model has nine spin-one-half sites on a 3x3 periodic square
rectangle, horizontal exchange `Jx=1` and vertical exchange `Jy=2/3`, with
`S_i . S_j = (X_i X_j + Y_i Y_j + Z_i Z_j)/4`. These are anisotropic spatial
nearest-neighbor couplings, not diagonal next-nearest-neighbor J1--J2 bonds.
Its Hamiltonian ID is
`exact-pauli-hamiltonian-sha256-eb4ac103f48a80f99d0dd5b1aaf5069903d295bbbb95f2edf2f52925e45268f7`.

The declared sector remains `N=sum_i (I-Z_i)/2=4`, or total `Sz=1/2`.
Spin SU(2) invariance ensures this minimal-|Sz| sector contains a member of
every spin multiplet, so its ground energy also equals the global one.
No particular ground-state total spin, ED eigenvector, or ED energy is used
as an SOS constraint.

The old basis includes all Pauli-weight-at-most-two words, expressed in
U(1)-graded `I,Z,+,-` operators, with the number localizers `C` and all
`C Z_i`, where `C=Nhat-4`. The strengthened basis retains that entire span
and adds all 27 full-support three-site words on each of the six triangles
in the exact two-site support graph: three rows and three columns. No
triangle is sampled, and no cross-products between included words are
discarded. Zero-extension embeds every old feasible Gram certificate in the
new space, establishing monotonicity of the mathematical relaxation.

Separately, the operator basis, H and localizers are real matrices. Averaging
a feasible Gram certificate with its complex conjugate preserves PSD and
the full identity, permitting real symmetric Gram matrices. This is a
lossless cost reduction, not an additional constraint on physical states.
Inputs violating the exact reality test are refused when explicitly
requesting this reduction.

| Basis | Words | Charge-block sizes | Numerical real-cone entries |
|---|---:|---|---:|
| Weight two | 352 | 36,81,118,81,36 | 29,638 |
| Weight two plus all six triangles | 514 | 6,54,117,160,117,54,6 | 58,882 |

For comparison, the previous complex embedding of weight two had 118,552
cone entries. The augmented basis is not the full weight-three hierarchy.
Translations and reflections preserve the selected triangle set, but no
momentum-irrep or full SU(2)-irrep solver decomposition is claimed.

## Matched run and results

Both levels ran sequentially from the same persistent, immutable source
snapshot, in one tmux worker with BLAS limited to one thread. The command used
`--cases heisenberg_square --sizes 3x3 --sos-only --real-gram`
and `--levels sdp-u1-localized-weight-2,sdp-u1-triangle-weight-3`, with
`--denominator-limit 100000000`. Both use SCS tolerance `1e-6` and the same
50,000-iteration operational stop. Every coefficient equation is retained:
6,448 for weight two and 18,439 for the triangle-augmented level.

| Result | Certified lower bound | Untrusted solver objective | PSD repair loss |
|---|---:|---:|---:|
| Previously reported localized weight two (`7114f70d`) | -3.502999433 | -3.500914476766 | 0.002084933 |
| Matched real weight two | -3.50275784889 | -3.500922789564 | 0.00183505889 |
| Real triangle-augmented level | **-3.41760925513** | -3.412815157275 | 0.00479409513 |

Numerical ED is `-3.3262331422178963`; the unchanged operator's previous
chi=64 DMRG estimate is `-3.3262331422178897`. DMRG was not rerun. Global and
fixed-sector ED checks were rerun in the model tests and agree.
Neither floating result is an exact upper certificate.

Relative to the previously reported certified bound, the gap to numerical
ED decreases from `0.176766290782` to `0.091376112912`, a **48.31%** reduction.
Most of this gain is genuine relaxation strengthening, not different
rounding: the matched unrounded objective improves by about `0.08811`.
The remaining gap is not resolved by the six-triangle operator selection;
the calculation does not establish that this finite relaxation is optimal
or tight. In particular, the solver objective is not substituted for the
repaired certificate.

Weight two took about 86 seconds, including 23 seconds solving and 53 seconds
of exact repair/replay. The augmented level took about 245 seconds, including
66 seconds solving and 153 seconds of exact repair/replay. Total row time
was about 335 seconds. Sampled worker RSS stayed below 1 GiB; this is a
sampled observation, not a measured peak-memory guarantee. No larger lattice
or full weight-three run was launched.

## Retention, validation and default selection

The new output root is named `heisenberg-triangle-8c0c7b67-20260905`.
`sos_dmrg_comparison_results.json` has SHA-256
`1c857ca17f250b77a305e0effbaa778a6cac410bf3c3f80a87103139c05b21f2`.
It binds both levels to the same exact Hamiltonian and scope and names the
six canonical problem/certificate/receipt files under `exact/`. All six
files were reopened and their hashes checked. Both certificates passed the
unchanged exact PSD and full-operator-identity verifier before retention.
Hash reopening is a persistence check, not algorithmically independent
verification.

Focused controls check exact Pauli/charge-span closure, retention of every
weight-two word, all six expected triangles, lattice symmetry, the absence
of added triangles on the open 2x2 square, real versus complex optima on a
three-site control, exact certificate replay, and rejection of invalid
real-Gram requests. The progress route was exercised on success, an injected
solver failure, and a disconnected observer; observation failure leaves
scientific documents identical. Core SDP, model-reconstruction and structural
inventory checks pass. The full numerical-backend regression also passed from
the frozen `8c0c7b67` source, covering both CLARABEL and SCS, complex and real
models, quadratic-tower coefficients, fixed sectors, CAR and coarse-rounding
repair. No general development-gate or release claim follows.

The comparison now selects the triangle-augmented level for Heisenberg 3x3
and automatically uses real Gram matrices when its H is real. Other model
defaults are unchanged. Explicit `--levels` remains available for comparisons;
`--real-gram` can request the checked reduction for other supported levels.
This default routing change does not alter the frozen experiment bytes.
