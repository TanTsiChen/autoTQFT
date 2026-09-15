# Partial-sector coverage and finite modular measurements

This development increment addresses the ordered numerical roadmap after
`c0710ccc`. Production remains independent of QuSpin. Existing standard
SLEPc default/recovery methods, double precision and accuracy requirements
are unchanged. Independent references use QuSpin Hamiltonian/basis
construction and complete LAPACK diagonalization.

## Qualified partial-sector merging

Complete spectra in every charge sector are unnecessary for a global
low-energy question. The merger now uses each sector's independently checked
or counted prefix, or its separately labelled empirical window/complement
evidence. It accepts a global prefix only below every required sector's
qualified exterior. It preserves cross-sector multiplicity and identifies
only the sectors limiting a requested prefix or exterior separation.

Empty, omitted, failed, insufficient, count-conflicting and independently
incorrect lowest-k results remain distinct. Small Ritz residuals alone do
not establish ordered-index coverage. Indexed-reference resolution contributes
to gap intervals even when Ritz residuals are smaller. The operation neither
loads states nor selects a physical manifold count.

Small full-diagonalization controls cover real and complex rotated sectors,
degeneracies split across sectors, incomplete boundary clusters, wrong
lowest-k returns with small residuals, independent/count/empirical evidence
and forty generated interleaved or degenerate spectra. Every supported
complete subspace agrees with the full reference projector.

Actual checkerboard requests provide a separate physical qualification:

| Production request | Dimension | Returned states | Elapsed seconds | Process peak GB | Planning upper GB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2x2, all nine particle-number sectors | 256 total | 74 total | 17.50 for C job | at most 0.123 per consumer | separate sector allocations |
| 4x2, even parity | 32,768 | 16 | 478.78 | 2.263 | 3.935 |
| 4x2, odd parity | 32,768 | 16 | 346.77 | 2.132 | 3.935 |
| 4x4, four particles | 35,960 | 16 | 648.94 | 2.328 | 6.787 |

All jobs declare four numerical threads before library imports. Process
peaks and sampled C process-tree peaks have different scopes; the larger
three-stage C job sampled 2.365 GB. All GB values are decimal.

The 2x2 independently assembled full Hamiltonian differs by Frobenius norm
5.62e-15. All 74 returned energies and corresponding complete spans or
boundary-cluster containments pass. The original union empirically supports
21 lowest states. Optional indexed-reference checks retain unresolved
reference-resolution outcomes where their conservative allowance exceeds the
original requested tolerance; they do not change the producer's accuracy.

For 4x2, complete independent particle-number and momentum decompositions
account for all 65,536 states. For 4x4 at four particles, all sixteen momentum
blocks supply the complete 35,960-level spectrum. Projection isometry, mutual
orthogonality, Hamiltonian intertwining and complete dimension sums are
checked before comparing native results. The largest complete reference
block has dimension 2,276. The reference job takes 179.44 seconds and samples
a 1.704 GB peak; this is an independent reference method with a different
representation, not a matched solver timing comparison.

Every one of the 48 larger production columns agrees with the complete
references: maximum ordered-energy discrepancy 3.07e-13; maximum independent
relative residual 1.79e-11. The parity union uses only 32 production states and
empirically supports its first twelve global states. All six separated
supported prefixes, q=1,2,4,8,10,12, agree with the independent reference
subspaces, with maximum Frobenius containment error 4.78e-11. Qualification
does not rewrite empirical production evidence as a certified index count.
Original arrays and records are unchanged.

## Exact structural cost improvements

Local tensor row nonzero counts can be weighted by exact additive-charge and
parity convolutions. This counts pre-cancellation sparse transitions on
selected output rows without building a full product basis. It tightens the
previous maximum-fanout bound while preserving its upper-bound meaning.
Controls compare these counts to independent explicit Kronecker enumeration
for all seven finite local-space families, joint charges and general spin.
A forty-factor control counts 8,436 selected projector transitions in a
658,008-coordinate sector without enumerating 2^40 states.

The checkerboard 4x5, five-particle sector has dimension 658,008. Its counted
assembly bound is 36,106,080 transitions. An eight-state initial/maximum
request has a 29.845 GB complete-path estimate; a six-state request has a
24.551 GB estimate. These retain native allocator and sparse-assembly
allowances. Starting with four and expanding to eight has a different,
35.888 GB estimate because earlier native shapes may retain allocator pages.
These are planning bounds, not measured RSS or intrinsic ED limits.

The final code also corrects two diagnostic inconsistencies exposed by these
jobs: the completed assembly report now retains its actual charge selection,
and the representation-choice reason no longer describes a fitting selected
sparse sector as exceeding its allocation. Frozen earlier outputs keep their
original wording and the looser final-assembly diagnostic. Their concrete
preflight upper estimates and selected numerical actions are unchanged.

The eight-state, 32 GB allocation was prepared but did not start when host
headroom was approximately 25.5 GB. A separate explicit six-state request
was admitted at 25 GB. It investigates the four-state finite candidate band
suggested by 4x4 and its exterior; no physical q is passed to the solver.
That request completes in 2,634.38 seconds, with a 13.731 GB sampled C peak
and 13.710 GB process peak. It requests six states but retains four: the
two native recovery starts return four and five converged pairs. Their
four-state spans agree to Frobenius leakage 5.15e-10, but the original
four-state frame has no accepted exterior or spectral coverage. This is a
partial requested count, not a demonstrated wrong lowest-k spectrum.
A separate existing robust-GD request increases the native iteration
allowance from 1,600 to 4,000 per independent start, retaining the same
six-state request, tolerances and 25 GB allocation. Both starts converge all
six pairs in 2,400.60 seconds overall, with a 15.054 GB sampled C peak and
15.019 GB process peak. Their six-state spans agree to 2.93e-9; the
four-state spans agree to 5.15e-10. The initial request's first four energies
are reproduced exactly and its span agrees to 1.68e-14. All source files
remain unchanged. No observed wrong lowest-k spectrum follows from either
request.

This fixed `initial_count=max_count=6` request still supplies no window
expansion evidence. Its final exterior pair is also degenerate, so native
convergence cannot be relabelled as completed adaptive coverage. The retained
four-state splitting/exterior pair is 0.001258/0.083239, conditional on
ordered coverage.

A fresh existing robust request uses initial four, maximum six, with a
28.882 GB complete adaptive-path upper estimate and 29 GB allocation. It
finishes in 2,886.52 seconds, with an 18.831 GB sampled C peak and 18.796 GB
process peak. Both four-state starts and both six-state starts return the
requested pairs. Expansion passes four retained columns plus two fresh
directions to standard GD. The expanded q=4 span agrees with its predecessor
to 5.23e-14 and with the fresh independent start to 5.14e-10. The existing
complement check completes at degree 128 in 39.82 seconds and records
`checked_no_missing_state_observed`.

The resulting window is `empirically_stable`, with its q=4 prefix supported
at the original 1e-7 state tolerance: estimated leakage is 1.99e-8. The
returned exterior gap is 0.0832392772; the conservative gap interval estimate
is [0.0095677304, 0.0832392781], limited by the complement evidence. This is
empirical finite-prefix coverage, not complete independent diagonalization of
658,008 levels, a certified floating-point count, or a thermodynamic gap.
The unresolved upper edge remains visible. q=1 and q=2 have supported
spectral gaps but unresolved requested state precision; q=3 cuts an unresolved
doublet. No physical manifold count is inferred from the single numerically
eligible candidate.

The reused six-state call takes 1,296.01 seconds and the independent fresh
call 1,143.65 seconds. Different seeds and histories prevent a matched
speed-up claim; retained initialization alone does not guarantee a cheaper
solve. The actual large-size reuse path is nevertheless qualified at unchanged
accuracy. The original partial four-state archive agrees with the final q=4
span to 5.09e-10 and its energies to 1.38e-12, without changing any old
status or supplying cross-job expansion credit. C's 2,400-second planning
reminder triggers review and does not terminate the task. All submitted jobs
have retained terminal collections, including the original failed startup;
the unused eight-state alternative remains
unstarted. No runtime wall-time or RSS threshold kills a job.

Fixed diagonal charges also determine rectangular Schmidt-block dimensions.
The entropy/MES preflight now consumes these exact dimensions rather than
charging a dense full-product cut. All seven spaces and general-spin blocks
agree with actual coefficient-block construction. This changes no entropy
weights, SVD truncation or numerical accuracy.

## Measurement delivery and remaining interpretation

Two-cut measurements retain raw overlaps, Gram defects, a conditional
phase-fixed representative and independent label/vacuum ambiguity. They do
not return a uniquely identified S. This follows the distinction in
[Zhang, Grover and Vishwanath](https://arxiv.org/html/1412.0677v2#S2);
three-cut interferometry remains available under its additional assumptions.

Compressed spatial permutations preserve the common geometry/JW ordering and
fermionic signs, including amplitude mapped outside the original coordinate
set. Mapping-class and endpoint measurements align the exact union before
checking leakage. General compressed local-gate expansion remains outside
this qualified route. Composite action labels can now be retained alongside
their explicit integer cycle matrix and framing; the label does not prove
the microscopic modular interpretation.

Eighty focused observable/public-tool tests pass. They include all finite
local spaces, general spin, a forty-mode fermion exchange sign, independent
MES label/phase changes, finite overlap, an unavailable anchor, cross-sector
action leakage and unchanged source archives. A real frozen C measurement
exposed a missing `topological_observables` dependency in the numerical source
closure; the source list is corrected and a dedicated real-backend regression
passes. The failed startup remains retained.

The actual 4x4 joint study completes nine measurement groups in 2.630 seconds,
with a 210.3 MB process peak and 226.4 MB sampled C peak. Independent direct
Schmidt SVDs and physical bit-basis contractions pass 40 entropy comparisons,
all 256 MES-start entropy values, 340 projected local/string/correlation
comparisons, eight rotation matrix/leakage checks and two raw MES overlaps.
Maximum discrepancies are respectively 2.31e-14, 4.00e-15, 5.09e-14, zero and
2.67e-15. The integer Cartesian rotation commutes with the independently
QuSpin-assembled Hamiltonian exactly in this represented arithmetic. All
seventeen original measurement files remain unchanged. This checks measured
values, not global optimality of the MES search.

At q=4, the two cuts each repeatedly discover four isolated stationary MES
directions. Gram defects are approximately 0.050965, and the raw two-cut
overlap has unitarity defect 0.085233. These finite defects are retained.
The four-state band has splitting 0.024603 and returned exterior gap 0.056274;
the producer's conservative empirical gap lower estimate is 0.007008.
The largest sampled onsite deviation is 0.000778, compared with 0.110915
for the eight-state span. The two-state span alone has much smaller onsite
deviation but its splitting exceeds its next level separation. Neither local
indistinguishability nor one gap ratio can choose a physical ground manifold.
The microscopic rotation preserves the four-state span to leakage 5.25e-10.
This is finite candidate-band evidence, not a thermodynamic GSD or a uniquely
labelled S/T result.

Additional fixed one-quarter particle-per-cell requests at 2x4, 3x4 and 2x6
pass independent complete spectra totaling 4,168 levels for all 23 retained
states. The 2x6 native return has seven states; it remains a partial return,
while its complete q=4 prefix and exterior are supported and independently
correct. The q=4 reference splitting/exterior pairs are 0.008825/0.060306,
0.010205/0.144676 and 0.002445/0.070810, respectively. In particular, equal-area
3x4 and 2x6 differ substantially. Pooling these shapes into one finite-size
fit would conceal width effects. The current finite data do not justify an
asymptotic extrapolation.

The elementary-cell KP combinations on 4x4 range from 0.0250 to 0.0281 nats
over the first four eigenvectors. Their entropy terms independently agree,
but these microscopic regions establish no scale separation from a
correlation length. No asymptotic TEE or phase rejection follows.

The corresponding four-state local/MES measurements on the other shapes
make this limitation concrete. At 2x4 and 2x6, the largest sampled onsite
deviations are approximately 0.200 and 0.199; selected two-site witnesses
are approximately 0.840 and 0.836. At 3x4 they decrease to 0.0670 and 0.197.
The 2x4 second cut supplies no complete four-MES basis; the 2x6 two-cut
overlap is nearly a permutation. Thus the narrower band on 2x6 is not
evidence of better topological identification. All unsuccessful MES starts
and all discovered basis combinations remain retained.

## Larger measurements and a frozen literature comparison

The original 4x5 four-state candidate can support conditional measurements
without upgrading its unresolved spectral status. Its nine measurement groups
complete in 12.391 seconds with a 761 MB process peak and 777 MB sampled
C peak. All 537 independent comparisons pass: 24 entropy quantities,
256 MES-start entropies, 255 local/string contractions and two raw overlaps.
The largest difference is 1.31e-13. The independent measurement check takes
39.19 seconds and peaks at 910 MB. All thirteen original output files remain
unchanged. These are same-state checks, not a complete reference spectrum at
dimension 658,008.

Each cut repeatedly supplies four independent MES directions. Their Gram
defects are 2.26e-10 and 0.040059, and the raw overlap's unitarity defect is
0.040059. Cut-II minimum entropies are approximately 2.574129, 2.574129,
2.584014 and 2.584014 nats. These finite values are retained without making
the MES columns orthogonal or imposing equal amplitudes.

Only after those outputs are frozen does an evaluator compare the published
finite matrix in the [original study's supplement](https://arxiv.org/html/1305.2255v1#A1).
All 576 independent row/column label permutations are retained, with unit
phase changes to fix the first row/column. Conjugation, transposition,
rescaling and orthogonalization are excluded. The best finite-paper
comparison has maximum element error 0.014963 and Frobenius error 0.032297.
The ideal cyclic-four Fourier matrix gives 0.011379 and 0.025314; a
binary-Hadamard control gives 0.701665 and 1.401265. This comparison does
not choose a physical vacuum label or chirality, repair a matrix, establish
lowest-index coverage, or extract T. The sealed evaluator oracle is absent
from the solver and measurement inputs.

The final adaptive successor is measured separately in 10.57 seconds, with a
785 MB process peak and 794 MB sampled C peak. Another 537 independent
same-state comparisons pass; maximum discrepancy is 1.61e-13. On q=4,
the two Gram defects are 1.93e-10 and 0.040059, and the raw overlap defect
is 0.040059, reproducing the finite nonorthogonality.

Independent MES searches on the old and new native eigenvector frames find
the same twelve physical directions across both cuts and q=2,4. Matching uses
physical overlaps, not an expected modular matrix. Maximum phase-aligned
direction difference is 3.27e-10, and the maximum Renyi-2 difference is
6.78e-11; entropy agreement also respects the trace-distance bound from the
actual state difference. All 34 source archive/measurement files remain
unchanged. This qualifies basis stability on this case, without proving global
MES optimization or upgrading the old source's coverage or smaller-prefix
precision.

## Honeycomb finite applications

The same production ED and measurement owners now also execute the reviewed
honeycomb HCB 2x2, and spinless-fermion 3x2, 3x3 and 4x3 requests. The
respective selected dimensions are 28, 66, 816 and 10,626. The first three
return complete spectra; the last returns sixteen states. Independent literal
QuSpin Hamiltonians and complete orthogonal momentum-block LAPACK spectra
account for all 11,536 levels. All 926 returned pairs and their appropriate
subspaces pass. Small complete selected-sector diagonalizations also compare
the complete state frames, without relying on energy agreement alone.

Independent same-state measurements pass another 1,889 comparisons,
including fermionic subsystem regrouping, full JW strings, operator words
with no intermediate sector projection, finite entropy subtraction, every
MES-start entropy, all discovered two-cut basis pairs, and graded rotations.
The largest discrepancy is 1.56e-14. Cartesian construction independently
checks the square geometries' physical rotation, order six and Hamiltonian
intertwining. The production C job takes 214.12 seconds and samples 900 MB;
the complete reference job takes 11.39 seconds and samples 828 MB. Different
representations and denominators prevent interpreting these times as a
matched eigensolver comparison.

On HCB 2x2, the second and third eigenstates are degenerate. The two-state
prefix has rotation leakage 0.866025, while the complete three-state prefix
has leakage 2.31e-15. This is an explicit failure of imposing the larger
system's expected two-state band on this finite spectrum. Its three-state
MES overlap has unitarity defect 0.493, so this diagnostic span supplies no
reliable topological modular identification either. On fermion 4x3 the
three-state splitting/exterior pair is 0.018073/0.022931 and the raw MES
overlap defect is 0.197. These results qualify the calculations while
retaining the substantial finite-size limitations. They do not reproduce
the much larger honeycomb reference-size S/T calculations.

The first independent measurement driver exposed its own complex-observable
buffer and duplicate-index accumulation mistakes. The corrected complete
comparisons above preserve those failed attempts; production arrays and
operators did not change to accommodate them.

Fresh preflights make the next scale choice concrete. For the current
fixed-number representation and complete default/recovery 4-to-8 path:

| Honeycomb request | Selected dimension | Planning upper GB | Within 32 GB |
| --- | ---: | ---: | --- |
| HCB 3x4, six particles | 134,596 | 7.572 | yes, before shared admission |
| HCB 4x4, eight particles | 10,518,300 | 609.356 | no |
| Fermion 3x6, six particles | 1,947,792 | 148.589 | no |
| Fermion 4x6, eight particles | 377,348,994 | 32,758.953 | no |

These are current assembly, native-workspace and retention upper estimates,
not intrinsic memory lower bounds. No jobs are submitted by these preflights.
They motivate evaluating a generic translation representation for a selected
scientific request, including reconstruction and measurements, before claiming
that a larger honeycomb modular study fits.

A separate fermion 6x2 request has the same area, filling and dimension as
the existing 4x3 case. Its production, measurement and complete-reference job
finishes in 173.52 seconds with a 841 MB sampled peak. The numerical request's
planning upper estimate is 1.181 GB, and the sequential job uses a 2 GB
allocation; concurrent numerical allocations total 31 GB. All sixteen
returned pairs pass the complete 10,626-level reference, and 413 additional
same-state measurement comparisons pass, with maximum error 7.11e-15.
All thirteen measured source files remain unchanged.

At q=3, the 6x2 splitting/exterior pair is 0.001525/0.037295, compared with
0.018073/0.022931 at 4x3. The MES overlap's unitarity defect decreases from
0.197156 to 0.017108. However, the largest sampled onsite deviation grows
from 0.01815 to 0.12047, and a selected small-region witness grows from
0.13007 to 0.84029. Thus both a narrower band and more orthogonal MES
directions can accompany substantially stronger local distinguishability in
a thinner geometry. They are insufficient criteria for preferring a
topological interpretation. These finite observations neither establish a
bulk phase rejection nor replace two-direction scaling.

## Translation-preserving perturbation control

A separate checkerboard 4x4, four-particle request adds a staggered potential
of exactly +1/10 on A and -1/10 on B. Its production window expands from
eight to sixteen, passing eight retained vectors and eight fresh directions
to the existing native initial-space interface. The standard GD recovery and
independent comparison starts remain fresh; retained columns are neither
deflated nor spliced into accepted results.

The production job completes in 482.03 seconds with a 2.534 GB sampled C
peak, below its 3.679 GB planning upper estimate and 4 GB allocation.
Independent complete LAPACK diagonalization of all sixteen momentum blocks
supplies all 35,960 levels. All sixteen returned pairs and the appropriate
subspaces pass. Another 646 independent entropy, MES-start, local/string,
overlap and rotation comparisons pass, with maximum discrepancy 2.11e-14.
All seventeen measured source files remain unchanged.

The q=4 splitting/exterior pair changes from 0.024603/0.056274 to
0.034229/0.022179. The producer supports this finite prefix with a positive
empirical gap lower estimate of 0.022178968. The raw two-cut overlap retains
unitarity defect 0.142815. The staggered potential breaks the microscopic
rotation: the independently assembled Hamiltonian/action intertwining defect
is 72.0888 in Frobenius norm, and q=4 rotation leakage is 0.730423. The
production mapping measurement therefore retains `failed_subspace_checks`.
Neither a rotation matrix repair nor a target-matrix fit is used. Broken
rotation symmetry, finite MES defects and a changed gap ratio do not alone
establish loss of intrinsic topological order.

## Regression and source scope

The source review keeps the changes in the existing sector, representation,
measurement and public-consumer owners. There is no new eigensolver,
constructor-specific numerical path or execution stage. Index coverage,
state precision, finite-band interpretation and modular identification retain
separate evidence. The large fixed-window outcome specifically exposed a
study-configuration limitation; the follow-up exercises the existing adaptive
policy instead of changing it to accept that outcome.

The final cost/sector/public-tool regression passes 110 tests. The ordinary
G0/G1 development gate passes in 296.46 seconds with a 2.784 GB child-process
peak. Its preceding hygiene attempt flagged an unspaced matrix product as
an email; adding ordinary operator spacing resolves the false positive with
no numerical change. Neither gate supplies a general phase or release claim.

The work root is `numerical-sector-modular-mgsu2c4p`. Production/qualification
snapshots are immutable: initial sector logic
`eac209292c1b2177854f8f95a7188d117f9cff4fab5e1d55b239456e750c054c`,
charge-aware sparse cost
`7be28093e1880cd0b5b78b09995eeaa6281739f067d017aa7f83df085efcae57`,
and measurement logic
`e34ff481b0bd56e3e89ac8ad0d617e7e7d88e222e67497e2827cb9f1b5e8d46d`.
The final code/gate and honeycomb snapshot is
`8adb0be470bd72e569a3a62cd066e0c27592759027ffb174a2ef0de827bf5b48`.
Native/reference jobs, complete reference spectra, comparisons, progress,
costs and failures remain in separate bound directories. These results qualify
their finite propositions. Reference-size honeycomb modular applications,
physically justified T extraction, scale-sensitive TEE and further autonomous
research remain in the roadmap. The present research and review are performed
by the numerical development session; no new numerical-role LLM qualification
is claimed from these deterministic experiments.
