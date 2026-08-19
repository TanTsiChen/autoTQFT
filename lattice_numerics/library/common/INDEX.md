# Common Numerical Contracts

The common layer owns method-independent conventions, execution behavior,
typed artifacts, observable workflows, geometry adapters, and benchmark
comparison policy.

| Area | Index or contract | Purpose |
| --- | --- | --- |
| Conventions | `lattice_numerics/library/common/conventions/INDEX.md` | Indexing, quantum-number, numerical-bound, and provenance rules |
| Execution | `lattice_numerics/library/common/execution/INDEX.md` | Run lifecycle, tests, monitoring, and transactional outputs |
| Artifacts | `lattice_numerics/library/common/artifacts/INDEX.md` | Versioned artifact registry and schemas |
| Observables | `lattice_numerics/library/common/observables/INDEX.md` | Method-independent scientific workflow registry |
| Diagnostics | `lattice_numerics/library/common/diagnostics/INDEX.md` | Criterion suites, mechanical claim rules, and comprehensive report contracts |
| Geometries | `lattice_numerics/library/common/geometries/INDEX.md` | Cut, homology, and microscopic-operator adapters |
| Implementations | `lattice_numerics/library/common/implementations/INDEX.md` | Callable common post-processing status and promotion gates |
| Benchmarks | `lattice_numerics/library/common/benchmarks/comparator.md` | Post-seal oracle comparison contract |
| Workflow manifests | `lattice_numerics/library/common/workflow_manifest.md` | Machine-readable routing and DAG contract |

Load only the common components referenced by the selected workflow manifests.
The common layer does not choose a model, method implementation, environment,
or resource. Automatic invocation resolves the common implementation registry;
the existence of an observable contract does not imply executable code.

The multi-size diagnosis layer composes campaign, symmetry-fingerprint,
finite-size-scaling, local-indistinguishability, Modular-route, and integrated
diagnosis artifacts. Its route selector is evidence-producing post-processing;
execution of the selected ED branch remains owned by the method composite.
Criterion diagnostics are immutable children of validated raw artifacts. They
do not repair raw data or collapse independent evidence into one observable
status.
