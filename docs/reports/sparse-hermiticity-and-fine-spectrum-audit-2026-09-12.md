# Sparse Hermiticity and fine-spectrum audit, 2026-09-12

This corrective increment follows `f373a21e`, whose clean-source G0/G1 passes.
It separates three numerical issues without changing any original strict
comparison tolerance, cluster membership or failed outcome.

## Represented Hamiltonian

Six retained Ising/qutrit counterexamples are compared with complete LAPACK
`evd` and `evr` references built from the actual CSR matrix. Four qutrit
assemblies differ from the independent tensor reference by operator norms
around 1e-15 to 3e-15 and have anti-Hermitian accumulation defects of similar
size. The two Ising matrices are byte-identical to their independent references
and exactly real symmetric. These facts already exclude a single common
explanation for all six discrepancies.

After exact physical Hermiticity is established, `Hamiltonian.sparse_matrix`
now averages conjugate numeric entries and records the correction norm.
This gives the iterative action and either triangle of a standard dense
Hermitian solve the same represented matrix. It does not repair a physically
non-Hermitian input, which remains refused by compilation. General ordered
observables retain their unsymmetrized action. Verified sector Hamiltonians
share the same pairing, and conversion diagnostics include the correction.
The assembly estimate reserves the additional sparse workspace before building
physical indices. Pairing has separate start/return/failure observations.

The resulting matrices have exactly zero represented Hermiticity defect in
all six repeated audits. Original clusters and forward-error tolerances remain
fixed. The correction does not make the original fine-direction failures pass.

## Native error and reference conditioning

On the corrected matrices, `evd` and `evr` disagree in the finest compared
directions by approximately 8.9e-4 to 6.0e-2 for the qutrit cases, and 3.7e-5
to 5.4e-5 for the Ising cases. Their residual/separation reference audits remain
unresolved at the requested 1e-5 state tolerance. This is additional evidence;
it does not replace or weaken the original strict tests.

One six-site qutrit result has a much larger native error: about 0.83 in the
single direction starting at index 15. Its lower supported spans are separate
claims. A same-matrix native comparison finds:

| Native request | Returned count | Largest same-matrix direction error | Elapsed |
| --- | ---: | ---: | ---: |
| PRIMME, original 1e-8 pair tolerance | 16 | 0.00352 | 1.26 s |
| LOBPCG, tighter 1e-12 pair tolerance | 24 | 0.00360 | 2.98 s |
| PRIMME, tighter 1e-12 pair tolerance | 16 | 0.00425 | 1.19 s |

All are still compared at the original reference/forward-error tolerances;
all remain strict failures. The larger LOBPCG return is explicit and is not
called a repair of the original count. These results show that some native
error is reducible, while simply tightening a residual further does not
reliably resolve the finest directions. They do not justify blaming ARPACK,
choosing a universal backend from one example, or accepting an inaccurate
single direction because its containing band is useful.

## Regression and cost

Work key `numerical-ed-release-_jba1xca` retains the source manifest
`hermitian-candidate-1`, both represented-matrix audits, all three native
experiments, and two complete 104-case matched campaigns. All ten group
comparisons report no regression. Ordinary strict whole-request counts remain
68/72 and 63/72; the original failures are retained. The 66-test action,
sector and public-study regression passes, followed by the pairing progress
control after adding its separate events.

The same interacting 3x3 qutrit full-task comparison also passes at four and
eight threads. LOBPCG takes 15.06/14.94 s and PRIMME 14.28/14.27 s, including
the same archive and final observations. Energies, complete/contained subspaces
and physical measurements agree with the independent partial QuSpin reference.
These are same-input observations, not universal cost or scaling claims.

The correction closes represented sparse Hermiticity. Native forward accuracy
and conditional reference precision remain explicit development obligations.
Public path transport and broader numerical-agent research remain separate
pending work; no numerical release or phase conclusion is asserted here.
