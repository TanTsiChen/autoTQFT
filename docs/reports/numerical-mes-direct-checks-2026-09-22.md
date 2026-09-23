# MES direct-check cost and finite-result preservation

The measured issue is redundant native-state reconstruction after unsuccessful
MES optimization. On the original Hu checkerboard four-candidate workload,
the complete measurement falls from 144.967 to 20.808 seconds while all
optimizer returns, accepted minima, candidate bases and physical Gram data
remain identical. Including loading and the driver, elapsed time falls from
146.571 to 22.409 seconds. This is a measured cost improvement for the existing
finite MES tool, not a new solver or a stronger topological conclusion.

Implementation source is `c8b9a613b10a996d146a2f1a41c0e64260d42b1c`; baseline
is `343be49d30c3191cdb782cc93af52234fbf7525e`. Evidence remains under
`WORK/numerical-mes-reliability-zlzmat60` with original inputs reused in place.

## Observation and correction

The shared MES implementation uses standard SciPy BFGS on the cached physical
Renyi-2 purity functional. Its native MPS direct check independently forms the
actual state combination and reads its Schmidt values. Profiling 32 unchanged
attempts finds 11.329 of 11.857 search seconds in that reconstruction, including
attempts already rejected by their gradient or projective tangent curvature.
Only 0.408 seconds are spent in the optimizer itself. These are profiled times;
the full comparison below is unprofiled.

The correction evaluates stationarity and isolation before direct purity.
Every prospective accepted minimum still requires the same independent
contraction and the same agreement tolerance. An attempt already failing the
earlier conditions keeps its coefficients, entropy, gradient, curvature,
native status and iteration count, with `direct_purity_difference: null`.
Null means this additional check was not performed; it is not agreement.

No search attempt, candidate direction or retained minimum is dropped. The
optimizer, starts, seed, thresholds, frame metric, physical minima and
direct-check algorithm are unchanged. Both ED and native MPS use the same
search owner. No precision reduction, model-specific branch, new configuration,
state format, scheduler, instruction policy or evidence-binding layer is added.
Memory estimates retain the possible direct-reconstruction workspace: whether
a future optimizer return qualifies is unknown at planning time.

## Matched actual Hu measurement

Reuse the four original hard-core-boson MPS from the
[controlled refinement](numerical-mps-controlled-refinement-2026-09-22.md):
checkerboard 4x4, 32 sites, fixed N=4, the original half-torus cut, 512 starts,
seed 84529, 1,000 maximum optimizer iterations and tolerance 1e-10. Both runs
use four-thread environments before numerical-library imports, the same
qualified runtime, the same original state files and a 4 GB requirement prior.
No Hamiltonian solve, state compression, enlarged lattice or desired category
matrix enters the experiment. The local allowed physical capacity remains 32 GB.

| Quantity | Before | After |
| --- | ---: | ---: |
| Native measurement | 144.967 s | 20.808 s |
| Complete driver including state loading | 146.571 s | 22.409 s |
| Measured process peak | 305.5 MB | 307.1 MB |
| Optimization attempts retained | 512 | 512 |
| Independent direct checks | 512 | 59 |
| Accepted attempts | 59 | 59 |
| Distinct minima / candidate bases | 4 / 1 | 4 / 1 |

The measured speedup is 6.97 for the native measurement and 6.54 for the
complete driver; there is no claimed memory improvement or universal speedup.
The benefit depends on the fraction of already-unqualified returns. All 453
omitted reconstructions correspond to attempts that fail the unchanged
stationarity/isolation requirements.

After accounting for those explicitly unmeasured fields and their scope text,
the two complete results are exactly equal. Minima, bases, candidate Gram,
Gram eigenvalues, orthonormal-frame coefficients and rearrangement diagnostics
also exactly match the original independently qualified measurement. Reuse
its existing same-state Schmidt and physical-action receiving instead of
repeating the original model research or fitting a target matrix. The recorded
finite overlap, spectral-coverage limits and absence of a complete S/T or bulk
claim are unchanged.

## Validation and receiving

The 57 focused topological/native-MPS controls pass, including actual standard
optimizer runs, complex and nonorthogonal frames, flat manifolds, shallow
minima, parity, direct Schmidt checks and public measurements. An unfinished
search and a flat entropy family both retain unresolved attempts without
reconstruction. A deliberately inconsistent direct purity still rejects every
otherwise eligible product minimum. The latter check runs all four direct
contractions; a small gradient cannot bypass physical-state verification.

Ten additional affected consumer tests pass, including real C MES jobs,
saved-basis physical actions, ED/MPS comparison, compressed ED, historical
measurements and evidence recovery. These test numerical execution and
persistence, not just schemas. The existing Hu study reopens 206 public files
and all 12 report links with solves, state loading and MES recomputation
disabled; original analysis, ledger and MES bytes remain unchanged.

Ordinary G0/G1 pass on the measured implementation source in 442.639 seconds.
The scoped cost correction and its affected-consumer qualification are complete.

This unit qualifies development and measurement cost. It does not launch a
new numerical research role or claim improved autonomous judgment, complete
ground-space discovery, global MES optimality or universal S/T extraction.
Those scopes remain separate from same-state correctness and useful runtime.

## Lifecycle and next scope

Reuse the existing checkout, qualified runtime and original MPS/ED evidence.
The new work directory retains small profiling/measurement outputs, exact
benchmark scripts, the initial development path-resolution failure, negative
controls, comparison and gate logs. It contains no copied native states,
environment or checkout. Ordinary test staging is retired by the test owners;
the producer revision remains recoverable in Git. No other session's resource
or original scientific record is removed.

The completed workers and passive observers have exited. Retire only the
superseded prose draft and reproducible profiling tensor, 11,819 bytes; about
1.5 MB of compact evidence remains. All four original native state files still
match their recorded bytes. `lifecycle.json` records these scoped removals.

Further developer changes require a demonstrated scientific operation,
correctness issue, material complete-path cost obstacle or consequential
judgment gap. This cost correction adds no mandatory model/size campaign or
new solver-development line.
