# Standard Hermitian block-policy verification

This comparison tests standard-library replacements for the custom residual
fallback while preserving the existing low-energy acceptance rules. Native
solver timings alone do not determine the replacement. Complete adaptive work
must preserve counted subspaces, detect missing states and include reference
setup, restarts, validation and storage costs.

The independent numerical branch is `research/numerical-standard-block`, from
accepted `bceddf49` plus the finite-size, reference-count and double-precision
deliveries. The production numerical implementation is unchanged by this
experiment. Frozen experimental sources and their complete outputs are retained
separately. The active full-chain worktree and completed historical evidence
are preserved.

During this experiment, full-chain received those three prerequisites at
`fda7d1fe`, with receiving qualification recorded at `87945c80`. Its numerical
solver, physical action, precision and spectral-check source bytes agree with
this frozen baseline. Its subsequent shared finite-size guide and source-roster
changes remain independently qualified receiving work. This comparison does
not rerun or claim a new qualification of that shared guide.

## Methods and arithmetic

All approximate numerical work remains real `float64` or complex `complex128`.
The Hamiltonian action determines real versus complex arithmetic. Native
boundaries and retained arrays are checked; exact count arithmetic and indices
retain their exact types. Physical inputs include every original term and
sector. Final pair and subspace tolerances remain `1e-8` and `1e-5`.

The SciPy experiment varies the native LOBPCG restart control, auxiliary block
width and reference preconditioner. The [versioned LOBPCG documentation](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html)
defines `restartControl`; lowering it does not establish better convergence.
The existing real-ARPACK multiplicity counterexample remains a regression
requirement. No raw residual-passing ARPACK frame becomes accepted evidence.

The second standard implementation is unmodified
[PRIMME 3.2.3](https://pypi.org/project/primme/3.2.3/), built from the authenticated
source archive into an isolated experimental input. It uses Hermitian native
`dprimme`/`zprimme` calls and explicitly selects `primme_op_double`. The
convergence callback checks the actual native internal-precision setting and
working-vector dtype. No shared environment or default dependency changes.
Its [Python interface](https://www.cs.wm.edu/~axstat/software/doc/pyeigsh.html)
counts `maxiter` in matrix-vector products, not LOBPCG outer iterations. The
native physical comparison has a 20,480-column cap, recorded in native
statistics; the inherited driver label `native_maxiter=160` is not that cap.

## Native controls and original physical inputs

The common matrix inventory contains 176 retained full-spectrum oracles:
32 earlier real/complex degenerate controls, and 144 fresh controls with seeds
1200--1203. The latter cover eight prescribed-spectrum families, four Pauli
model families, and spin-one, qutrit-clock, mixed-qudit, fermion-hopping,
fermion-pairing and mixed fermion/qutrit models, each at two sizes.
Their dimensions are 64--729. Complete oracle accuracy is assessed separately.
These native matrix calls alone do not qualify physical compilation or the
adaptive policy. The two-size controls diversify dimensions; they are not
matched-coupling finite-size scaling evidence.

| Native configuration | Passes all prescribed requirements | Earlier 32 controls |
| --- | ---: | ---: |
| LOBPCG, restart control 20, double working width | 166/176 | 32/32 |
| LOBPCG, restart control 4, double working width | 163/176 | 32/32 |
| LOBPCG, restart control 4, requested plus eight working columns | 168/176 | 32/32 |
| PRIMME default minimum-time method, native block at most eight | 174/176 | 32/32 |

The LOBPCG narrower width also obeys its existing `5 * width <= dimension`
constraint. All 31 failed LOBPCG attempts and both PRIMME high-energy-scale
failures remain retained and nonpositive. No residual-passing wrong indexed
subspace was found in these particular native block runs. This finite cohort
does not estimate a universal failure probability.

All original-input native physical attempts request 32 states, use one thread
and retain the same final acceptance tests. The table reports native solve
time, not complete adaptive time.

| Input and configuration | Native seconds | Hamiltonian columns | Result |
| --- | ---: | ---: | --- |
| 2-by-4 LOBPCG, restart 4, width 64, reference | 162.30 | 16,566 | Pair checks fail. |
| 2-by-4 LOBPCG, restart 0, width 64, reference | 169.61 | 17,790 | Pair checks fail. |
| 2-by-4 LOBPCG, restart 4, width 48, reference | 110.04 | 11,911 | Pair checks fail. |
| 2-by-4 LOBPCG, restart 4, width 64, no reference | 23.95 | 10,432 | Pair checks fail. |
| 3-by-3 LOBPCG, restart 4, width 64, reference | 229.78 | 3,386 | Pair and independently counted q=18 subspace checks pass. |
| 2-by-4 PRIMME, reference | 69.43 | 3,001 | Pair and counted q=3,7,8,9,13,16,24 checks pass. |
| 3-by-3 PRIMME, reference | 68.69 | 664 | Pair and counted q=18 checks pass. |
| 2-by-4 PRIMME, no reference | 69.53 | 18,829 | Same counted subspace checks pass. |

Reference preconditioning substantially reduces PRIMME Hamiltonian actions on
2-by-4 without reducing its observed wall time. Its own actions consume the
saved work. This rules out treating a smaller Hamiltonian-action count as a
whole-path speedup. All timings are local observations, not portable bounds.
The counted 18-state band remains a finite-threshold subspace, not an exact
ground-state degeneracy or a thermodynamic gap.

## Complete adaptive controls

Three frozen strategies consume the same prospective plan with fresh seeds
1300 and 1301. The baseline uses the qualified SciPy calls and custom residual
fallback. The SciPy variant replaces only that fallback with a native LOBPCG
call on the previous entire working block and remaining iteration allocation.
The PRIMME variant calls the standard native library through the same untrusted
working-block return boundary. It requests every existing auxiliary column;
that adapter is an experiment, not a qualified PRIMME allocation design.

Each policy completes 104 cases: 72 ordinary cases across all 18 families and
two sizes, plus 32 deliberately omitted-ground-state or biased-boundary
outputs. The existing independent assessor checks every supported spectral
prefix, gap bound and subspace. Sixty ordinary cases require useful recovery
of 142 distinct subspaces. The plan contains 143 count requests because one
four-state request occurs twice in one case. All required subspaces are found.
Oracle matrices, energies, states and physical input bytes agree across the
three policies. Physical/local model actions are also checked against the
independent complete construction through the actual compiler.

| Whole policy | Ordinary / fault checks | Ordinary adaptive seconds | Ordinary supported subspaces | Custom calls in ordinary cases |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 72/72 and 32/32 | 34.49 | 275 | 18 |
| Native LOBPCG recovery | 72/72 and 32/32 | 34.25 | 274 | 0 |
| PRIMME working-block adapter | 72/72 and 32/32 | 54.26 | 253 | 0 |

Fault checks pass when no incorrect claim is accepted. They may still recover
correct unaffected subspaces; they are not required to reject every output.
Ordinary accepted subspaces beyond the declared recovery requirements differ
between policies. In particular, the SciPy variant leaves one additional
qutrit q=21 prefix unresolved. No policy may turn that difference into stronger
coverage evidence. One high-scale oracle cannot meet the requested pair
accuracy and carries no useful-recovery obligation; other families may also
have no predeclared recovery count. A cohort pass is not uniform scale or
offset robustness.

Adaptive seconds above come from the existing solver cost owner and exclude
independent oracle construction. Full driver times, including oracle creation
and assessment, are retained separately. Synthetic matrix actions bypass the
physical action counter, so summing that counter across these cases would
misrepresent work.

## Complete original physical workflows

All six stages use the original physical and options bytes: initial count 8,
maximum count 32, minimum observation count 16, two independent starts,
padding 8, maximum iterations 160, and the same count and precision rules.
The following stage times include compilation, reference setup and actions,
native calls, recovery, numerical checks and archive writing. The common C job
also retains its final output-inventory and execution overhead.

| Whole strategy / input | Stage seconds | Returned states | Supported counted subspaces |
| --- | ---: | ---: | --- |
| Baseline / 2-by-4 | 165.40 | 32 | q=3,7,8,9,13,16 |
| Native LOBPCG recovery / 2-by-4 | 364.81 | 16 | q=3,7,8,9,13,16 |
| PRIMME working-block adapter / 2-by-4 | 201.73 | 32 | q=3,7,8,9,13,16,24 |
| Baseline / 3-by-3 | 206.40 | 32 | q=18 |
| Native LOBPCG recovery / 3-by-3 | 210.00 | 32 | q=18 |
| PRIMME working-block adapter / 3-by-3 | 223.09 | 32 | q=18 |

The LOBPCG replacement loses the broader 2-by-4 observation: its 32-state
attempt fails quality, leaving the earlier 16-state frame and an unresolved
window. Its individually counted supported subspaces still pass. The baseline
2-by-4 window is empirically stable while its q=24 precision is unresolved;
the PRIMME variant supports q=24 and retains a partially checked broader
window. Both 3-by-3 alternatives retain the baseline's counted q=18 result
and partially checked broader window. A returned count, a window status and
support for a particular subspace remain different claims.

The PRIMME 2-by-4 record exposes a concrete interface cost. Each of two early
calls requests 16 physical states but asks the library for all 32 working
columns. Both return 24 converged native pairs. The inherited interface rejects
their shape before physical pair validation, and each start is repeated with
a larger allocation. Those partial pairs are not retroactively declared
valid. They demonstrate why a production interface must distinguish requested
states, optional working vectors and partial native convergence. Similarly,
153.95 of its 201.10 adaptive seconds are reference-preconditioner actions;
fewer Hamiltonian columns alone do not demonstrate a gain.

All six archives reopen with eigensolver entrypoints disabled. Every one of
their 24 files remains byte-identical. Comparison of each alternative with its
baseline on all baseline-supported subspaces passes; the largest mutual
subspace leakage is `2.56e-9`, below `1e-5`, and corresponding energy differences
stay below `7.2e-13`. The additional PRIMME q=24 support uses the independent
count and precision check, not a claim that the baseline q=24 frame is accurate.

All five C jobs are collected and their reservations released. The final
six-stage job takes 1371.80 seconds with sampled peak RSS 5,255,856,128 bytes,
inside the declared 16-GiB allocation. All 3,708 retained array headers are
double: 2,603 real and 1,105 complex. The separate native PRIMME controls observe
double internal precision in all 176 cases, including 89 real and 87 complex
Hamiltonians. Array storage checks alone would not establish native precision.

## Experimental limits

Both alternative sources change only `low_energy.py` relative to the frozen
numerical baseline. The PRIMME helper and authenticated native extension are
additional frozen execution inputs. These alternatives are not production
backend registrations. In particular, inherited window kernel/native-call cap
labels have not been adapted to the changed method; the actual attempt logs
and source define this experiment's allocation. PRIMME's adapter multiplies
the per-call iteration allocation by the working width to obtain its native
column cap. A production cutover must expose accurate method/allocation
metadata and qualify source consumers instead of inheriting those labels.

Representative controls, native failure injection, observer-failure array
comparisons, actual archive publication and reopen preflights precede the
long runs. Long science runs use frozen C `LocalExecution` requests, one
compute process and a passive watcher. Completed output inventories include
failures and arrays. No running source is patched and no completed archive is
rewritten. Production eigensolver code is unchanged, so this research unit
does not claim a new development-gate pass or completed backend migration.

The bounded verification is complete; selecting and qualifying a production
standard-block policy remains open. Neither more frequent LOBPCG restart nor
the current PRIMME adapter qualifies as a general replacement. The existing
fallback has a measured benefit against the tested LOBPCG substitution, but
this does not establish its necessity against a correctly integrated standard
library. The next unit must separate requested eigenpairs from native working
space, expose correct native work limits, compare complete preconditioned and
unpreconditioned policies, and rerun retained failures plus fresh cases from
seed 1400. No precision or coverage requirement changes to obtain a pass.

Local evidence uses work key `numerical-standard-block-9e3cj2az`. The retained
request identities, source manifests, drivers, build binding, complete
assessments and failed arrays make the comparison reproducible. Complete
original physical adaptive comparisons and their receiving disposition are
recorded with that evidence.
