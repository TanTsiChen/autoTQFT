# Complete reference counts and ED workspace qualification

This numerical-method work starts from accepted full-chain `7e6d400b`, with
the separate [finite-size increment](finite-size-ed-qualification-2026-09-10.md)
applied. It preserves the physical contract and the active full-chain tree.
The implementation and local proof are in the
[reference-count design](../design/majorana-reference-counts.md). This report
concerns numerical methods, not an F blind study or a phase conclusion.

## Complete reference reduction

`majorana_reference` recognizes a connected simple cubic graph of rational
two-body Pauli bonds with three distinct axes at each vertex. It evaluates
every gauge character with the physical parity derived from the complete
ordered bond relation. Integer Pfaffian/rank calculations handle signs and
zero modes. Floating single-particle coordinates only propose an exact
integer congruence; a generalized-Gram interval proof bounds every eigenvalue.
Complete parity subset order statistics retain a declared low prefix and
prove why higher states cannot affect it. All nonreference physical terms
enter an exact operator-norm bound and remain in the physical eigensolver.

The ordinary D producer tries this count when physical counting is requested,
then falls back to the existing commuting/Clifford methods when necessary.
The archive reader validates the distinct method, parity, denominator and
prefix scope without repeating the calculation. The two existing source
inventories include the new dependency; shared entrypoints are unchanged.

The frozen complete-reference job is `nexec-fc62071f2fb7455e87bf38594b5a7b6d`,
request SHA-256 `700aef000a49ccfa57e11fcb6c9421b7bd8b51252abd1b4ba75440eed2cdb277`.
Its 20.96-second execution peaks at 148,488,192 sampled RSS bytes. The input is
the unchanged weak-field physical model used in earlier F qualifications;
only the declared shape varies.

| Shape | Physical dimension | Complete gauge characters | Single-particle matrix | Count time | Certified prefix counts through 32 |
|---|---:|---:|---:|---:|---|
| 2 by 4 | 65,536 | 512 | 16 by 16 | 0.341 s | 3, 7, 8, 9, 13, 16, 24 |
| 3 by 3 | 262,144 | 1,024 | 18 by 18 | 0.740 s | 18 |
| 3 by 4 | 16,777,216 | 8,192 | 24 by 24 | 7.252 s | 1, 19 |
| 4 by 3 | 16,777,216 | 8,192 | 24 by 24 | 7.298 s | 1, 19 |

For the first two shapes, independent complete Clifford-block spectra contain
all 65,536 and 262,144 states and agree with every reported bound. This removes
the roughly 512-GiB stored-reference-eigenbasis requirement of the previous
3-by-4 reference route. It does not provide 3-by-4 physical eigenvectors,
replace the physical weak-field Hamiltonian with its reference, or establish
ground-state degeneracy. All reported counts are finite named-interval counts.

## Physical working-vector cost

`block_ritz` updates its owned Fortran action/residual buffers in place,
uses column BLAS norms and releases obsolete SVD buffers before the next
Ritz frame. The physical space, search width, basis limit, restart rule,
iterations and acceptance checks are preserved. Existing conservative
planning estimates remain unchanged.

The matched kernel job is `nexec-89b377c303414754b107966dec4d8fd5`, request
`48b27433597116d96330a6f276bbe4f24411b6a7c8416620a9fc735174aa1a5a`.
Each arm is a fresh process on the same 262,144-dimensional action, random
starting bytes, 24 working vectors, basis limit 96 and ten iterations.
The old source is frozen as an explicit input. This measures a bounded
kernel workload; it does not assert convergence of that workload.

| Arithmetic | Previous RSS | New RSS | Previous time | New time |
|---|---:|---:|---:|---:|
| real | 972,816,384 B | 770,621,440 B | 3.640 s | 3.296 s |
| complex | 1,980,334,080 B | 1,576,796,160 B | 8.285 s | 7.958 s |

The measured reduction is about 20% in both paths. Ordered energies and
residual norms differ by at most `1.71e-13` and `1.08e-13`. These are local
measurements under concurrent development load, not portable speed guarantees.

## Qualification and retained counterexample

The final 121 affected tests pass, including complete spectra for five small cubic graphs,
arbitrary local-axis permutations, rational signed couplings, vertex order,
zero modes, wrong-parity controls, exact Pfaffian definitions, complete subset
enumeration, bad coordinates, allocation refusal and archive metadata faults.
Affected solver tests cover real/complex degenerate subspaces and observer
failure. The physical compiler is independently checked against complete
tensor spin matrices in generated controls.

The first campaign, `nexec-906a000965e24c3b933b96f181f08833`, retains 60 passing
exploration cases and 360 passing unchanged matched-size cases. Its next
60-case cohort contains one unmet utility requirement, so the final stage
does not run. In `triangular_prism-s903-none`, the first two energies differ
by about `1.9e-10`. The original test required a single ground vector despite
insufficient oracle subspace accuracy at tolerance `1e-5`. D correctly
retains the two-dimensional subspace and leaves the individual vector
unresolved. The complete physical input, oracle and original failed record
remain immutable.

The qualification requirement is corrected independently of the ED outcome:
the oracle's residual/separation estimate, with its arithmetic resolution,
must be at most one sixteenth of the requested subspace tolerance before
that boundary is a required utility outcome. Every inspected boundary and
the energy-only ground count remain recorded. The solver receives neither
oracle allocation nor manifold dimension. This is a correction of the test's
proposition, not an algorithm repair of the original single-vector request;
no accepted-state accuracy or fault control is relaxed. The retained example
also has a focused regression requiring the two-state result and unresolved
single-state precision. Further validation uses new seeds 1000--1003.

The final job `nexec-9e65123138b6453c8161c5b6003e45c4`, request
`03d91b699d4b205e8c5c55a299676c51933d3c2de7017c233f76d96293fd8d3f`, completes
all 900 checks in 300.83 seconds at 524,943,360 sampled RSS bytes:

| Cohort | Checks | Required useful recoveries |
|---|---:|---:|
| inspected cubic cases, seeds 820--823 and 900--903 | 120 | 30 |
| unchanged matched-size cases, seeds 600--603 | 360 | 116 |
| fresh cubic cases, seeds 1000--1003 | 60 | 16 |
| fresh matched-size cases, seeds 1000--1003 | 360 | 116 |

All required recoveries pass. The unchanged 360-case comparison reports
`no_regression_observed`, preserving inputs and requirements, with a median
observed solver-time ratio of 1.010. The corrected cubic utility requirement
is not passed off as an unchanged-requirement repair. The next unused seed
range begins at 1100.

## Full physical comparison and receiving checks

The original 3-by-3 main and strict input/option bytes remain identical in job
`nexec-8328199c538c4ec7908388f137fcf069`, request
`757d761c8d5ba8d252fb42d73898b4d0993e3c52609838970fff7fffaddd9bc0`.
Both return 32 checked states, retain the separately supported lowest-18-state
interval and report `partially_stable`; they do not claim complete coverage of
all 32 returned indices. The combined execution peaks at 6,958,727,168 sampled
RSS bytes, compared with 7,650,721,792 in the previous same-input job.

The controlled 2-by-4 job `nexec-ce94931dbbbb462cb3fb29ba3eadb136`, request
`58063b18da7f3a5fd82a1a0caa34626e99aa5e36f9c77cd38827efc37b19f768`, freezes
both source versions with one physical input and the original main options.
Both return 32 checked states and preserve candidates 3, 7, 8, 9, 13 and 16.
The combined execution peaks at 1,911,144,448 sampled RSS bytes.

| Physical workload | Previous solver time | New solver time |
|---|---:|---:|
| 2 by 4 | 195.02 s | 190.40 s |
| 3 by 3, main | 237.68 s | 219.59 s |
| 3 by 3, strict | 666.98 s | 654.99 s |

Six original/new physical archives reopen with their bound bytes and every
returned pair checked. All previously supported candidate dimensions agree.
Their mutual subspace leakage is below `2.75e-11`; energy differences are below
`8.53e-14`. The physical Hamiltonian, minimum window, count/iteration ceilings
and requested tolerances are unchanged. These local time comparisons remain
measurements under development load, not a portable speedup guarantee.

The ten-file source increment applies cleanly after its finite-size
prerequisite to isolated receiving commit `5e1d46ff`. The active full-chain
tree is preserved. Receiving verification passes 88 numerical/archive/C
consumer tests. Frozen receiving G0/G1 passes in 287.20 seconds, with
3,124,903,936 peak RSS bytes and zero swaps. All numerical jobs, including the
original failed qualification, are collected and their reservations released.
The source handoff, full-chain receiving decision and publication remain
separate actions.

## Remaining boundary

The reference-count bottleneck is reduced. Full physical-vector cost still
limits larger two-dimensional ED; bounded temporary-buffer savings do not
make the current complete 3-by-4 adaptive solve fit its allocation. Next
qualify a further physical-space/workspace or reference-state acceleration
with full state/sector accounting. Continue retained-failure and fresh-cohort
checks, then let full-chain choose and freeze a physically comparable size
study. Dense-series adaptation, geometric interpretation, blind analysis and
target comparison remain separate receiving work.
