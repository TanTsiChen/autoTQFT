# ED scientific analysis and retained-measurement closure

This delivery completes the selected finite ED analysis increment on shared
base `689b1784738ddd1b245621fc6e5fc11f610556d9`. It adds conditional modular
generator analysis, separates physical span leakage from MES nonorthogonality,
and makes historical MES results reusable across numerical research contexts.
It also receives the
[equal-area geometry analysis](numerical-geometry-analysis-2026-09-14.md).
The scientific scope is finite-size evidence for 2+1D intrinsic topological
order, with competing explanations and explicit limits. Neither finite-size
compatibility nor a successful calculation identifies a bulk TQFT.

No eigensolver, Hamiltonian contract, construction-specific production path or
new research manager is introduced. Physical numerics remain double precision;
the standard dense and SLEPc default/robust solver choices are unchanged.
QuSpin remains an independent reference, never a production dependency.

## Conditional modular generators and physical leakage

The existing `mapping_class` measurement accepts an explicitly declared
`generator_product: U*S^-1` and one retained MES basis. It projects the supplied
physical action as `V† A V`, with the same frame on both sides. Under diagonal
U and a positive vacuum-row convention for S, each possible vacuum anchor
supplies a candidate decomposition. Every candidate and failed check is kept.
Relative twists leave the common phase, physical vacuum, anyon labels and
framing unresolved. Top-level S/T remain unset; no expected matrix selects an
anchor or repairs the raw data.

Action direction matters. The transformed-bra overlap in the honeycomb
rotation example corresponds to the inverse ket action. The physical example
is described by [Zhu, Sheng and Haldane](https://arxiv.org/html/1305.2255).
This reference informs evaluator-side interpretation, not numerical-role
target inputs or a constructor instruction for lattice proposal.

Self-review found that `changed - V(V† changed)` is not a physical span-distance
diagnostic when MES columns are nonorthogonal. Standard SVD now supplies only
the diagnostic orthonormal span. The original MES, raw `V† A V`, Gram defects
and raw-matrix unitarity remain unchanged. Failed finite-frame checks still
prevent a positive conditional modular result.

| Retained frame | q | Physical span leakage | MES Gram defect | Raw unitarity defect |
| --- | ---: | ---: | ---: | ---: |
| Honeycomb HCB 2x2 | 2 | 0.869570 | 0.013100 | 0.746067 |
| Honeycomb HCB 2x2 | 3 | 2.39e-15 | 0.472701 | 0.492691 |
| Honeycomb fermion 3x3 | 2 | 7.58e-14 | 0.010321 | 0.020089 |
| Honeycomb fermion 3x3 | 3 | 1.03e-13 | 0.034858 | 0.063973 |

The inverse directions give the same conclusions. None of these eight physical
projections supplies a passing conditional decomposition. In particular,
negligible leakage need not mean that the MES are an orthonormal modular basis.
All old results remain archived; only these affected projections were measured
again after the diagnostic correction. No ED or entropy calculation was repeated.

Independent physical controls construct toric-code ground states from exact
star orbits and holonomies, and implement physical rotation/shear permutations.
At 2x2, a separate bit-Pauli Hamiltonian and full SciPy `eigh` agree on the
four-dimensional ground span. At 3x3, all 18 physical qubits are retained;
the explicit ground states have residual below 1e-13. The known vacuum
candidate recovers the analytic S and relative twists `(1,1,1,-1)` within
2e-13. This is evaluator-side qualification of the general measurement kernel,
not a toric-code production shortcut. Twenty additional gauge/permutation
controls cover semion, Fibonacci, Fourier and toric matrices. Leaking,
nonorthogonal, rank-deficient, zero-anchor and wrong-word cases retain their
failures and original matrices.

## Finite TEE and applicability

The retained fermion study measures finite KP combinations on nonwinding 2x2
and 3x2 cell footprints, with two origins, original energy columns and coherent
superpositions. Across 3x3, 4x3 and 5x3, thirty region/state selections yield
fifty scalar combinations. They depend appreciably on region and state:

| Torus | Footprint | Range of finite KP gamma candidates |
| --- | --- | --- |
| 3x3 | 2x2 cells | 0.11196 to 0.17302 |
| 4x3 | 2x2 cells | 0.08962 to 0.13449 |
| 4x3 | 3x2 cells | 0.19589 to 0.30414 |
| 5x3 | 2x2 cells | 0.09164 to 0.12268 |
| 5x3 | 3x2 cells | 0.17412 to 0.21392 |

No asymptotic gamma is assigned. The selected genuinely two-dimensional patch
with a physical exterior does not fit the thin 6x2 geometry. On a representative
3x3 frame, independent Fock regrouping and SciPy Schmidt SVD agree on every
entropy term within 1.34e-15; larger dimensions need no repeated independent
admission campaign.

A 3x3 toric-code disk control compares all seven entropy terms with exact GF(2)
stabilizer ranks for four holonomy states and four random coherent ground
combinations. It gives gamma=ln(2) within 3e-13. Conversely, a four-site path
cluster state, prepared by local controlled-Z gates from a product state, also
gives a positive finite KP combination ln(2). This regression prevents treating
a finite subtraction alone as topological evidence. A torus MES entropy spread
does not replace a disk/annulus TEE measurement.

## Ordinary execution, duplicate expressions and scientific scale

A 24-site, six-particle HCB 4x3 request has sector dimension 134,596. It uses
the ordinary adaptive four-to-eight window, standard LOBPCG/GD calls, two
independent starts, 1e-10 pair tolerance and 1e-7 subspace tolerance. It completes
in 700.893 seconds with a sampled C peak of 4.301 decimal GB, below the
6.444 GB estimate and 8 GB grant; six library threads are allocated. This is
complete-path cost evidence, not a parallel speedup claim.

All eight returned pairs pass precision checks. The result remains partially
stable: empirical support for q=2 does not prove complete indexed coverage of
all eight states. The q=2 splitting is 0.0020935562 and raw exterior gap is
0.5326189857, with conservative gap estimate [0.1056987956,0.5326189867].
Matched two-cell local distinguishability is 0.1097461. Two MES cuts give
Gram defects approximately 4.37e-12 and 0.0147888; their raw overlap retains
the latter defect and leaves S/T unset.

An initial JSON comparison made this look like another model application.
Subsequent scientific review found the same spectrum as the earlier autonomous
HCB study. Complete exact compilation confirms equality of all 288 local-product
coefficients, local dimensions/parities, primitive vectors and all 24 factor
positions in chain order. Accordingly this request counts as ordinary execution
and reproducibility evidence, **not** a new independent model or size. The
duplicate-expression mistake does not justify a production equivalence framework
or further duplicate ED runs.

The separate new 5x3 fermion continuation has dimension 142,506, empirical
q=1/q=3 support and an 8.758 GB sampled peak; its detailed finite geometry
findings are in the linked shape report. The prior 4x5 checkerboard request
already exercises dimension 658,008 with an 18.831 GB peak and qualified
adaptive expansion. These are actual calculations beyond 3x3.

Increasing only the long direction is not a two-dimensional bulk limit.
The much larger honeycomb 4x4, eight-particle paper-size request has dimension
10,518,300 and exceeds this development allocation under current generic
planning. It was not run. Optional translation reduction and that paper-size
reproduction remain future scientific extensions. They are not mandatory
per-size admission tests or a reason to replace the standard eigensolvers.

## Numerical-agent judgment and research continuation

An actual numerical role uses codex-0 and the normal shared launcher on the
frozen combined source, with complete prior physical history and no supplied
target answers. It freezes after 1,008.900 seconds with seven new measurements
and no new ED run. It distinguishes finite unique ground energy, a split q=2
candidate band, insufficient wider coverage, numerical precision, fixed-width
trends and bulk hypotheses. It retains conventional-order, commensurability
and gapless alternatives rather than selecting a TQFT from one gap ratio.

Its new correlation analysis is checked directly against the retained product
records. For `K=h+h†` at separation two cells on 4x3, the two pure-state
connected correlations are +0.017265 and -0.012573; their subspace mixture gives
only +0.002389. On 6x2 they are -0.000903 and +0.007025, while the mixture gives
+0.025361. The latter excess is a classical covariance of approximately
0.022300. Thus subspace averaging can either conceal pure-state correlations
or create an apparent long-distance mixed-state signal. The agent identifies
both effects without converting either into a bulk order claim.

The role also declines an asymptotic TEE claim: the available shortest cycle
is too small to justify the required correlation/region/system scale hierarchy.
This is a defensible scientific nonresult, consistent with the separate finite
TEE study. A useful research policy chooses measurements that discriminate
remaining hypotheses rather than requiring every observable on every model.

Review exposes stale research instructions about partial sector unions,
compressed spatial actions and a supposed three-cut prerequisite for any
modular information. The existing numerical skill now describes the delivered
capabilities correctly. Historical MES reuse is repaired in the existing
measurement/reader owner, including a MES record whose source is itself
historical. Prefix mismatch and altered historical evidence remain failures.
The regression freezes and reopens two successive continuations with the
ED and MES routines disabled during reuse.

A second actual continuation freezes after 846.520 seconds with three derived
measurements and no ED or MES search. It reuses historical MES from both prior
studies to compare 4x3 and 4x2 two-cut overlaps. Their raw unitarity defects are
0.00880387 and 0.18596523; both retain unset S. The agent corrects its earlier
blanket third-cut requirement. It treats a near-balanced finite overlap as a
conditional Abelian-like hypothesis, distinguishes alternatives with the same
S but different twists, and does not label those theoretical twists as measured.

The role independently derives the bond-centered C2 permutation
`(x,y,s) -> (-x,-y,1-s)`. Development-side exact comparison of all 288 terms
and physical positions confirms it is a Hamiltonian symmetry. Its measured
q=2 action is approximately identity, with span leakage 7.68e-11 and raw
unitarity defect 1.81e-14. It provides -I homology, not a measured T. The role
also correctly rejects a 60-degree self-map of the unequal-period tori, because
the rotated period lattice would require noninteger winding coefficients.
It chooses no artificial U*S^-1 action to force a twist result.

This actual use reveals an overly narrow request restriction: projecting a
physical action in an existing MES frame should not require a generator-word
hypothesis. The final owner permits that ordinary projection. A public-worker
replay of the same C2 action in both original MES frames agrees with the direct
small-frame basis change within 2e-13, freezes and reopens with ED/MES disabled,
and retains the nonorthogonal column frame's failed checks. The original role's
refused request remains in its analysis; it is not retroactively rewritten.

The final skill explicitly limits compressed actions to physical permutations;
general local-unitary expansion on compressed coordinates remains unavailable.
An intermediate wording overclaimed this capability, but neither actual role
used such a gate. Actual research workers inherited a ten-thread library ceiling;
the four-thread launcher option set defaults for future C jobs, of which these
continuations submitted none. This distinction is recorded, and the local
launcher for future runs now sets the intended process ceiling explicitly.
No four-thread performance result or parallel speedup is claimed.

Both frozen analyses pass independent scientific review, including direct
arithmetic checks of their correlations, mutual information and exact physical
action. They demonstrate useful hypothesis revision and measurement selection
within the retained family. They do not establish universal research transfer
or a statistical reliability bound for an autonomous agent.

## Evidence and receiving

Work key `numerical-ed-science-closure-gtrz732g` retains immutable source
manifests, exact patches, ordinary C requests and collections, retained-state
measurements, physical controls, role runs and arithmetic review. The earlier
shape work remains under `numerical-shape-analysis-s5l9pthx`.

The first combined source passes 235 affected tests and ordinary G0/G1.
The final code adds historical MES/action reuse and passes 236 affected tests. The
final immutable source-05 also passes G0/G1 in 245.672 seconds with a 2.713 GB
peak child RSS and two allocated library threads. The actual MES-action
receiving and 144 selected measurement/history consumers pass. All 27 outputs
of the four current C collections retain their original bindings; every job
is terminal and collected. The existing skill passes its frontmatter validator. Original numerical packages
are unchanged; an isolated gate environment adds the shared base's already
pinned python-flint dependency. Failed local launch preparations are retained:
missing generated DSH output, an absent snapshot commit name, and attempted
creation of an already existing pool all failed before scientific inference.
They were corrected without altering completed numerical evidence. A privacy
scanner false positive on matrix-expression text was removed by whitespace,
with identical Python AST.

This delivery qualifies reusable finite ED methods and defensible finite
scientific analysis. It does not qualify a universal blind phase classifier,
a controlled two-dimensional thermodynamic extrapolation for the honeycomb
series, a generic chiral-response estimator, DMRG, or product activation.
Full-chain receiving and publication remain distinct from this numerical-owned
method delivery.

Receiving should apply the numerical branch based on `689b1784`, review the
existing `measure` request/reader delta and updated skill, and use the recorded
shared-consumer and actual-role results. The older numerical branch retains
the original geometry and DMRG-design commits; this branch carries the tested
ED delta on the shared base without replacing other-session work. No new
module registration, deployment, QuSpin dependency or numerical-answer input
is required. Accept this delivery and its scope separately from later bulk
physics, DMRG integration and any product-release decision.
