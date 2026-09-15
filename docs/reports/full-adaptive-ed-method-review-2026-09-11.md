# Complete adaptive ED: native methods, retained evidence and probe cost

The complete adaptive comparison does not qualify a global solver replacement.
Giving native LOBPCG a longer initial allocation and whole-block continuation
still loses useful precision in selected cases. PRIMME retains its previously
observed recovery differences. The qualified performance change
reuses an already valid fixed-frame polynomial estimate before spending
another probe (`42305c37`). An actual physical archive round trip also exposed
and repaired an identifier-normalization defect.

Evidence lives under work key `numerical-full-adaptive-_ydepca7`. The baseline
is `172323b6`; `ac8252e4` adds the archive repair, and `bea2655d` connects whole
requested-frame comparison and raw-state retention to ordinary qualification.
Frozen `baseline`, `native`, `baseline-v2`, `native-v2`, `qualified` and `reuse`
copies identify the separate experiments. Completed earlier outputs remain
unchanged. No new physical contract, solver backend, scheduler or agent stage
is introduced.

## Matched complete policies

The native LOBPCG experiment changes its initial allocation from at most 40
iterations to the full configured allocation. At most one continuation uses
the retained entire block and another full allocation, with no custom fallback.
The maximum total iteration allocation is unchanged. This is a configuration
experiment, not a claim that more iterations always improve convergence.
[SciPy's LOBPCG interface](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html)
returns its best observed block and reports nonconvergence warnings; its
native stopping criterion does not replace the independent state checks.

The PRIMME arm uses the existing requested-count option and its existing
precision policy. All arms retain input Hamiltonians, seeds, physical accuracy,
working allocations, independent starts, window growth, exact counters where
applicable, complement checks and final prefix assessment. Four threads are
requested; native/library work and useful action parallelism determine actual
utilization. The runtime uses NumPy 2.5.1, SciPy 1.18.0 and PRIMME 3.2.3.
Every approximate array remains float64 or complex128.

Each arm completes 106 cases: 74 ordinary inputs and 32 deliberately incorrect
native-return controls. Eighteen families include prescribed multiplets,
nested/closing gaps, energy scales and offsets, disordered/exchange/random
spins, spin one, qutrit clocks, mixed qudits and fermion hopping/pairing. Two
sizes and seeds 51000/51001 are supplemented by the two retained ordinary
counterexamples at seeds 2301 and 1901. These are repeated matched inputs,
not 318 unrelated Hamiltonians or a population success probability.

All three arms satisfy the existing supported-claim and minimum-recovery
requirements. That is not whole-request eigensolver correctness. Under the
same committed whole-request criterion, `same-criterion-return-audit.json`
records 66/74 complete-frame comparisons passing for the baseline and 67/74
for each standard alternative. Earlier exploratory reports used a fixed 1e-9
cluster resolution; those separate, coarser comparisons must not be mixed
with the final reference-resolution criterion.

Every ordinarily supported baseline prefix is a separate comparison:

| Policy | Ordinary complete adaptive seconds | Supported ordinary prefixes | Lost baseline prefixes |
| --- | ---: | ---: | --- |
| Baseline | 25.04 | 343 | none |
| Native LOBPCG continuation | 36.81 | 346 | q=1,2 in crowded exterior; q=6,12 in the retained qutrit case |
| Existing PRIMME option | 25.53 | 371 | q=4 in the retained scaled case; q=15 in the retained qutrit case |

Times include per-native-frame evidence retention and exclude oracle assembly
and final qualification. They describe this selected shared-host cohort,
not portable performance bounds. Additional total supported prefixes do not
erase individual losses. Some losses are insufficient subspace precision;
others arise because the adaptive policy stops at a shorter observed window.
Neither is evidence that the native library silently omitted a lower level.
The constant-fault controls additionally illustrate why a second implementation
can recover candidates that the deliberately corrupted first implementation
cannot. They do not measure real-library failure frequencies.

## Whole-request qualification and numerical resolution

The existing `ed_qualification` owner now compares every requested energy and
every resolved eigenspace, separately from the claims supported by the
adaptive policy. A cut reference cluster requires containment, not equality
with an arbitrarily truncated reference basis. All returned arrays are retained,
and failed whole comparisons keep the complete reference and summary even
when the policy correctly refuses a scientific claim. Campaign comparison
rejects loss of a previously passing whole request as well as loss of useful
prefixes. CLI/report scopes and counts expose both outcomes.

On the committed implementation, independent seeds 52000/52001 complete 104
controls. All supported-claim/rejection requirements pass. Of 72 ordinary
frames, 66 pass the whole-frame comparison. Four failures involve energy
scale/origin, with no accepted subspace. Two qutrit cases retain correct
supported containing spaces while finer directions differ from complete
diagonalization. Their small splittings are approximately 3e-13 to 7e-13;
reference residuals relative to those gaps are material at a 1e-5 state
tolerance. The unshifted full diagonalization is itself a floating reference,
not an exact individual-vector oracle at arbitrary conditioning. These
failures remain failures of the declared comparison and need resolution-aware
analysis; they are not promoted to complete-spectrum successes or silently
called missing degeneracy.

`reference-conditioning/` then runs the full Hermitian `ev`, `evd` and `evr`
drivers on the identical saved matrices for all six cases. The `evd` outputs
repeat the original reference, so that arm is reproducibility evidence. The
other two drivers disagree in the finest qutrit spaces by approximately
0.0013--0.013, already above the requested 1e-5 state tolerance. Two large-offset
references also disagree beyond that tolerance. The six-site qutrit solver
discrepancy is much larger, approximately 0.83; reference sensitivity does not
explain away that unresolved returned direction. The small-scale reference
and the smaller-offset reference agree between all drivers, leaving actual
solver precision failures in those controls. All original comparisons remain
unchanged. Driver selection follows the existing
[Hermitian full-diagonalization interface](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.linalg.eigh.html);
no general eigensolver or reduced precision enters this check.

## Physical workflow and archive repair

Fifteen complete physical trials compare the three policies on open AKLT at
6, 8 and 10 sites, and the original periodic 2x4/3x3 honeycomb inputs. Each
trial is a fresh process with four requested threads and a 2-GiB or 8-GiB
allocation. The driver includes compilation, reference construction/actions,
native calls, window growth, independent starts, probes, checks and ordinary
archive publication. Reopening is checked afterwards. No walltime or RSS
threshold terminates a calculation.

The first AKLT6 solve completed and saved valid arrays, but the ordinary reader
rejected its physical document. Sorted JSON object keys place d10 before d2;
the old anonymizer reassigned already neutral names according to that changed
dictionary order. `ac8252e4` preserves an existing complete neutral namespace,
while retaining the order of physical lists. Exact-action tests cover twelve
domains/operators/parameters, and an ordinary save/reopen test preserves all
archive bytes. The original rejected AKLT archive reopens unchanged after the
repair. That failed preflight, its log and its completed archive remain.

| Input (dimension) | Baseline s / returned k | Native continuation s / returned k | PRIMME s / returned k |
| --- | ---: | ---: | ---: |
| Open AKLT6 (729) | 3.58 / 12 | 5.33 / 12 | 4.50 / 12 |
| Open AKLT8 (6561) | 62.87 / 12 | 80.54 / 12 | 63.69 / 12 |
| Open AKLT10 (59049) | 642.46 / 12 | 755.92 / 12 | 598.91 / 12 |
| Periodic honeycomb 2x4 (65536) | 46.44 / 32 | 122.85 / 16 | 27.80 / 32 |
| Periodic honeycomb 3x3 (262144) | 77.64 / 32 | 166.83 / 32 | 121.12 / 32 |

AKLT6 supports q=4,9 under every policy; AKLT8/10 support q=4. On the 2x4
honeycomb, all arms support q=3,7,8,9,13,16 and PRIMME additionally supports
q=24. The native-continuation arm fails the larger 32-state growth and retains
its earlier 16-state frame with an unresolved full window. On 3x3, every arm
supports q=18. PRIMME is faster on 2x4 and slower on 3x3; neither example
defines a portable ranking or an automatic selection rule.

The largest measured solve/save RSS is 4.54 GiB. The 3x3 baseline consumes 190.09
CPU seconds in 77.64 elapsed seconds; larger matrix-free actions use four workers.
AKLT6/8 actions use one worker when their per-action data fall below the existing
work grain. Allocation and actual utilization remain separately recorded.

Small AKLT frames receive complete Hermitian reference checks. Larger AKLT
frames are compared with the independent finite-MPS four-dimensional ground
space and the retained QuSpin partial spectrum/subspace. The honeycomb
comparison uses retained baseline subspaces and the original complete exact
interval-count evidence. None of these large comparisons is a complete
large-spectrum certification; q=18 is a finite band, not an assertion of
eighteen exactly degenerate ground states. Kernel-only timings from the
[preceding review](eigensolver-foundation-review-2026-09-11.md) exclude much of
this work and cannot be used as full-path speedups.

## Reuse before another polynomial probe

At the allocation limit, the old policy can finish one probe without supporting
its attempted broad boundary, start a second random probe, and only then
reassess narrower boundaries. The first retained probe already supports the
eventual narrower boundary in the selected controls. The new branch first
applies the existing `reassess_polynomial` rule to eligible boundaries of that
same unchanged frame. It retains the original event and rechecks the complete
prefix decision. It claims no additional random draw or independent-start
credit. Missing-direction conflicts, unavailable/numerically failed evidence
and unsuccessful reassessments still require the original continuation path.

This reuses the existing conditional fixed-operator Gaussian norm event, which
is uniform across polynomial degrees and thresholds. The floating-point margin
remains an uncertified sensitivity estimate. No stronger missing-state
probability is claimed. Trying a second seed could in general support a wider
boundary; the finite preservation comparison is therefore necessary and is
not a universal theorem of unchanged adaptive outcomes.

All 106 matched cases retain byte-identical energies/states and every supported
prefix. Five cases use one fewer probe. Another 104 controls at new seeds
53000/53001 pass their supported-claim/rejection requirements; all 72 ordinary
frames retain explicit whole-request outcomes, including six failed fine-frame
comparisons. Those are not new solver repairs. The focused tests also disable
reassessment and verify that the second probe still runs with no invented
smaller-boundary acceptance.

| Input | Original solve/save, s | Reuse solve/save, s | Original / reuse probes |
| --- | ---: | ---: | ---: |
| AKLT6 | 3.58 | 3.53 | 1 / 1 |
| AKLT8 | 62.87 | 41.25 | 2 / 1 |
| AKLT10 | 642.46 | 443.26 | 2 / 1 |

All three physical trials retain byte-identical energy and state arrays and
every original supported prefix. AKLT8/10 each avoid 639 Hamiltonian-action
calls and 5116 vector columns, reducing complete elapsed cost by approximately
34% and 31%. AKLT6 performs the same work; its small timing difference is not
an algorithmic speedup. These are matched shared-host observations.

`physical-audit-complete.json` and `physical-reuse-audit.json` complete all
15+3 declared comparisons. Every included AKLT excited cluster is compared
separately against the longer retained QuSpin block, with largest subspace
error below 3.0e-10. A six-site check additionally uses the complete spectrum.
All original honeycomb supported-prefix comparisons pass. The reader reopens
all 18 archives with 72 files unchanged. Energy/state arrays from all three
earlier AKLT baseline archives also remain byte-identical. The audit is tested
with an actual excited-cluster swap, which must fail, and a legitimate cut
cluster, which must pass containment.

## Decision and remaining scientific work

Keep the existing solver choice and optional PRIMME interface. This complete
comparison does not justify global removal of the custom fallback or additional
custom solver development. The selected optimization reduces repeated probe
work through an already qualified scalar rule, preserving declared accuracy.

The next numerical questions are energy-origin/scale robustness, gap-conditioned
state precision, verified conserved-sector methods, and a fair comparison at
the same requested final observation. Continue evaluating the incremental
scientific value and complete cost of general complement checking. Explicit
whole-frame discrepancies and legitimate unresolved fine structure must remain
visible alongside useful low-energy manifolds.

Focused validation passes: 28 input/archive tests, 33 whole-request
qualification tests at `bea2655d`, 83 shared-consumer tests, and the final
96 ED, spectral-evidence and reader tests on the implementation committed as
`42305c37`. These test sets overlap and are not a sum of distinct controls.
Ordinary G0/G1 passes from a clean detached copy of `42305c37` in 254 seconds.
The gate copy remains unchanged. The retained NPZ header inventory finds
15,560 arrays: 11,329 float64 and 4,231 complex128. This inventories stored
arrays, separately from the source-level double-precision invariant.
All declared numerical runs, archive audits and the final gate have completed.
