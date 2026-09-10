# Perturbed low-energy ED qualification

Status: bounded perturbation qualification complete; several requested
excited-state windows remain unresolved. This report extends the
[matrix-free increment](low-energy-matrix-free-qualification-2026-09-09.md)
in the independent D worktree. The selected work is convergence, retained
failures, empirical window decisions and independent physical controls;
it does not complete F size scaling or the E-owned live-role connection.

## Frozen experiment and observed defects

The initial protocol fixes seven periodic square-edge controls, with unit
star/face couplings and rational uniform X/Z fields. Four 2-by-2 controls use
fields `(1/10000, 7/100000)`, `(1/20, 3/100)`, `(1/5, 13/100)` and
`(1/2, 37/100)`. The 3-by-2 control uses `(1/20, 3/100)`; two 3-by-3
controls use `(1/20, 3/100)` and `(1/5, 13/100)`. These are numerical
qualification inputs, not a scientific scaling series or phase samples.

The initial solver settings are count 2 through at most 12, two independent
starts, 200 iterations per solve, pair tolerance `1e-8`, subspace tolerance
`1e-5`, ratio limit `0.1` and two exterior levels. Each C job has one native
thread, 2 GiB and 900 seconds. Independent geometry/Pauli action and complete
NumPy eigensystems supply references through dimension 4096; no complete
matrix or eigensystem is constructed for the 18-qubit controls. Each actual
case is solved, persisted, reopened and independently audited in C stages.
The compute driver and passive watcher are separate tmux sessions. Frozen
source, inputs, runtime, outputs, failures and collection remain retained.

Small controls expose two policy limitations. The initial count-2 block can
fail to resolve a weakly split cluster even when a larger block could be tried
within the granted allocation. Conversely, stable `q=1` results can stop at
four returned states before observing the exterior of a competing four-state
cluster. Agreement of returned eigenvalues with a complete reference does not
by itself close either study obligation.

The initial audit helper incorrectly used physical parameter names after the
normalization boundary renamed them. Its failure and the preceding successful
solve/reopen remain retained. The corrected helper identifies uniform field
strengths by exact local action and checks every physical term against its
independent geometry formula. This changes neither solver bytes nor inputs.

## Numerical policy correction

[`solve_matrix_free`](../../prototype/autotqft/realization/low_energy.py)
now allows a failed solve or independent start to trigger a larger block within
the same count, iteration-per-solve and memory allocation. Failed states never
become accepted vectors. The current or previous valid frame, failed attempts,
resource refusals and final stopping reason remain available, including an
empty failed attempt when growth is refused. The solver still checks every
returned vector and never invokes a dense fallback.

An optional `minimum_count` requests how far into the spectrum the study must
look before stopping at an empirically stable candidate. It defaults to the
initial count and preserves the existing early-stop option. It is validated
against the requested allocation and retained in the window record. It does
not impose a physical truncation, infer a degeneracy or claim that candidates
outside the returned window have been exhausted. The successor qualification
requests at least eight states, with the same maximum twelve.

All compared candidates, whole-subspace comparisons and exterior-level rules
retain their original requirements. A stable larger manifold may coexist with
an unresolved smaller prefix; the report retains the per-prefix evidence.
The default observable path still refuses unresolved index coverage. Explicit
empirical diagnostics retain their narrower meaning.

The evidence rules for downstream study decisions are:

| Requested use | Required evidence and disposition |
| --- | --- |
| Retain approximate eigenvectors | Every returned vector passes the existing residual, orthogonality and Hermiticity checks. A failed block contributes diagnostics, not accepted states. |
| Search for competing low-energy clusters | Specify an observation horizon through `minimum_count`, check independent starts and expanded subspaces, and retain every observed candidate under the ratio rule. Unseen clusters outside that horizon are not excluded. |
| Compute ordinary empirical local/EE/ES diagnostics | Meet the requested window and existing whole-candidate stability/exterior checks, then explicitly opt into empirical scope with a separate observable budget. |
| Assert lowest-index or manifold completeness | Supply independent evidence with an appropriate denominator: a complete small reference, or a checked physical counting argument for a named interval. Repeated starts alone do not suffice, and the producer does not promote its generic coverage field. |
| Use a model-specific gap bound | Verify the complete physical formula and exact bound hypotheses. A positive lower bound is not a measured excitation energy; an inconclusive bound is not a closed physical gap. |
| Stop at an allocation or convergence limit | Retain the unresolved study request, accepted prior states and every failure. Do not reinterpret the stop as absence of a manifold or phase. |

## Independent model-specific count

The independent audit checks every nonzero term against periodic square-edge
X-star, Z-face and single-edge X/Z actions in the retained product basis. It
checks exact commutation, the two all-ones stabilizer relations, and binary
ranks `m-1` in each family for `m` cells and `2m` qubits. No other within-family
relations or cross-type identities remain. The commuting Pauli eigenspaces
therefore realize all allowed signs with dimension four; each family's minus
signs occur in pairs. This gives unperturbed ground energy `E0 = -2m`, four
ground states, and first exterior energy `E0 + 4`. This is a local finite
control derivation, not a category prediction supplied to the solver.

The dimension statement follows by expanding the projector for independent
commuting generators: every nonidentity Pauli product has zero trace, so each
allowed sign projector has trace `2^(2m-(2m-2)) = 4`. Pure-X and pure-Z identity
relations have positive sign, and their exact commutation prevents a hidden
negative identity when the two families are joined.

For uniform fields, the exact triangle bound is
`||V|| <= delta = 2m (|hx| + |hz|)`. The ordered Hermitian eigenvalue bound in
[Li, Theorem 4.3](https://www.netlib.org/lapack/lawnspdf/lawn84.pdf) gives
`lambda_4(H) <= E0 + delta` and `lambda_5(H) >= E0 + 4 - delta`, with
one-based indices. If `delta < 2`, exactly four states lie below `E0 + 2`.
The audit uses rational arithmetic for these conditions. Equality or a larger
bound is inconclusive. It is not a measured closing of the physical gap.

<!-- scientific-ref: Li_Hermitian_perturbation@LAWN84_1996 -->

For the weak 18-qubit case, `delta = 36/25`, the threshold is `-16`, and the
exact lower bound on the gap between these bands is `28/25`. The stronger case
has an inconclusive norm bound. Neither case establishes a thermodynamic
phase or transfers this count to another geometry or Hamiltonian.

When enough numerical states are retained, the audit orthonormalizes their
first four columns, forms the small Rayleigh matrix and measures its residual.
Writing this residual in the exact spectral basis gives
`(lambda_j - theta_i) c_ji = r_ji` for exterior components. A positive exterior
separation therefore bounds their Frobenius leakage by residual/separation
in exact arithmetic. The reported evaluation is floating point, including
orthogonality and coefficient-conversion limitations; it is an estimate, not
an interval-arithmetic certificate. The exact model count, this state-quality
diagnostic and the producer's generic `coverage = unresolved` remain separate.

## Qualification results and handoff

All seven initial controls and their seven successors retain matching physical
input bytes. The successor uses the corrected numerical policy and the declared
minimum count eight. Its four C jobs complete all 21 solve/reopen/audit stages.
Operational completion includes honest numerical nonresults:

| Control | Initial accepted states / window | Successor accepted states / window | Successor solve seconds |
| --- | --- | --- | ---: |
| 2 by 2, tiny fields | 4 / unresolved | 4 / unresolved | 0.456 |
| 2 by 2, weak fields | 2 / unresolved | 8 / empirical candidates 1 and 4 | 0.405 |
| 2 by 2, moderate fields | 4 / empirical candidate 1 | 8 / empirical candidates 1 and 4 | 0.318 |
| 2 by 2, strong fields | 4 / empirical candidate 1 | 8 / empirical candidate 1 | 0.236 |
| 3 by 2, weak fields | 2 / unresolved | 4 / unresolved | 3.664 |
| 3 by 3, weak fields | 2 / unresolved | 4 / unresolved | 316.496 |
| 3 by 3, moderate fields | 0 / unresolved | 8 / unresolved | 324.013 |

Solve time includes compilation and all attempted blocks; the C totals also
include persistence, reopening and independent auditing. The final five
complete-reference controls have maximum ordered-energy difference below
`1.41e-13`. Their four-column subspaces agree with the complete reference to
within `9.1e-11` Frobenius projection leakage. All seven independent action
checks differ by less than `1e-11`. The complete-reference audit includes the
last returned boundary through a separate read of the retained full reference,
without another eigensolve.

The moderate 2-by-2 reference has four-state splitting/gap ratio about `0.0625`;
the larger requested window now exposes that competing candidate. The strong
2-by-2 reference has ratio about `0.769`, so the four-state prefix is not
selected under the declared `0.1` rule. This is a diagnostic distinction, not a
phase verdict. The tiny-field and rectangular controls retain accurate
four-state frames while their eight/twelve-state attempts fail. Their native
residual histories show small residuals on the lowest four columns and larger
residuals on some excited columns; those failed larger frames are not accepted.

The weak 18-qubit successor tries counts `2, 2, 4, 4, 8, 12`. The second
count-2 solve fails; both count-4 solves pass in about 15.2 seconds each. The
eight/twelve-state solves fail within their 200-iteration budgets. Its retained
four energies are approximately `-18.01562012`, `-18.01532850`,
`-18.01532847`, and `-18.01503756`, with maximum residual `3.91e-10`.
The independent model-specific count establishes four states below `-16`;
the returned subspace has residual/separation leakage estimate `2.33e-10`
or less. This supports that named finite four-state subspace while the
requested numerical excitation window remains unresolved.

The moderate 18-qubit successor tries `2, 4, 4, 8, 8, 12`. It retains the
first valid eight-state frame, with maximum residual `1.82e-9`, after the second
eight-state start and the twelve-state attempt fail. The exact perturbation
bound is inconclusive for these fields, and generic lowest-index coverage
remains unresolved. A valid eight-state frame alone does not establish a
complete low-energy manifold or exterior gap.

The weak and moderate 18-qubit C chains take 320.50 and 327.76 seconds, with
sampled process-group peaks 1,498,316,800 and 1,536,049,152 bytes (about 1.40
and 1.43 GiB). Maximum working-block planning estimates across their attempts
are 1,824,734,208 and 1,841,511,424 bytes; they cover these observations but
remain estimates. The rectangular complete-reference audit reaches
1,627,684,864 bytes, separately from its much smaller matrix-free solve.
All four final C jobs together take 669.29 seconds. The ordinary gate overlaps
part of the two large jobs after a fresh host-headroom review; these timings
are retained development costs, not isolated speedup claims.

The frozen numerical source manifest is
`ed1b9764f0d778eb81f29ff2e5c24f5cf9ad1a553b6c2a4d829aa0c9b6425a88`.
It passes **105 affected tests**, including 40 D tests. Seven additional
independent-audit controls cover full small actions, negative fields, the
strict norm-bound boundary, an inconclusive larger bound, and sign/geometry
mutations. Ordinary **G0/G1 passes** in 272.18 seconds with maximum RSS
3,293,184,000 bytes and zero process swaps. The gate-source manifest is
`2efb936a4c906a250fe256fa8c3d291ece4eac2aa6bde0f91d6373efbd470acc`;
its numerical implementation matches the final C jobs. The external audit
driver is bound and qualified separately from the repository gate. Final
report prose and task notes do not change those frozen inputs or results.

The ignored `.autotqft/d-perturbation.json` locates the persistent experiment,
its source manifests and handoff. `final-protocol.json`, the four
`*-final.collection.json` files, `final-comparison.json`, and
`independent-audit-controls-final.json` retain the numerical and independent
evidence. The handoff supplies the complete D delta and this smaller increment;
ledger events require reconciliation through the owning CLI. Earlier D
evidence remains unchanged.

The next D numerical gap is reliable convergence and coverage of excited
windows for clustered spectra, including the weak larger controls above.
Increasing iterations, restarting, preconditioning or changing solver requires
its own measured qualification; this experiment does not establish which
choice will work. A blind study planner still needs justified size/geometry
and observable allocations, with scoped use of empirical versus independent
counting evidence. E continues to own the shared numerical role, writer and
admission policy, and plugin lifecycle. No shared entrypoint, physical contract,
F scaling assessment, phase claim, commit or release is supplied here.

Concurrent theory was reviewed at `ed9e0166`, then `391f2ff6` and local ledger
event 1378. Its complete Z13 N/F input remains retained; the independent
ordinary-verifier run was stopped by its owner after user approval and supplies
no new positive category result. No theory source, worker or artifact was
changed by this D increment.
