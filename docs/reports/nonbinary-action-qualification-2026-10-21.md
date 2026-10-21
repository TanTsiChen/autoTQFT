# Nonbinary physical-sector ED action qualification

This increment addresses [#423](https://github.com/TanTsiChen/autoTQFT/issues/423).
An actual capped-boson research trajectory spent substantial time in the general
NumPy Hamiltonian action and developed an isolated cap-three helper. The maintained
increment compiles the existing qualified local products; it does not adopt that
helper's model assumptions or ambient-space lookup.

## Boundary and correctness

`product_rows` evaluates independent output rows over the original sorted physical
support, using existing local-product tables and, when selected, existing momentum
coordinates. It performs no new charge enumeration, global-H construction, transition
caching, eigensolver work or physical assessment. Binary fixed-population ranking
keeps its existing path. Small and unsupported representations and absent Numba
retain the NumPy action. Compilation uses double precision and `fastmath=False`.

Each worker owns its output row, so thread count does not change within-row
accumulation order. The caller's `NUMBA_NUM_THREADS` controls the pool. This does
not select a thread allocation or add a scheduling mechanism.

The 71 affected controls covered include independent physical matrices, capped
bosons, spin-one/spin-three-halves, spinful fermions, JW signs, joint/modular
charges, mixed dimensions, dense local factors, complex factors in proved-real
Hamiltonians, cancellation before charge projection, real/complex momentum
coordinates, strided/multiple columns, unchanged inputs and optional fallback.
The selected one- and four-thread outputs agree bitwise. Common/numerical
development gates passed; these are not a full scientific release qualification.

## Native complete-path comparison

The candidate scientific source is `82c8afbc2`; `c4bb86be1` adds only the
charge-cancellation test. Both versions of each physical workload ran in separate
fresh processes in one PBS allocation, sequentially, using the same eight-thread
MKL environment, SLEPc 3.25.1/PETSc 3.25.4, seed 83, GD and unchanged `1e-8`
requested residual. The reference disables only the optional new compiler,
retaining the original NumPy action. Timings include construction, first-use
compilation or cache loading, native solve and independent reapplication of the original action. The ordinary Numba
disk cache remains enabled between the sequential fresh-process workloads;
these are not all cold-cache timings. They exclude
queue/SSH/inference delays. Native scheduler CPU accounting was not used.

| Physical input | Dimension | Requested/returned | Original total | Candidate total | Original/candidate peak RSS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Testset-2 case-015, 8 sites, N=6 | 1,428 | 12/12 | 41.042 s | 10.682 s | 151.8 / 275.4 MiB |
| Testset-2 case-018, 12 sites, N=6 | 8,074 | 4/4 | 111.428 s | 22.382 s | 171.5 / 295.0 MiB |

Energies agree exactly in the first comparison and within `1.25e-14` in the
second. All returned rays have original-action residuals below `1e-8`.
The second native trajectory takes 337 versus 338 iterations, so a claim of
identical iteration history would be incorrect. The direct outside-span
Frobenius differences for the degenerate ground columns
are `6.54e-15` (ten rays) and `9.99e-9` (three rays), respectively. These were
computed from the original output columns before removing the temporary solve
archives; no cancellation-prone `sqrt(1 - sigma**2)` comparison was used.
No precision setting was relaxed.

Larger action controls keep first-call compilation/cache loading separate from
the median repeated single-vector timing:

| Input/support | Dimension | Original matvec | Candidate matvec | Relative action difference |
| --- | ---: | ---: | ---: | ---: |
| case-015, 12 sites, N=9 | 116,336 | 1.2941 s | 0.1947 s | 3.26e-16 |
| case-018, 16 sites, N=8 | 258,570 | 4.9247 s | 0.7179 s | 3.92e-16 |
| same case, momentum (0,0) | 32,426 | 0.5032 s | 0.0997 s | 1.42e-16 |

The complete short momentum-control process is slightly slower, 8.19 to 8.45 s:
its few actions do not amortize all compilation and representation overhead.
The other two complete action controls take 14.63 to 9.47 s and 49.24 to 16.97 s.
The compiler adds roughly 120–130 MiB in the solve comparisons. This is a measured
space/time tradeoff without a scientific-accuracy tradeoff, not a universal
speedup or a reason to replace the small-input NumPy path.

## Actual research consumer

A fresh finite consumer completed and was received on scientific source
`c4bb86be1`.
The physical input is set-2 case-018 at 2 by 3 magnetic cells (12 sites), N=6,
local occupations 0/1/2 and selected Hilbert dimension 8,074. The question scopes
this invocation to the supplied finite sample; it is not a fresh cross-size
release study. All method, count, cut and optimizer choices remain with the role.
The anonymous finite Hamiltonian and physical conditions are supplied
through the ordinary file route with the common numerical role. No phase name,
expected ground count, ideal matrix or solver recipe is supplied. This finite
affected-consumer qualification cannot close #136's full testset receiving or
#298's independent agent-method transfer obligation.

The observed sequence is:

1. A default LOBPCG request for eight states returns five at the native iteration
   limit. Its first recomputed residual is `1.244e-8`, above the requested `1e-8`;
   the observation preserves that failure rather than declaring all five converged.
2. The researcher independently selects three GD states in each of the six
   momentum blocks. All 18 returned-pair residuals pass. Global ordering gives
   three ground states near `-6`, width `6.22e-15` and exterior separation
   `0.0466909839892`. A separate complete flat-band constraint matrix, 672 by 462,
   has numerical nullity three at both checked resolutions. This supports the
   finite ground-count assessment; it is not an interval-arithmetic theorem.
3. Local projected observables and two intersecting axial cuts are measured from
   the retained physical vectors. The Renyi-2 searches find three rays on each
   axis and two on the selected diagonal. Cached/direct entropy differences are
   at most `1.34e-15`; the axial raw-overlap unitarity defect is `0.14456`.
4. The researcher tests von Neumann entropy, cut displacement and a nearby
   diagonal width. Initial random starts miss a shallow third axial minimum;
   nine starts near the independently found Renyi-2 ray recover it. The nearby
   tangent Hessian has positive eigenvalues at two finite-difference steps.
   By contrast, the diagonal orthogonal-complement probe has negative curvature;
   it is not promoted to a missing MES merely to fill a three-column basis.
5. The von Neumann axial raw overlap has unitarity defect `0.04550` and Frobenius
   distance `0.02577` from the Ising-fusion S reference recognized by the agent.
   Only ray phases are changed: no orthogonalization, unitarization or fit to the
   theoretical matrix. The two entropy objectives remain distinct observations.
   Microscopic KP combinations vary from about `0.158` to `0.342` and are retained
   as finite diagnostics, not a universal TEE estimate.

This is a concrete state-to-measurement consumer of the changed action, with
scientific decisions made from outputs rather than a prescribed solver/phase
recipe. The missing third diagonal ray leaves this three-cut T route incomplete;
it does not establish that T is unavailable for the model.

The terminal assessment gives substantial finite-sample support for a correlated
Moore-Read/Ising-type interpretation, while retaining the observed local
distinctions and finite-cut limitations. It does not infer a unique braided
theory, T, universal TEE or a thermodynamic phase. All six scientific commands
completed. Receiving re-read the original states and observations: 35 checks
pass, all 18 original-NumPy-action residuals are below `9.70e-9`, and all 30
terminal delivery bindings agree. The 72 retained scientific files total about
16.6 MB; no large state archive is copied into this delivery. The numerical
rank/phase interpretation was reviewed separately from those arithmetic checks.
The input hashes, original complex overlap representatives, Gram diagnostics, spectra,
completed-command timings and receiving results are in the evidence file below.

The remote performance comparison completed before repeated access failures.
The unstarted remote research caller was retired without starting inference or
scientific work. The actual consumer uses the previously authorized local
fallback. A first local preparation omitted external native-solver runtime
grants; two commands failed before the physical solve. That attempt was retired,
and the complete grants were qualified through the same confined file/run path
before this fresh inquiry. Those are operator setup failures, not successful
scientific attempts or faults in the changed Hamiltonian action.

Original remote comparisons remain at their producing owner. Small timings,
scripts, observations and recoverable source are retained; generated comparison
states are removed after the declared comparison. Large original research states
are not copied. Intermittent remote access and local test-configuration corrections
must be reported separately from scientific results.

## Reproduction and receiving boundary

The maintained comparison driver is
[`nonbinary_action_comparison.py`](../../harness/benchmarks/numerical/nonbinary_action_comparison.py).
It contains the executed comparison function, plus a CLI and portable macOS/Linux
RSS units. It changes no scientific operation. Run each invocation in a fresh
process in an external output directory with the same qualified runtime and
thread settings; the caller supplies the allocation. For example, with the
checkout supplied through `REPOSITORY_ROOT`:

```sh
export PYTHONPATH="$REPOSITORY_ROOT/prototype"
export OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 MKL_NUM_THREADS=8 NUMBA_NUM_THREADS=8
python "$REPOSITORY_ROOT/harness/benchmarks/numerical/nonbinary_action_comparison.py" \
  "$REPOSITORY_ROOT/harness/benchmarks/numerical/set-2" \
  case-018 numpy solve --shape 2 3 --count 4
python "$REPOSITORY_ROOT/harness/benchmarks/numerical/nonbinary_action_comparison.py" \
  "$REPOSITORY_ROOT/harness/benchmarks/numerical/set-2" \
  case-018 compiled solve --shape 2 3 --count 4
```

The other compared arguments are case-015 `solve --shape 2 2 --count 12`,
case-015 `action --shape 2 3`, case-018 `action --shape 2 4`, and that last
action with `--momentum 0 0`. Use separate directories for different shapes
or repeated trials; the ordinary result filenames are not a run registry.
The archived [observations](nonbinary-action-qualification-2026-10-21.json)
include all ten workload records and the received ground-column comparison.
This benchmark is explicit claim-scoped work, not an added CI campaign.

The kernel/agent evidence qualifies this changed ED action and its finite
consumers. Full-chain independently receives consequential comparison and
proposer use. Broader modular extraction, T applicability, independent method
reuse and full testset release remain separate obligations.
