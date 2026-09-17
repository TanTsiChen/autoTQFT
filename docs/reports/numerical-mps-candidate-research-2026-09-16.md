# MPS candidate matrices and actual measurement research

This increment closes a candidate-space measurement gap and exercises the
finite MPS measurements in an actual numerical research episode. Full-chain
accepted the preceding `ab399411` delivery at `973b22df`; that acceptance is
verified in its merge and receiving report. The compatible persistence-progress
forwarding fix and its two controls are received from that head. Other
full-chain/theory changes stay with their owners. This later numerical
increment requires separate receiving.

## Implementation

`measure(kind="products", candidate_plans=[...])` now contracts the full
normalized matrix of each ordered physical operator word between the supplied
MPS candidates. TeNPy's native `MPSEnvironment` owns contractions; the shared
physical compiler owns local matrices, repeated sites and JW strings. Source
states and their phases remain unchanged. All arithmetic is real or complex
double precision, and no production contraction expands a complete ket.

The actual candidate Gram matrix determines whether an orthonormal span can
be formed with standard Hermitian linear algebra. A usable span supplies
projected matrices, its normalized-projector averages and Frobenius deviations
from scalar matrices. Equal diagonal expectations alone cannot establish local
indistinguishability. A dependent or precision-unresolved collection retains
raw matrices with `candidate_span_unresolved`, leaving those span statistics
unset. No candidate is silently dropped. The selected probes, supplied span
and ground-space completeness are separate claims.

`connected_split` contracts the full physical product and both factors before
forming a connected expectation. It inserts no intermediate projection.
Candidate states must share their physical model, geometry and native charge
sector. Net-charge-changing words vanish within that sector; neutral products
of individually charge-changing factors need not vanish. Cross-native-sector
candidate matrices remain outside this route.

Memory planning includes retained candidates, compiled words, native
environments, output matrices and a margin. Gram and operator contractions
report startup, per-pair completion and return/failure; a broken observer leaves
scientific output unchanged. Final review moved the candidate normalization
onto the Gram diagonal, avoiding repeated norm contractions and observing the
Gram calculation before the first operator. The runtime numerical skill's
obsolete claim that MPS entanglement only supports chain prefixes is corrected.
The skill describes the actual interfaces; it adds no model recipe or new
scientific role. There is no new solver, scheduler or phase classifier.

## Developer qualification

The work is retained under `WORK/numerical-mps-candidates-9o4kq0ld`.
`source-01` contains the numerical increment on `ab399411`; `source-02`
adds the final Gram observation/norm-reuse change. The running research source
was never patched. Final receiving reproduces both original candidate-product
results exactly with the updated implementation.

The combined snapshot passes **291 affected tests in 104.967 seconds**, covering
numerical tools, ED/MPS observables, history and C. The final fifteen MPS
measurement controls pass in **6.223 seconds**. They include:

- full-ED comparisons for spinless and spinful fermions, hard-core and
  finite-cutoff bosons, spin-1/2, spin-1 and spin-3/2;
- complex phases, nonorthogonal candidates, nonunit native normalization,
  connected and repeated-site words, native conserved charge and JW signs;
- a cat-state negative control whose zero diagonal local expectations hide
  nonzero transitions, plus dependent candidates with no invented ensemble;
- public candidate/history measurements, cost refusal before contractions,
  forbidden full-ket construction, and startup/failure/passive-observer checks;
- the preceding region/TEE, MES, physical S/T, grading and norm-preservation
  controls.

Final G0/G1 passes in **294.821 seconds**, with a child-process peak of
**2,652,061,696 bytes**. These are development checks, not phase or publication
authority. Baseline and qualification processes configure four native-library
threads before imports.

An additional small physical control runs complete ED and four actual
independently initialized TeNPy DMRG trials on the eight-qubit toric 2x2
Hamiltonian. Preparation takes **2.145 seconds**, peaking at **203,456,512
bytes**. Every MPS has energy -8 to rounding and lies in the complete ED
four-state ground space, but their Gram eigenvalues are approximately
`(0, 1, 1, 2)`: they span only three independent directions. This is candidate
duplication, not an incorrect ED spectrum or replacement by an excited state.

For these actual states, eighteen local/string/connected probes agree with
independent small full-state contractions to a maximum matrix Frobenius error
of **6.29e-16**. Receiving takes **1.019 seconds**, peaking at **199,589,888
bytes**; the method estimate is **336,578,424 bytes**. These different scopes
are not a calibrated universal RSS or runtime guarantee. Full-ket work is
restricted to this dimension-256 developer reference.

## Actual numerical research

The numerical role receives the physical Hamiltonian, complete original ED
and four retained MPS trials, with an allocation for two further solves. No
target category, expected multiplicity, MES basis, modular matrix or evaluator
answer is supplied. The original study is explicitly developer-prepared;
this is not an autonomous-from-scratch discovery experiment or an independently
blinded benchmark. Physical model recognition is permitted.

The first launch fails before inference because the preferred credential's
usage limit is exhausted. The explicitly authorized fallback preserves the
same scientific input, `gpt-6-astra` and `max` effort. The completed episode
takes **865.878 seconds**, with fourteen measurements and two new C jobs.
The jobs take **1.251 and 1.241 seconds** and peak at **229,933,056 and
216,924,160 bytes** in sampled process-tree RSS. The role explicitly selects
one thread and a 500 MB allocation for each small job; this is not a production
single-thread gate or a parallel performance benchmark. Both job logs are
reviewed and collected, and all C reservations are released. The role's total
recorded tool time is **6.105 seconds**: model/read interaction dominates this
one episode's feedback latency.

The role makes the following evidence-dependent choices without a new recipe:

1. It distinguishes the complete ED q=4 manifold from the original rank-three
   MPS span and independently checks every candidate's ED membership.
2. It tries new seeds at unchanged adequate native settings. Seed 4 repeats
   an existing direction; seed 5 supplies the fourth. The duplicates remain
   retained. A new full Gram matrix qualifies the selected four-state span.
3. It distinguishes contractible local supports from length-two winding loops
   on this tiny torus, and pure-state connected expectations from projector
   averages. Full transition matrices reveal loops with zero diagonal entries.
4. Its first 32-start MES search qualifies only three distinct minima. It
   retains that unresolved result, changes the start seed and increases the
   iteration allowance at the same 1e-10 tolerance. The second search finds
   four repeated isolated minima; twenty unresolved attempts remain recorded.
5. It derives the microscopic quarter-turn, inverts the old-to-new site map
   into the required ket permutation, and states the cycle/framing convention.
   It then tests the same action on the original incomplete three-state span.
6. It stops with a finite working-space conclusion. Ordinary region entropies
   are not labelled TEE, the quarter-turn is not labelled a measured T, and
   there is no bulk phase admission or claim of general research reliability.

The successful MES basis has Gram defect **2.284e-13**. Its finite S-like
rotation has unitarity error **3.603e-13** and overlap magnitudes within
**2.2e-13** of 1/2. The MPS Gram-based leakage upper estimate remains
**3.372e-7**, despite a zero central estimate; it is not replaced by zero.
The original three-state rotation control instead has leakage **0.8660254**
and unitarity error **0.75**. Accurate individual states therefore did not
initially provide a closed rotation representation.

Independent receiving on the final implementation takes **2.019 seconds**.
Both candidate matrix collections agree with small full-state contractions
within **8.11e-16**. All 64 MES attempt entropies agree within **2.00e-15**;
the two rotation matrices agree within **6.94e-16**. Direct full-state leakage
is **4.62e-15** for the complete span and **0.8660254** for the incomplete one,
consistent with their reported upper estimates. Four physical-region
entropies agree within **2.23e-16**. The explicit permutation commutes exactly
with the represented finite Hamiltonian.

Public reopening passes with process creation, DMRG solving and ED
diagonalization forbidden. All original input bindings, 31 baseline files and
15,350 frozen source/build file entries remain unchanged. Detailed controls,
jobs and the six scoped scientific-review findings are in
`role-receiving.json`; original successes, refusals and unresolved results stay
in their producing records.

## Remaining scope

This closes candidate operator matrices and one consequential use of actual
MPS candidate selection, MES and a justified physical action. It does not
qualify automatic manifold discovery for general DMRG problems, thermodynamic
TEE, a general T extraction, causal learning or universal agent reliability.
The role appropriately declines KP/LW interpretation without disk/annulus
scale separation and does not invent a Dehn twist.

Further scientific episodes should address consequential finite-bond,
region/width or noncommuting-parameter questions using the existing methods
and retained experience. Controlled measurement compression, broader sector
transport or an adiabatic route need an actual blocked measurement and their
own accuracy checks. Increasing random starts indefinitely, reproducing every
paper size, or adding a compulsory TEE/MES/S/T bundle is not the next
development objective. Numerical method delivery, full-chain receiving and
publication remain separate.
