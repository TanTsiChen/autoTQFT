# Low-energy ED: first consumer qualification

Status: bounded numerical qualification passed. Work package D remains in
progress for scalable coverage and role
integration. The isolated `research/low-energy-ed` worktree inherits the
reviewed full-chain snapshot at ledger sequence 1317 on `dc2f13e3`.
The inherited uncommitted source is part of that baseline; the commit alone
does not identify it. Its manifest SHA-256 is
`cd3a3b0d0e72aab2c3a6294d51f3614303ba73aa2cdd2ce5f70cfc6e7894ceeb`.

## Selected boundary

This increment supplies a bounded low-energy consumer and numerical decisions,
not a scientifically adequate size campaign. C owns persistent execution and
resource admission; its C0--C3 backend qualification is complete and has been
verified against the retained source and terminal records. E owns role and
continuation integration. Existing complete dense results and their quality
rules remain readable under their original semantics.

The source review uses hu's `56a6453184ce`: ED eigensolve, global merge and
state reconstruction contracts; the implementation registry; `SpectrumMetrics`
and `Feasibility`. General matrix-free action, sectorwise Lanczos and state
reconstruction remain specification-only. Reuse the coverage distinctions,
candidate-prefix semantics and storage-floor requirements. There is no existing
promoted solver to call or permission to claim those capabilities implemented.

[`low_energy.py`](../../prototype/autotqft/realization/low_energy.py) uses the
existing exact lattice column action to assemble a sparse finite Hermitian
Hamiltonian, preserving the unreduced physical basis and graded signs. It
checks exact Hermiticity before numerical conversion, then independently
checks every returned residual and the whole returned frame's orthogonality.
Neither these checks nor repeated-start agreement establishes lowest-state
coverage. No symmetry-sector restriction or physical projection is introduced.

The partial-state solver uses SciPy 1.18.0
[`lobpcg`](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.sparse.linalg.lobpcg.html).
When `5k > D`, the consumer explicitly selects and budgets an indexed dense
small-problem solve instead of inheriting SciPy's implicit fallback. Attempts
record the actual method, requested/returned counts, residual-converged count,
residual history, warnings and numerical quality. Residual convergence alone
does not qualify an independent frame or its coverage.

An explicitly budgeted SciPy
[`eigh` EVR](https://docs.scipy.org/doc/scipy-1.18.0/reference/generated/scipy.linalg.eigh.html)
eigenvalues-only calculation supplies a separate small-system index guard.
It checks every returned index, including multiplicity, and exposes the next
energy at the boundary. That extra energy has no returned state and is not
counted as a converged Ritz pair. This is a floating-point check, not exact
interval proof. Its dense workspace is an explicit scalability limit;
unperformed coverage remains unresolved. EVR vectors and an EVR guard on the
small-problem path are not algorithmically independent. Complete NumPy spectra
and projectors independently qualify both paths on the controls below.

`pilot_plan` uses complete spectra to retain competing prefixes and choose an
initial count with exterior levels. It binds normalized physical input hashes
and checks unchanged physical definitions, couplings, boundary conditions and
shape parity. It refuses count transfer across other changes. This conservative
compatibility rule does not prove commensurability or extrapolate a phase.
The next-size window remains a numerical allocation to reassess.

`solve` expands when the current window cuts a candidate or lacks the declared
exterior levels. Candidate counts and splitting/gap diagnostics come from
numerical observations; there is no target-rank or expected-GSD argument.
Allocation exhaustion, missing coverage and convergence failures remain
visible. A failed expansion retains the earlier checked frame and the failed
request's diagnostics. The scope is all prefixes of the returned window;
omitted physical prefixes remain unassessed. Even a complete finite spectrum
does not fulfill a request for more exterior levels than physically exist;
that disposition stays unresolved while retaining the complete returned frame.

`observe` connects those columns directly to the existing full projected local
matrices, connected correlations and ordinary EE/ES consumers. Each probe family
is computed in full or deferred under its allocation. Single-state entropy
inside a degenerate manifold depends on the numerical basis. These observations
do not supply TEE, a bulk gap, topological GSD or a phase assignment.

## Retained numerical qualification

The successful source manifest is
`4988d3288342c3950f469a8d13c733596f293aad3e70d5b5392776904af42c04`.
External local qualification storage retains the immutable source, launch
record, physical inputs, sparse Hamiltonians, energies and state columns,
quality/observation receipts, progress events, array reopen checks and an
evidence manifest. The ignored `.autotqft/d-qualification.json` locates it.
These are development controls, not admitted numerical-study or category
artifacts. The earlier failed serialization run is retained separately.

Each control runs in a fresh process with one BLAS thread, a 512 MiB numerical
allocation and a 256 MiB coverage suballocation. These small control allocations
are not general machine limits. The broader development context remains
approximately 32 GB, with aggregate headroom owned by execution admission.

| Control | Full dimension | Requested counts | Returned columns | Solve seconds | Process peak MiB | Assembly/solver estimate MiB |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Binary cell | 16 | 2, 4 | 4 | 0.0097 | 86.6 | 128.1 |
| Nonuniform complex fermion | 64 | 2, 4 | 4 | 0.0866 | 89.8 | 129.5 |
| Edge-qubit reference | 256 | 2, 4, 8 | 8 | 0.0934 | 89.7 | 143.2 |
| Binary cell, pilot-selected next size | 256 | 3 | 3 | 0.0302 | 88.8 | 131.1 |

All four Hamiltonians agree with the existing complete reference with zero
observed matrix difference. Maximum low-energy disagreement is below
`8e-15`; selected-projector Frobenius differences are below `1.2e-10`.
The edge-qubit control recovers the full four-dimensional low-energy subspace
through actual block iteration. The complex fermion action also agrees with
the separate source-formula implementation, including graded boundary signs.
Individual-state EE/ES agrees with the complete reference for a unique ground
state; degenerate-subspace local matrices are compared after the independently
determined basis rotation, and projector correlations agree.

Process peaks include imports and any pilot before the solve, and are sampled
before the complete reference calculation. The planning estimates include exact
assembly maps, sparse storage, iterative blocks, returned states, history and
a 128 MiB runtime allowance. A preliminary measurement showed the earlier
64 MiB allowance was below the observed import baseline. Coverage workspace is
estimated separately (about 0.019--4.063 MiB here) and charged against the same
allocation. Neither the estimates nor these tiny timing results establish a
portable upper bound, host reservation or scalable speedup.

The 17 D tests also exercise zero-residual omissions of a lower state or a
degenerate partner, duplicate and mismatched vectors, near-degenerate competing
prefixes, missing coverage budget, native solver/guard failures, nonconvergence,
failed and unaffordable expansion, finite-spectrum exterior-level exhaustion,
pre-allocation refusal, incompatible pilots,
probe deferral, strict JSON output and unavailable observation. A fresh process
consumes only normalized physical input and imports no target/category,
proposal or evidence modules. This qualifies the payload/import boundary;
it is not an OS access-control test.

The frozen D, dense-reference, first-round, physical-input, numerical-program
and handoff regression suites pass together: **82 tests**. Lifecycle,
scientific-reference, development-entry and validation-policy checks pass on
that final snapshot. Ordinary G0/G1 passes on the preceding frozen source
(`da8ac99481d27bdddc95004dba98fee8d3fae30a140078dba69058d3e436d9a8`);
the final exterior-level correction changes only the scoped numerical predicate
and its control, covered by the final 82-test replay and structural checks.
Scoped privacy, ledger and report-link checks pass on the final D delta.

The ordinary gate uses the existing complete development environment; focused
D checks use the separate pinned SciPy runtime. Earlier gate attempts exposed
read-only permissions copied into a disposable self-test fixture and missing
SAT evidence dependencies in that D-only runtime. These operational failures
remain retained; no source predicate or gate was weakened to obtain the pass.

## E/C connection and remaining D work

This delta adds the optional `requirements-numerical.txt`, the scoped consumer
and its tests, reference/inventory entries, this report and ledger notes.
It changes no shared role schema, numerical writer, historical dense artifact
or execution backend. Install the pinned base requirements and the optional
numerical requirements into the selected numerical runtime.

E can review the three existing call boundaries: complete pilot results and a
physical instance enter `pilot_plan`; an executable plan's count plus explicit
resource/tolerance policy enter `solve`; its checked result enters `observe`.
An unresolved pilot plan has no executable `initial_count`. Returned frame
quality, window completion and probe availability are separate dispositions.
The `.matrix` value is sparse: it must not enter the current dense NPZ writer
or complete-spectrum validator through an unchecked substitution.

C0--C3 is complete. C's qualified source manifest is
`1643d8ba00a270ee7dbeb7c06d072e51b35fe5d3cdf8226b87dbd9eece145992`;
its current implementation, tests and source inventory match the qualified
bytes, and the retained wrapper terminates successfully. Its 50-test focused
suite includes 19 actual execution controls, and its ordinary G0/G1 gate
passes. The owning C report is
`docs/reports/numerical-execution-backend-qualification-2026-09-09.md` in that
handoff. C's task ledger records completion; the D ledger records this external
dependency update separately rather than importing C's event sequence.

`LocalExecution.prepare` freezes reviewed Python stages and required outputs;
the qualified backend provides shared admission, independent compute lifetime,
inspection, stage-boundary stop, cancellation and bound collection. Its
`SUCCEEDED` disposition supplies no numerical acceptance. Stop is not an ED
iteration checkpoint, and driver-crash/host-reboot recovery remains outside
C's qualified scope. These distinctions carry into the D connection.

D no longer waits for backend qualification. The next bounded connection is
a low-energy result/reopening path that retains physical input and state/basis
bindings, sparse action, coverage and failures, followed by an actual small D
stage through C. The reviewed source closure and optional pinned SciPy runtime
must be included: C's existing `first_round_sources` is the dense-consumer
closure and does not include them. Qualify numerical reopening after collection;
E owns connection to the live role and its plugin lifecycle. The existing
complete-spectrum acceptance rule retains its original scope.

Scientific D work still needs coverage that scales beyond the dense index
guard, stronger iterative progress and resource calibration, and justified
geometry/size-series decisions with changing candidate windows. General
matrix-free action, verified sector reduction and solver checkpoints are not
supplied by this increment. Useful F studies require those capabilities plus
the reviewed consumer connection to the now-qualified C backend.

Concurrent theory was rechecked at `0c223f69` (selected Z13 constructor
coefficient boundary). This numerical slice consumes no category data and
does not import or reschedule that separate workstream.
