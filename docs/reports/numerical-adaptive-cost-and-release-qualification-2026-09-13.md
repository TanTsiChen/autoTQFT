# Adaptive ED, complete-path cost and scientific interpretation qualification

The selected numerical foundation and qualification work is complete on
implementation `39559a7d`: physical input and study/allocation boundaries,
raw Hamiltonian checks, standard default/robust calls, retained-state window
expansion, complete-path memory planning, larger requests and affected
finite-space measurements. A five-size analysis and an actual numerical-agent
evidence review also pass their declared checks. General full-chain release
remains separate: target-disclosure policy and receiving must be aligned with
the [audit disposition](numerical-target-disclosure-audit-2026-09-13.md).

Evidence is retained under work key `numerical-ed-closure-l2t9ukne`. Numerical
G0/G1 passes on `4c25e384`, whose numerical implementation is `39559a7d`.
The original large campaign remains bound to `756b6205`; its running source
was never edited. The actual research role uses receiving `344fe402`;
154 affected Python controls pass on full-chain receiving `1da67cf3`.
These source scopes are distinct.

## Numerical changes and small-reference qualification

Physical Hamiltonian definition, numerical research policy and C allocation
remain separate. Explicit dense/CSR checks examine the raw assembled
Hermiticity and imaginary-part norms before repair or a Hermitian driver.
Matrix-free definition checks avoid full assembly. Exact conjugation-norm
cancellation recognizes real actions represented through complex local
factors; a physical imaginary coefficient of magnitude `1e-15` stays complex.
All approximate arrays and arithmetic remain `float64` or `complex128`.

Default sparse ED remains standard SLEPc block LOBPCG with one standard GD
recovery; the robust option starts with GD. Expansion supplies retained states
through the standard initial-space interface. Independent comparisons use
fresh starts. A failed reused expansion now receives one cold GD attempt,
including direct robust requests; a failed cold GD attempt ends automatic
retries. No project-owned eigensolver, locking scheme or new package was added.

The changes pass 58 real/adaptive and 24 complex small-reference controls,
additional native-work accounting checks, 54 matrix/sector controls and
29 public partial-study controls. Small qualification compares ordered
energies, multiplicities and the appropriate complete or cluster-contained
subspaces against full diagonalization. A deliberately corrupted energy is
rejected while the unmodified comparison frame still passes.

Memory planning covers the maximum adaptive window, recovery, retained
workspaces, references, counting/complement checks and raw matrix checks.
Sparse storage uses exact local tensor-product nonzero bounds, including
restricted rows. Full-row scratch and COO/CSR construction still have separate
allowances. The native allocator reserve remains: the earlier complex
dimension-524,288 run measured 25.353 GB and exposed the old underestimate.
Cheap runs do not justify removing that reserve.

## Larger requests and reuse

Every listed run uses four allocated threads and double precision. GB below
means decimal GB. Times are complete consumer observations on a shared host,
not uncontended timing rankings. Process peaks are the reported process
measurements; C's sampled process-tree peaks are recorded separately.

| Physical control | Dimension | Window | Representation/path | Consumer seconds | Process peak GB |
| --- | ---: | --- | --- | ---: | ---: |
| Real massive open fermion chain | 1,048,576 | 4 to 8 | Matrix-free, reuse | 754.069 | 3.495 |
| Same request | 1,048,576 | 4 to 8 | Matrix-free, cold | 1,221.066 | 5.832 |
| Complex open fermion chain | 262,144 | 4 to 8 | CSR, reuse / cold | 227.756 / 255.229 | 9.252 / 7.908 |
| Wider real fermion window | 65,536 | 8 to 64 | CSR, reuse / cold | 85.497 / 87.809 | 1.570 / 1.579 |
| Strict perturbed 3x3 torus | 262,144 | 8 to 16 | Reuse, then cold GD recovery | 872.992 | 3.481 |
| Real massive open fermion chain | 1,048,576 | 4 to 8 | CSR, default | 172.472 | 3.915 |
| Same request and seeds | 1,048,576 | 4 to 8 | CSR, direct robust | 123.470 | 6.392 |

For the three matched fermion reuse/cold pairs, total native Hamiltonian-vector
actions are respectively 14,753/17,823, 16,566/18,270 and 103,352/113,112.
Reuse reduces native work in these cases. The million-dimensional CSR default
also uses 14,753 actions; its direct robust control uses 3,127. The latter
takes more peak memory. These results support retaining both standard paths
and comparing complete cost; they do not select a universally faster solver
or representation. There is no chip/platform optimization or one-thread
versus four-thread speedup claim.

### The strict 3x3 convergence failure

Reusing eight states as part of the initial space for a sixteen-state GD
request returned zero native converged states after 1,920 iterations. This is
nonconvergence within the iteration allocation. It is **not** an observed
wrong lowest-sixteen spectrum, nor evidence that a four-state ground band was
truncated by the requested window. The original failed expansion and retained
eight-state result remain unchanged.

At the same physical parameters, seeds, pair tolerance `1e-12` and subspace
tolerance `1e-7`, the corrected path retains that failure and then obtains
16/16 from cold GD in 534 iterations, followed by an independent 16/16 return
in 547 iterations. C elapsed time is 873.498 seconds, sampled peak 3.516 GB,
and the complete-path estimate is 14.877 GB. No tolerance was relaxed.

The recovered frame agrees with the independent retained 32-state sparse
reference: maximum energy error `3.38e-13`, and q=4/q=5 span errors
`4.27e-13`/`1.06e-12`. Both prefix precision checks pass. The proper q=2
subspace remains unresolved under its residual/separation requirement, and
two fine-cluster comparisons remain unresolved. The sparse reference is not
a full diagonalization or a certificate for every higher prefix.

### Independent larger references and resource admission

The first six fermion frames pass comparison of all 160 requested columns
against complete noninteracting Fock energies and independently QuSpin-checked
Slater states. The follow-up length-12 and two million-dimensional CSR frames
pass all 24 further columns. Maximum ordered-energy errors in those three
follow-ups are `2.22e-15`, `1.33e-15` and `1.82e-13`. The largest controls
enumerate 1,048,576 many-body energies; they do not perform dense full
diagonalization of a million-dimensional Hamiltonian. Earlier small full
diagonalizations qualify the comparison construction.

The final CSR pair completes through C in 297.234 seconds with sampled peak
6.429 GB, below the 28.719 GB complete-path estimate and 29 GB grant. The
reserve covers recovery and workspaces that may not all be resident in an
easy run. It is a planning upper estimate, not a measured peak or a universal
allocator guarantee. The earlier eight-stage campaign's sampled peak is
9.290 GB. All local concurrent allocations remain within 32 GB.

C initially defers the combined final request when host headroom is below
29 GB. That unstarted request is explicitly cancelled before dispatch and
retained; the inexpensive length-12 point is submitted separately. It completes
in 0.778 seconds with sampled peak 160.416 MB against a 253.681 MB estimate.
The 29 GB CSR pair subsequently passes admission. No running ED is killed for
elapsed time or memory estimates. Standard-library thread settings are bound
per job before import. Serial small kernels and serial standard CSR operations
are valid behavior; the abandoned CSR thread-wrapper draft was never committed
or included in a run source.

## Measurements, geometry and scientific interpretation

All 72 finite-local-space controls pass on the corrected numerical source:
spinless/spinful fermions, hard-core bosons, finite-cutoff bosons, spin-1/2,
spin-1 and spin-3/2, with real, complex and degenerate cases and mapped lattice
axes. General spin-s controls remain part of the earlier qualification.
All fourteen selected topological/string controls pass, covering the seven
torus and seven AKLT/trivial embeddings. Existing perturbed TEE/MES controls
retain their scope. Conditional modular measurements still require qualified
subspaces, cuts/bases or physical actions; a measured finite overlap is not
automatically modular S/T.

A fresh public size assessment reopens unchanged length 8, 10, 12, 16 and 20
massive open-chain frames, each joined to its independent reference comparison.
For the known q=1 gap `3 - 2*cos(pi/(L+1))`, the declared inverse-power model
uses powers 2 and 4, remainder amplitude 3 at power 6, and checks inclusion
and omission of the smallest point. Both conditional limit intervals contain
the known limit 1; their union is approximately
`[0.9999991581, 1.0000011874]`. No ED or Hamiltonian action is repeated.
The public result leaves physical GSD and unconditional bulk gap unset.
Original torus evidence still distinguishes fixed-width growth from growth
of both cycles; two square sizes do not establish a two-dimensional limit.

An actual `gpt-6-astra` numerical role, effort `max`, receives the physical
model, a numerical review question and two complete prior studies. No category
or predicted multiplicity is supplied. Hamiltonian recognition is possible;
absence of an explicit target does not prove prior ignorance. The review
submits no ED job and preserves all 107 original files.

The frozen analysis distinguishes native partial returns, physical pair-check
failures, ordered-level coverage, proper-prefix precision and finite-band
selection. It corrects the earlier prose claiming dense-prefix precision was
unassessed by citing the original recorded assessments. It preserves that
prose and the numerical records. It also distinguishes a split four-state band
from exact finite degeneracy and refuses a bulk or modular conclusion from
the available geometry and entropy minima.

The agent chooses three further retained-state measurements on seventeen
supports. They expose the difference between onsite/corner observations,
longer local supports and winding supports on thin tori. Every new measurement
agrees with independent QuSpin Pauli-algebra actions on the same retained
frames; maximum discrepancy is `1.74e-13`. Its proposed next study increases
both cycle lengths and checks support/commensurability, with explicit
feasibility limits. This is a qualified example of scientific interpretation
and choosing informative measurements, not evidence of universal agent
reliability or a new eigensolver capability.

## Preserved operational failures and delivery boundary

The first torus measurement launch omitted its fixture and failed before
computation; the seven corrected torus controls pass. The added measurement
assessor initially omitted two transitive helper dependencies in successive
launches; the complete source closure passes all seventeen regions. The first
five-size assessor compared a raw case with its normalized physical archive;
comparison through the public physical-input exporter passes all five cases.
Original failures and successful successors are retained separately. None is
relabeled as an eigensolver discrepancy, and no producer evidence is rewritten.

Shared qualification includes 154 Python tests on `1da67cf3`, the earlier
93 numerical-program/job/finite-size and three focused comparison controls,
and eight actual DSH composition controls on `344fe402`. Environment failures
of the older DSH attempts retain their original outcomes. The actual review
and its seventeen numerical checks qualify retained-evidence interpretation;
they do not test a staged full-chain target-disclosure successor.

The remaining shared work is to align the disclosure policy, receive the
selected implementation, and exercise its actual preparation, comparison,
feedback and inherited-context boundaries with adverse hypotheses. Current
full-chain development supplies explicit hypotheses by default and preserves
their provenance; that differs from the proposed staged baseline. Numerical
qualification does not settle that policy difference. Further physical
research should use the qualified tools for concrete questions; it need not
reopen solver selection, add a GSD classifier or require a positive phase
conclusion as a release condition.
