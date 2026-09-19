# Retained entropy comparisons

The numerical owner adds `compare_measurements` to the existing public
numerical-study program. It compares already measured ED/MPS pure-state region
entropies or finite KP/LW combinations, including text-only histories, without
loading states or repeating contractions. This closes a concrete consumer gap:
native `mps_comparison` compares fixed-problem energies, overlaps and products,
whereas `compare_sizes` retains its ED spectral meaning.

The base is `112613e3`; the final qualification source is frozen at `79dc7848`.
The actual role uses `5f7cf928`; the final change only excludes unused local
space declarations from a native-prefix parity check. Its physical inputs and
measurement/comparison behavior are unchanged, and its completed record
reopens on the final source.
Inputs, tests, original-data receiving and actual-role attempts are retained
under `WORK/numerical-entropy-series-er86yd05`. The prior combined MPS/MPO
delivery remains separately described in the
[combined report](numerical-mps-combined-delivery-2026-09-17.md).
Shared receiving and remote publication remain separate from local qualification.

## Scientific boundary

The caller chooses original measurement references, one-based pure-state
indices and, for ordinary entropy, zero-based region/prefix indices. A
refinement comparison holds Hamiltonian, geometry, sector and regions fixed.
A region contrast holds the actual saved state fixed. A size comparison keeps
boundary families separate and reuses the qualified oriented-geometry owner;
repeated shapes do not become additional geometric sizes. Fixed-width growth,
equal-area shape contrasts and uniform growth retain distinct descriptions.

The original scalar, measurement status, state selection, solver quality,
spectral references, sector, native options and absent error estimates remain
visible. Failed or physically unresolved measurements cannot become zero or
silently disappear from an agreement assessment. The optional tolerance tests
the spread over every selected available value only when all selected values
are present. It is an empirical comparison, not an error bound, state
convergence certificate or thermodynamic extrapolation.

Region/state correspondence and a restricted-state sector sequence are caller
declarations, not proofs of matched filling, a common pure state or anyon
identity. Pure columns can rotate within degenerate subspaces. Geometry grouping
does not assess correlation-length separation. The result never supplies
thermodynamic gamma, a gap, GSD or a phase verdict. Historical fermionic native
prefix diagnostics lacking a retained parity check keep their diagnostic value
and unresolved physical status; an explicit physical-region measurement can
provide the missing check.

Implementation reuses `numerical_program`, `finite_size` and the existing
derived-evidence/history storage. No physical contract, solver, measurement
kernel, workflow controller or fitted scaling law is introduced. The downstream
target comparison explicitly refuses to treat this entropy analysis as an ED
spectrum for a closed-surface dimension.

## Developer qualification

All 215 tests in the affected native MPS, MPS-observable, finite-size, numerical
program and study-handoff suites pass without skips. Tests take 68.629 seconds;
the full driver takes 69.436 seconds with a reported 337,739,776-byte child peak.
Libraries receive four threads before import. Small operations need not occupy
the full thread ceiling.

The new controls cover actual coarse/refined MPS entropy, explicit versus
native-prefix regions, finite TEE regions, unavailable observations, wrong
state/region selection, changed source values, missing fermionic parity
evidence, two generations of text-only history, distinct boundaries and
fixed-width/equal-area geometry. Native load and solve functions are prohibited
inside retained-data comparisons. Shared consumers reopen the analyses and
refuse spectral reinterpretation.

The actual role exposes one consumer error: the initial comparison rejects an
unsplit charge space against its complete momentum partition because it uses
the measurement's anchor momentum as its physical domain. The correction
recognizes a fully accounted partition while retaining the original coverage
and state-precision evidence. An incomplete partition still cannot stand for
the unsplit domain. Focused regression and original-request receiving pass;
the Hu 4x3 regional entropy agrees within 8.83e-13 nats and its finite KP
subtraction within 4.77e-12. These are empirical cross-representation checks,
not new state-error bounds. Completed initial comparisons and both original
request refusals remain readable and unchanged.

Original Hu receiving reuses previously qualified measurements and their
independent-reference scope. It performs zero solves and zero native state
loads; this is consumer qualification, not another independent physics test.

| Original evidence | Retained values in nats | Selected spread |
| --- | --- | ---: |
| Honeycomb hard-core-boson 4x2, N=4; four coarse/refined physical-cut entropies | 0.32244416785, 0.32516710145, 0.33131560809, 0.33131892912 | 0.00887476127 |
| The two refined endpoints on that cut | 0.33131560809, 0.33131892912 | 0.00000332103 |
| Two region triples on one retained Hu MPS | 0.66540784786, 0.00864389595 | 0.65676395191 |

At a declared 1e-4 tolerance the refined endpoints agree empirically; the
coarse-to-refined set and changed finite TEE regions do not. The comparison
neither upgrades the state quality nor converts either subtraction into a
topological constant. All 161 original files, totaling 17,864,826 bytes, remain
unchanged. Receiving takes 1.395 seconds with a reported 164,806,656-byte child
peak. These are measurements of this small reader workload, not portable
performance or upper-memory guarantees.

## Actual-role and ordinary-gate qualification

An additional numerical role receives the original Hu fermion case's physical
Hamiltonian, completed small/partial ED history and retained states. It chooses
entanglement observations and geometry interpretation under an 8 GB measurement
allocation and zero new solves. Its prior numerical analyses retain their
actual exposure; this is not a cold blind or matched causal-learning experiment.
The evaluator supplies no expected entropy values, physical-cut recipe or
required new-tool call. The role uses `gpt-6-astra` with `max` effort.

The first attempt stops at provider allocation exhaustion before any scientific
tool call. The second computes fourteen measurements and one comparison but
also exhausts its provider allocation before final analysis. The third uses
the next authorized allocation and restores those results on the corrected
consumer. It adds one coherent-state control and five comparisons, then freezes
a complete analysis normally. There are fifteen measurements, six comparisons,
zero new solves and zero C jobs. The continuation neither repeats the original
measurements nor erases failures. Model and effort remain unchanged.

Without being required to call the new tool, the role selects it and makes
useful distinctions:

- A microscopic three-cell KP combination varies only 0.004708 nats across
  three geometries. Enlarging the regions on a fixed state changes it by
  0.088292 or 0.034096 nats; comparing the enlarged construction across the
  two wider systems gives 0.049488 nats. The role rejects interpreting the
  apparent small-cut plateau as thermodynamic TEE.
- Sparse and complete momentum-partition representations of the unique 4x3
  state agree numerically. The role retains the original conversion/state
  uncertainty rather than replacing it with the smaller observed difference.
- Rotating within the unresolved 6x2 doublet changes a selected pure state's
  finite subtraction by about 0.042857 nats without changing its span, geometry
  or Hamiltonian. The role distinguishes this from numerical nonconvergence,
  an incorrectly returned eigenvalue, a new size, or an MES optimization.
- It separates fixed-width growth, equal-volume shape changes and region
  changes. It identifies missing correlation-length and region/exterior scale
  separation, supplies finite observations, and stops without assigning gamma,
  a total quantum dimension, a bulk gap or a phase.

An independent evaluator computes the same-state entropies directly from
occupation coordinates, an explicit fermionic permutation and number-block
Schmidt matrices using NumPy SVD. All sixty selected entropy/subtraction values
agree within 1.12e-15 nats. It reuses qualified frame reconstruction, not the
production entropy routine; this is an independent partition calculation,
not an independent eigensolver or thermodynamic reference. Normal final-source
receiving also reopens every comparison and the final analysis without solves.
The whole check takes 2.998 seconds with a reported 883,507,200-byte child peak.

Complete feedback cost remains material. The three driver attempts take
9.991, 464.328 and 706.158 seconds, totaling about 19.67 minutes including the
provider interruptions and recovery. The two scientific attempts make 150
tool calls totaling 4.156 seconds; the continuation includes seventy evidence
reads. Cheap contractions therefore do not imply a cheap complete research
episode. This is one useful scoped decision test, with no matched baseline
supporting a claim of reduced latency or causal learning.

The ordinary G0/G1 checks pass on the initial, corrected and final sources.
The final gate on `79dc7848` takes 546.965 seconds with a reported
2,601,484,288-byte child peak and four library threads. All eight executable,
test and runtime-interface files match the final qualification source exactly;
subsequent edits only reconcile documentation and task state. Changed-link,
privacy, source and ledger reviews pass. Original fourteen measurements and
their first comparison are byte-identical after continuation. Shared receiving
and publication remain separate.

## Next capability boundary

Development owns the tool, bounded benchmark question, independent numerical
checks and assessment of the actual trace. The numerical agent owns region,
size, state, method and stopping decisions. This evaluation gives a concrete
next consumer for general correlation-length and structure-factor analysis:
the role needs physical scale and competing-order evidence before stronger
entropy interpretation. Several correlators do not already constitute those
estimators; any extension must expose finite geometry and estimator assumptions.
Matched experience transfer and complete feedback latency remain evaluation
questions, particularly repeated evidence inspection across a restored context.
Controlled MPS compression, broader physical operations and disk-assisted sweeping stay
demand-driven rather than new release prerequisites.
