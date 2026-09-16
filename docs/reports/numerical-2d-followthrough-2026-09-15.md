# Two-dimensional perturbation research with retained numerical evidence

This unit continues the received numerical study on source `4ae15453` through
the existing numerical role and C interface. Its subject is a consequential
finite physical question, rather than a new solver or a larger-size release
qualification. Work key: `numerical-2d-followthrough-bar50tf4`.

The role receives the original physical Hamiltonian, two complete earlier
studies and their retained states. No target topological data, desired verdict
or evaluator reference is supplied. This is informed continuation, with the
earlier numerical interpretations visible; it is not an independent blind
replication or a matched experience-transfer experiment.

## The question chosen before new computation

The retained square edge-spin Hamiltonian has star and face terms of unit
strength and uniform fields `(hx,hz)=(0.06,0.04)`. Earlier work distinguished a
four-state low-energy band, declining splitting and local deviations, with
finite MES and spectral limitations. Those results did not settle a bulk phase.

The research role chooses to test a virtual winding mechanism by scaling both
fields with `lambda=1/2,1/4` on the retained 2x2 and 3x3 square tori. Before
those new solves, its plan records leading splitting predictions

```
delta_2 = 4 sqrt(hx^4 + hz^4)
delta_3 = (9/2) sqrt(hx^6 + hz^6)
```

It also predicts that onsite deviations in the 3x3 band start at second order
in the fields, while a two-edge open string that almost closes a shortest
cycle can contribute at first order. It selects the full transition algebras
of explicit supports, including off-diagonal matrix elements. The developer
does not prescribe these experiments or choose their desired outcome.

Four new ED runs complete: two full 256-dimensional eigensystems and two
262,144-dimensional sparse calculations. Each sparse request grows from six
to ten states with independent starts and standard SLEPc GD. The explicit
65,536-character count allocation qualifies the complete first-four interval;
the wider lowest-ten index assessment remains unresolved. Small internal
splittings also leave some individual directions or shorter prefixes
insufficiently precise. Neither limitation is an observed wrong lowest-k
spectrum, and neither invalidates the qualified whole four-state span.

## Finite results and their scope

| Field scale | 2x2 four-state splitting | 3x3 four-state splitting |
| --- | ---: | ---: |
| 1, retained earlier study | 0.0158275152 | 0.00103135676 |
| 1/2, new | 0.00394389354 | 0.000127266674 |
| 1/4, new | 0.000985157935 | 0.0000158571569 |

The two halvings approach the predicted quadratic and cubic behavior.
Independent evaluator-only ground-projector and physical Pauli actions also
recover the stated leading coefficients. Exact binary generator ranks are six
and sixteen; the common positive subspaces have dimension four. Their small
effective matrices are diagonalized by the standard Hermitian LAPACK consumer.
Agreement of leading coefficients does not bound finite-field remainders or
establish stability in the thermodynamic limit.

Five new local-region measurements reuse the original or newly retained frames.
The following are upper estimates for every norm-one operator on the specified
region, derived from the norm of its complete transition map. Comparing the
same map across fields avoids equating differently optimized witnesses.

| 3x3 support | lambda=1/2 | lambda=1/4 |
| --- | ---: | ---: |
| Onsite `[0]` | 0.0006779354 | 0.0001689329 |
| Two primal edges `[0,2]` | 0.02001275 | 0.01000159 |
| Two dual edges `[0,6]` | 0.03006156 | 0.01500767 |

The onsite map shrinks approximately quadratically and both two-edge maps
approximately linearly. At quarter field, actual two-edge witnesses have
deviations 0.00492716 and 0.00733960, exceeding the onsite all-operator upper
estimate. Thus a small onsite deviation does not establish comparably small
deviations on these larger, still contractible supports. On a three-cell cycle,
these supports already cover most of a winding path. This is useful information
about finite support and perturbative dressing, not a quasiparticle braid.

Two size comparisons retain `q=1,...,5` and compare only identical parameters
within each square pair. They perform no asymptotic fit. Field-power analysis
at fixed geometry and spatial finite-size analysis remain separate.
The 3x3 raw exterior separations are 3.78448760 and 3.89270468, but their
coverage-limited intervals are approximately `[3.10579027,3.78448760]` and
`[3.55145481,3.89270468]`. The intervals overlap. A raw increase does not
establish an ordered increase of the supported gap, much less a bulk limit.

## Independent numerical review

An independent bit-Pauli matrix agrees exactly with a separate Kronecker
assembly for both new small Hamiltonians. Complete Hermitian diagonalization
checks all returned ordered energies and the full first-four spans. For the
larger requests, independent physical actions check every returned residual
and the Gram matrix; no complete large spectrum is invented or recomputed.
The maximum independent residual is `9.93e-12`. All four eigensystems use real
double states and real double energies.

All five local-region measurements pass independent physical tensor
regrouping, witness projection and density-matrix checks. An explicit Hermitian
Pauli basis and its Gram matrix independently recover the complete transition
map norm. Maximum absolute discrepancy is `3.09e-13`. These are finite-value
checks, not an independent phase-identification oracle. Original arrays,
failed attempts and coverage assessments retain their original bindings.

## Cost and interrupted research

The study allows 18 GB and defaults to six job threads; each sparse job
explicitly requests 7.5 GB and two threads. C admits both jobs, and the role
uses inspection, numerical log reading and review controls before collection.
Their estimated peaks are 6.93 GB; measured process-tree peaks are about
3.00 and 2.64 GB. The two small full solves run directly through the same
numerical interface. Thread allocations are ceilings, not saturation promises.

The sparse paths take 389.780 and 439.414 seconds. Native eigensolves account
for 119.538 and 172.424 seconds; complement diagnostics take 269.514 and
266.213 seconds, approximately 69% and 61% of total time. Their degree limit
is 3,200 because the current caller sets it to twice `max_iterations=1600`.
Both diagnostics remain unresolved at the original wider boundary; the
four-state gap lower estimates use the independent counted interval.

Native GD actually uses 331--422 iterations; its caller supplies an allowance
of 6,400 because GD receives four times the nominal iteration setting. The
existing nominal value 400 allows 1,600 native iterations and an 800-degree
diagnostic. A developer control repeats the already completed quarter-field
3x3 request with only that setting changed. Hamiltonian, seeds, tolerances,
windows, solver and the two-thread/7.5 GB allocation remain identical.

The control passes: all ten returned energies agree exactly, the first-four
span distance is `1.59e-12`, and the independently assembled Hamiltonian gives
maximum residual `9.93e-12`. Native iteration counts remain
`[422,410,388,403]`. The counted first-four qualification and its gap interval
are unchanged; the wider index assessment remains unresolved. The smaller
diagnostic allowance does not turn an unresolved check into positive evidence.
Observed total time falls from 439.414 to 192.531 seconds, and diagnostic time
from 266.213 to 64.530 seconds; measured peak is 2.59 GB. The original request
overlapped another job, so the elapsed ratio does not isolate a general solver
or hardware speedup. The degree allowance itself decreases from 3,200 to 800.

This is one additional developer ED repetition addressing observed diagnostic
cost, with no new physical instance. It is separate from the agent's four
research solves and the recovery, which repeats no numerics. The existing
parameter suffices for this case; no production default, interface or
eigenalgorithm changes. Other Hamiltonians retain their own convergence and
coverage requirements. This result does not prescribe 400 iterations generally
or require another benchmark for each size.

After all four runs, five measurements and two size comparisons were retained,
the inference transport ended with `fetch failed` after recorded retries.
Both C jobs had succeeded and been collected. The original role remains
incomplete because it had not frozen its final analysis.

Recovery uses the existing `--numerical-context` interface, the identical
physical task and policy, the original C receipt and the same frozen source.
An initial recovery command supplied unsupported free-form task text and was
refused before a research role ran; the external command was corrected in a
fresh output root. Both setup and transport failures remain retained.
The resumed role receives the four completed runs, five measurements and two
comparisons without a fresh ED allocation.

The restored role freezes its final analysis in 743.689 seconds. It makes no
new plan, solve, submission, measurement or size comparison. Public receiving
checks the final analysis and confirms that all original input, plan, run,
measurement, size-comparison and collected-job bindings are unchanged.
Independent numerical review is reused for those same bytes, rather than
repeating ED or contractions.

Review of the final reasoning agrees with its limited conclusion: the joint
field and support dependence strengthens a virtual-winding explanation for the
finite code-like band. The role distinguishes complete quartet qualification
from internal-direction precision, overlapping gap intervals from raw trends,
and optimized witnesses from fixed Pauli measurements. It retains the earlier
MES/action limitations and does not infer new S/T, self-statistics or a bulk
phase. Its next substantive question is both-circumference growth at fixed
focus parameters, with fixed-support and competing-order checks. The edge-spin
4x4 full space has `2^32` states; this particular representation needs a useful
qualified reduction or another method, not another size certificate. This does
not impose a 3x3 ceiling on other ED models or make a larger run a release gate.

This closes the selected informed research and numerical-owner qualification.
It does not establish causal or general research improvement. No production
implementation has changed; shared receiving of this new evidence and
publication remain separate from the previously received implementation.

## Evidence

- `source-manifest.json`: frozen source and locally built existing host.
- `study/attempt-01/role-01/`: original interrupted research and numerical units.
- `continuation/study/attempt-02/role-01/`: corrected context continuation.
- `analysis/independent-review/report.json`: four spectra and five measurements.
- `analysis/perturbative-reference-02.json`: independent leading coefficients.
- `analysis/size-comparison-review.json`: parameter/geometry separation.
- `analysis/field-response.json`: finite field powers and relative leading
  corrections, separate from spatial scaling.
- `analysis/research-review.json`: final interpretation review, original-bound
  receiving and zero additional ED or measurement in the restored pass.
- `analysis/cost-review.json` and `analysis/interruption.json`: actual cost and
  operational limits, separate from scientific validity.
- `budget-control/comparison-input.json` and `budget-control/report.json`:
  executed existing-parameter comparison, identical returned energies and
  preserved coverage scope, with one additional developer ED run.

The earlier [autonomy qualification](numerical-autonomy-qualification-2026-09-15.md)
and [combined receiving](numerical-union-receiving-2026-09-15.md) remain closed.
This follow-up supplies evidence for the existing research loop; it adds no
solver, controller, mandatory observable sequence or automatic instructions.
