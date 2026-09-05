# Ground-state optimality and full adjoint SU(2) for truncated SOS

Implementation source: `4f501154ac9e2fc4107f96d23db3587771781368`.
Exact-field Fourier follow-up: `13ee8506`.
Scientific owner: [SDP evidence contract](../design/sdp-ground-energy-evidence-candidate.md).
This is a finite-model algorithm experiment, not a release, a proof of SDP
optimality, or a guarantee of scalable absolute total-energy accuracy `1e-4`.

## What QMBCertify actually establishes in the comparison

The read-only source audit checked public HEAD
`0b152dfcd9bcde3403aa4d967642ce5261c80712`, including
[the examples](https://github.com/wangjie212/QMBCertify/blob/0b152dfcd9bcde3403aa4d967642ce5261c80712/examples/ground_state.jl),
[basis and symmetry construction](https://github.com/wangjie212/QMBCertify/blob/0b152dfcd9bcde3403aa4d967642ce5261c80712/src/basic_function.jl),
and [optimality assembly](https://github.com/wangjie212/QMBCertify/blob/0b152dfcd9bcde3403aa4d967642ce5261c80712/src/bound_gsp.jl).
No external source was copied or QMBCertify solver run claimed.

The square-lattice `d=4` example uses structured three-site and plaquette
four-site monomials, Fourier translation blocks, and MOSEK. It explicitly
sets `lso=0,pso=0,rdm=0`. Its results therefore cannot be attributed to enabled
ground-state optimality. `SU2_symmetry` adds selected moment relations,
not a general continuous-SU(2) multiplicity decomposition. Conversely, the
first ten-spin chain example uses `rdm=10`, a full-chain RDM in that example;
it is not our scalable truncated target.

Published energies below are per site; the last column is our arithmetic
conversion, not a rigorous two-sided error enclosure. The square references
are Monte Carlo, not exact certificates. Source: [paper, Tables 2 and 9](https://arxiv.org/html/2310.05844v5).

| Published model | Sites | SDP/site | Reference/site | Total-energy difference |
|---|---:|---:|---:|---:|
| Heisenberg chain | 100 | -0.443593 | DMRG -0.443229 | about 0.0364 |
| Square Heisenberg 4x4 | 16 | -0.70305078 | MC -0.7017777 | about 0.0203693 |
| Square Heisenberg 10x10 | 100 | -0.68003093 | MC -0.6715494 | about 0.848153 |

The paper reports approximately 1.8, 9.7 and 21 hours per 2D data point for
L=6,8,10, using one CPU core and a 128 GB machine ([Appendix H](https://arxiv.org/html/2310.05844v5)).
These are not universal `1e-4` total-energy or short-runtime results.
Our 3x3 periodic rectangle is additionally an odd, frustrated torus with
Jx=1,Jy=2/3; it is not their even isotropic square. Geometry, operator span,
normalization and numerical/certificate error must be separated. A causal
attribution to any single feature would require a matched ablation.

## Implemented mechanisms and qualification

Stationarity now binds explicit Hermitian probes A and derives `i[H,A]`
exactly. Its eigenstate-expectation role is distinct from a sector-annihilating
operator. Local ground optimality uses PSD multipliers of
`D_rc=Q_r^dag H Q_c-{Q_r^dag Q_c,H}/2`. The compiler rejects any PSD probe
that changes the selected particle number. In a ground state,
`<D_rc>=<Q_r^dag(H-E0)Q_c>` is PSD; in an excited state it need not be.
No E0, ED vector, singlet assumption or frustration-free assumption is input.
Rounding fixes the complete exact D contribution before ordinary SOHS repair;
it never substitutes a scalar trace for that operator.

Full SU(2) acts on the **declared truncated operator span**, not a full-system
Hilbert basis. Rational highest-weight kernels, all ladder components and
all multiplicities are retained. On the 514-word 3x3 triangle span, J=0,1,2,3
have multiplicities 43,63,48,6. This preserves the global relaxation value;
it is not by itself a strengthening. This first implementation does not yet
combine those multiplicity blocks with translation or an antiunitary block
reduction. It accepts scalar constraint lists and globally invariant energy
scopes, not arbitrary fixed-Sz scopes.

The separate U(1) Heisenberg optimality level retains the original N=4
problem, number localizers, real-Gram reduction and translations. Both new
Heisenberg profiles add all 42 connected-triple chirality probes and all 18
bond PSD blocks. Global bond probes have 15 nonidentity Pauli words; sector
bond probes have five neutral words. The particle star profiles retain U(1),
their local star cones, signed CAR translations where applicable, exact JW
strings, and every physical hopping edge. Added PSD probes are just the two
bond densities. No full-cluster/full-sector fallback is present.

Focused checks passed:

- Complete three-site operator-space dimension, highest/lowest-weight
  identities and magnetic norms; nonzero-angle rotations of generic PSD
  multiplicity matrices; reduced/unreduced numerical agreement.
- Independent dense evaluation of every local-optimality matrix on a
  noncommuting frustrated four-spin control, plus the single-spin excited
  state counterexample and rejection of charged sector probes.
- Typed-role, coefficient, block-boundary and form mutation rejection;
  algebraic-field optimality coefficients; exact direct-sum PSD controls.
- Exact repaired lower certificates for SU(2), U(1), hard-core and CAR
  controls; no degradation of the numerical relaxation under added
  optimality on matched controls. No exactness of the CAR star level is
  claimed: its remaining ED gap is explicitly allowed by the test.
- A failed observer preserves certificate bytes; legacy global and
  number-localized control problems reproduce the pre-change exact bytes.
- Full existing numerical SDP, exact SDP, model reconstruction/symmetry,
  and bridge suites; lifecycle and gate routing inventories; privacy scan
  and its self-test.

An `optimal_inaccurate` control objective exceeded ED by about `2.8e-7`;
exact repair returned a lower bound below ED. This is why solver status and
displayed digits are never substituted for certificate replay.

## Bounded Heisenberg 3x3 comparison

Frozen source basename: `sos-su2-4f501154`.
Fresh external run-root basename: `sos-su2-4f501154-20260905`.
The computation runs in the same-named tmux session's `compute` window;
`progress` is a read-only log follower. One worker, one BLAS thread, a chosen
8 GiB observed-memory budget, SCS tolerance `1e-7`, maximum 20,000 iterations,
and rationalization denominator limit `10^9` apply to each unit. Reaching an
iteration limit is not acceptance, refutation, or SDP-optimum evidence.

Three independent CLI units use the existing committed result/evidence writer:

```sh
python -u -B prototype/sos_dmrg_comparison_candidate.py \
  --cases heisenberg_square --sizes 3x3 --sos-only \
  --solver SCS --solver-tolerance 1e-7 --solver-max-iterations 20000 \
  --denominator-limit 1000000000 --solver-progress \
  --levels sdp-su2-triangle --out "$RUN_ROOT/su2-base"

# Same common arguments, separate outputs:
# --levels sdp-su2-triangle-optimality --out "$RUN_ROOT/su2-optimality"
# --levels sdp-u1-triangle-optimality --translation-shape 3x3 --real-gram \
#   --out "$RUN_ROOT/u1-optimality"
```

The terminal artifacts per unit are `sos_dmrg_comparison_results.json` and
the retained exact problem, certificate and receipt. Resume may skip only a
whole reopened, independently validated unit under identical inputs and
source. Intermediate solver or verifier state is not a resume boundary.
The source snapshot remains unchanged while any unit consumes it.

The first three units completed. All nine retained payloads were reopened
with matching SHA-256 hashes and document identifiers. Each accepted bound
passed the complete exact PSD and operator-identity replay during the run.
The reference Hamiltonian id is
`exact-pauli-hamiltonian-sha256-eb4ac103f48a80f99d0dd5b1aaf5069903d295bbbb95f2edf2f52925e45268f7`.
Numerical ED is -3.3262331422178963; retained DMRG at chi=64 is
-3.3262331422178897. Both references have global scope; the model suite also
independently checked equality with the N=4 energy. They are not certified
upper bounds and are never SOS inputs.

| Level and symmetry/scope | Numerical objective | Exact certified lower bound | Difference from ED reference | Level wall seconds |
|---|---:|---:|---:|---:|
| Previous U(1), translations, real Gram, N=4 incumbent | historical | -3.413110184524 | 0.0868770 | prior run |
| Full SU(2), global triangle baseline | -3.534512731537 | -3.534549129882 | 0.2083160 | 75.1 |
| Full SU(2), global triangle + stationarity + bond optimality | -3.534511813309 | -3.534534776464 | 0.2083016 | 211.8 |
| U(1), translations, real Gram, N=4 + optimality, first assembly | -3.412773067754 | -3.414464671880 | 0.0882315 | 402.4 |
| Same U(1) problem, exact-field Fourier assembly | -3.412773081746 | -3.414464382884 | 0.0882312 | 402.7 |

Both SU(2) solves returned `optimal`, but this is numerical status, not a
proof of the SDP optimum. The global numerical difference is about `9e-7`;
there is no resolved material improvement from these local probes. The
U(1) solve reached the declared iteration limit (`optimal_inaccurate`), so
its apparent numerical improvement must not be read as an improvement of
the exact relaxation value. Its repaired bound is weaker than the incumbent;
the incumbent remains the best retained Heisenberg bound.

The U(1) log exposed `floating-coefficient-fallback`: optimality introduces
H-dependent coefficients such as 1/6, outside the old binary-exact Fourier
fast path. Commit `13ee8506` reads the original exact coefficient table and
cancels in `F+F sqrt(3)`, including the case where sqrt(3) already lies in F.
Synthetic rational/algebraic cancellation tests retain a true `1e-40` entry,
and a three-spin 1/6-coupling control agrees before/after translation and
produces exact certificates. The complete numerical regression suite also
passes. This removes an unnecessary floating assembly path; it does not
establish that this path was the sole cause of nonconvergence.

The matched follow-up uses frozen source basename `sos-optfield-13ee8506`,
external run-root basename `sos-optfield-13ee8506-20260905`, and only the U(1)
optimality command above, with unchanged tolerances, iteration budget and
rounding denominator. No source or result from the first run is rewritten.
It completed with `optimal_inaccurate` at the same iteration limit and nearly
the same result. The two U(1) problem files have identical SHA-256
`22b3fe7e9a016609e2df42be3a6d941ebbb9996f52916f3d95a31fc1d7de50ed`.
All three follow-up payload hashes and document identifiers were reopened;
the certificate passed full exact replay during the computation. Its
certificate id is
`sdp-dual-certificate-sha256-4cdfd4b99ea08e6b7f3404b8b73cc33cee98913f7fa1e2679befc29564c0b2c4`.
This matched experiment does not support attributing the nonconvergence to
the former floating assembly alone. Both compute windows exited successfully,
and their read-only progress followers were stopped. No calculation remains
running for this experiment.

The implemented mechanisms therefore do not establish the requested `1e-4`
accuracy. In particular, full SU(2) is a lossless reduction of the selected
global SDP, not a way to keep fixed-Sz localizers in an invariant ensemble.
The present local optimality family is limited to the explicitly declared
probes; it is not every constraint in the infinite hierarchy. A substantive
next precision experiment is structured connected-three-site/plaquette
operator **cross correlations in a shared Gram space**, aided by joint
translation/SU(2) reduction, not independent local PSD cones alone and not a
complete-system RDM. This is a direction to test, not a promised accuracy.

The larger honeycomb/checkerboard tests were not rerun in this experiment.
Their opt-in number-preserving profiles passed small hard-core/CAR controls;
no new precision claim for those larger tests follows from implementation.
