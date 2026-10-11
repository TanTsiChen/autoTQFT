# Theory cluster receiving

This report receives the complete-category path through PR #227's ordinary PBS
interface. It does not qualify numerical solvers, choose a lattice model or
accept a scientific research campaign. Shared source identities and execution
checks are in the [command-boundary report](shared-cluster-receiving-2026-10-11.md).

## Theory-owned environment

Theory selects its own Python dependencies and exact Julia runtime/project/depot.
The independent deployment uses the existing theory-owned CPython distribution,
a fresh Python environment with the pinned requirements, and the current Julia
manifest. It inherits no numerical environment or native solver configuration.
The Julia binary is checked against its official release digest. Package setup
runs on an authorized theory compute host, separately from numerical tasks.
Concrete assignments, paths and commands remain in private theory records.
The [theory setup instructions](../INSTALL_AND_OPERATE.md#theory-environment-setup)
own the operational boundary.

The first control attempt exposed a deployment error: dependencies added only
through a parent `PYTHONPATH` overlay disappeared from the verifier's isolated
child. The public call raised an operational execution error before a proof
could be produced; it did not refute the input. Installing dependencies for the
selected interpreter restored the complete child path. The subsequent independent
theory environment removes the temporary numerical-interpreter dependency.
No verifier isolation, source binding or mathematical predicate is weakened.

## Scientific controls and consumers

The local baseline runs seven public `verify_record` controls using complete
original inputs: the existing scalar `category_test.c2` control and the
[rank-four/max-multiplicity-two matrix fixture](../../prototype/fixtures/mult_control_a4.spec.json).
It retains four `PROVED`, two `DISPROVED` and one `UNRESOLVED` record:

| Control | Local and final remote result |
| --- | --- |
| Scalar complete N/F | `PROVED` |
| Same parent with complete R | `PROVED` |
| Wrong F counterexample | `DISPROVED` |
| Wrong R counterexample against proved N/F | `DISPROVED` |
| Matrix complete N/F, genuine multiplicity two | `PROVED` |
| Same matrix parent with complete R | `PROVED` |
| Matrix input without the declared native runtime | `UNRESOLVED` |

The final independent environment obtains all seven expected remote results and
cold-reopens its original records. Matrix NF takes 21.19 s and dependent NFR
23.86 s in this bounded control; package installation is separate from these
scientific timings. PBS reports the command completed successfully.

Fifteen original files (2,965,104 bytes) transfer once and match the retained
remote bytes. A fresh local consumer checks the original mathematical inputs,
executed source bytes, scopes and stage outcomes against the local baseline.
All four positive records export readable category-to-lattice views with C and
category execution imports forbidden. No proof rerun or producing PBS job is
needed to consume the records. The repaired intermediate deployment remains a
separate attempt; final qualification belongs to the theory-owned environment.

The matrix control is a known symmetric category, not a new category, UMTC or
physical TQFT claim. Positive category records qualify their declared exact
scope; they do not automatically supply a physical interpretation. Inputs,
original records and private runtime observations remain separately retained
under `WORK/shared-cluster-receiving-20261011-kw9tp11_`.
