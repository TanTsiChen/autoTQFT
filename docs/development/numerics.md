# Numerical studies

[autoTQFT](../../README.md) · [Development](../DEVELOPMENT.md) · [Technical specifications](specifications.md#lattice-research)

For a new calculation, use [the Python package](../../prototype/autotqft/numerical/README.md)
directly or give the numerical agent [the physical input files](../guides/numerical-research.md#ordinary-file-numerical-research).
The [numerical protocol](../design/first-round-numerical-protocol.md) describes
the evidence needed to interpret the results.

## Check a calculation

| Step | What to check |
| --- | --- |
| [Prepare inputs](../design/numerical-input.md) | Verify the Hamiltonian and physical constraints together, including the filling or magnetization. |
| [ED](../../prototype/autotqft/numerical/ed-operations.md) or [DMRG](../../prototype/autotqft/numerical/mps-operations.md) | Inspect residuals and state overlaps. Check [which sectors and levels were resolved](../design/first-round-numerical-protocol.md#observable-inputs-and-spectral-scope) before inferring a gap. |
| [Local measurements](../../prototype/autotqft/numerical/mps-operations.md#local-operators-and-correlations) | Compare matrix elements within the candidate subspace and correlations at different separations. |
| [Modular data](../../prototype/autotqft/numerical/entanglement.md#conditional-modular-routes) | Check the cut geometry, the bases of minimally entangled states and their relative phases. |
| [Entanglement entropy](../../prototype/autotqft/numerical/entanglement.md#what-each-method-measures) | Inspect the regions and the finite sizes entering an entropy subtraction. |

## Test a change

[Six small lattice models](../../examples/testset-1/README.md) provide
direct calculations for checking numerical methods. The
[numerical agent benchmark](../../harness/benchmarks/numerical/README.md)
also tests how an agent chooses and interprets calculations. Keep benchmark
answers outside the agent's inputs. See [test selection](../design/first-round-numerical-protocol.md#numerical-test-selection-and-autonomous-acceptance)
and the [benchmark criteria](../ROADMAP.md#first-release-benchmark-and-publication-boundary).

## Resume work

[Resume a research session](../guides/numerical-research/resuming.md) with
its original workspace. For a retained study that used `numerical-study`,
follow [checkpoint recovery](../guides/comparison.md#persistent-numerical-execution).

[Earlier numerical studies and reviews](archive.md#numerical-studies)
