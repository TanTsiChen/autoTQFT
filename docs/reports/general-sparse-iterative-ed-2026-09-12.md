# General sparse and tensor ED, 2026-09-12

The numerical release work adds a public full-CSR representation to the
existing adaptive ED algorithm. It preserves the physical Hilbert space,
requested pairs, double precision, native Hermitian libraries and scientific
acceptance checks. This is an incremental qualification, not general release.

## One compiler and adaptive solver

`matrix_free.ProductOperator` now owns the generic numeric sparse assembler
previously used only for conserved sectors. Full Hamiltonians, verified
sector blocks and final observable restrictions consume the same exact local
products, geometry order and JW semantics. Observable words are still composed
before restriction. Compilation and native real arithmetic remain separate
from complex-valued measurements.

The public plan accepts `auto`, `dense`, `sparse` and `matrix_free`. After its
complete-pilot choice, `auto` selects CSR when conservative assembly and native
workspace estimates fit; otherwise it selects tensor action. The common entry
is `low_energy.solve_iterative`. Existing live callers use that name directly;
no compatibility solver or second adaptive algorithm is added. Historical
request and archive method tags remain readable. New archives retain actual
representation, assembly cost, native attempts and physical coordinates.

## Correctness and cost evidence

Work key `numerical-ed-release-_jba1xca` retains source manifests
`csr-candidate-2` and `csr-candidate-3`, every experiment, raw failures and
comparisons. Candidate 3 changes allocation accounting after the candidate 2
measurements; its final C experiment exercises that revised preflight.

Seven local-space real/complex actions agree with independent full matrices.
Assembly refusal precedes physical-index allocation. Initialization, progress,
return and injected failure are observable; a broken observer preserves the
CSR arrays. The initial combined regression passes 159 tests; the comparison
suite passes 40 tests. The later progress control and 72 allocation/native
regressions pass separately. These overlapping counts are not additive.

Both 104-case cohorts run completely. In each, 40 physical models change to
CSR; the 64 synthetic-spectrum and deliberately faulted controls retain their
original injected action. The comparator explicitly allows only the declared
representation difference. Hamiltonians, tolerances, native allocations,
required recoveries and denominator remain identical. All ten group comparisons
report no regression. Ordinary strict whole-request counts remain 68/72 for
52000/52001 and 63/72 for 96000/96001. Original fine-subspace and
large-bandwidth failures remain failures. The 32 fault cases in each cohort
retain their required detection/recovery behavior.

The same interacting 3x3 qutrit problem (dimension 19,683) returns 18 states
using the public solver. Every returned ordered energy and complete/contained
cluster is compared against the retained independent partial QuSpin reference;
entropy, Renyi-2 entropy and a projected local operator are also compared.

| Native solver | Four threads | Eight threads |
| --- | ---: | ---: |
| LOBPCG | 15.88 s | 15.99 s |
| PRIMME | 14.72 s | 14.77 s |

Times include compilation, CSR assembly, ED, archive writing and the same final
measurements. All four runs pass. Maximum ordered-energy error is 4.87e-13,
subspace error 5.87e-9 and entropy error 8.62e-14. All use the same 2 GiB
allocation. These observations support the representation option; they do not
establish universal backend ordering or multicore scaling. Standard CSR action
uses SciPy's operation and the native solver retains its declared thread
settings. No single-core restriction is introduced.

## Memory and actual execution

The first costs show why peak phases need allocator context. One-width native
workspace plus resident CSR underestimates later process RSS. The revised
preflight retains a bounded allowance for freed assembly buffers and, for
PRIMME, each earlier allocation shape allowed by the doubling/terminal-clipping
growth rule. It also uses the actual exact centered tensor sum when needed;
its pre-cancellation assembly can be larger than the original matrix. Runtime
growth and complementary probes include the retained assembly allowance.

The final real C experiment chooses CSR automatically with a 1.70 GB planning
upper estimate under a 2 GiB grant. It samples 0.835 GB peak RSS and completes
in 15.06 s. Initialization and subsequent output are reviewed nine times;
3,292 progress events are consumed through the final page. All 18 returned
pairs and physical entropy pass the independent partial-reference comparison.
Its 24 retained files reopen unchanged with eigensolvers disabled. Earlier
32-site selected-sector C evidence also reopens with 62 unchanged files.
No C scheduling subsystem or termination threshold is added.

An earlier C calculation also succeeded. Its assessment script mistakenly
called a complete-reference comparator on the partial QuSpin reference. The
exception remains retained; a fresh research continuation reads the existing
states, applies the correctly scoped comparison and freezes the result without
repeating ED. A failed initial source-copy attempt on a directory symlink is
also retained; only the subsequent complete manifested snapshots are consumed.

## Remaining scientific work

Fine-direction accuracy requires distinguishing native error, reference
conditioning and differences between represented operators. General path
transport, physical T interpretation, discriminating geometry/perturbation
studies and fresh blind numerical-agent research remain open. Selected-sector
results still do not establish unrestricted sector ordering. This delivery
does not authorize publication or claim a completed numerical release.
