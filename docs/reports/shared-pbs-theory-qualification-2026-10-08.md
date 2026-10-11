# Shared PBS execution: theory consumer qualification

The ordinary-command interface under `autotqft.execution` serves theory,
lattice and numerical callers. This receiving runs the existing exact category
verifier on PBS without changing its mathematics, records or runtime adapter.
It qualifies a scalar theory consumer and the execution boundary, not a general
remote theory or numerical release.

## Ownership and placement

| Owner | Responsibility |
| --- | --- |
| Scientific caller | Choose the computation, qualified program/environment, actual resource requirements, dependencies and useful continuation; interpret its own outputs. |
| Shared execution tool | Submit an ordinary foreground command, expose process status/logs and actual placement, and request an explicit stop. |
| PBS | Queue, allocate the requested compute resources and release them after execution. |
| Scientific data owner | Stage necessary inputs, select useful outputs/checkpoints and retain the original scientific formats. |

The theory verifier's mathematical subprocess adapter remains inside its
command. C does not acquire proof validity, category completion, solver resume,
data-transfer or scientific scheduling responsibilities. Native threading beyond
BLAS, including Julia workers, is configured by the caller within the request.
A nonzero CLI exit alone does not distinguish a mathematical counterexample from
an unresolved verification: the retained theory record does.

Remote theory and numerical computations use disjoint physical compute hosts.
Login/submission hosts only provide control, staging and inspection. The common
private configuration supplies each physical destination and excluded login
hosts; the thin adapter forwards PBS's native host constraint and checks actual
placement before starting the command. Different profiles on the same PBS
endpoint cannot name the same physical host. Owners use their assigned profiles;
the adapter neither classifies command text by scientific domain nor manages
host reassignment. All sessions must use the consistent shared configuration.

This separation **does not apply to the local development machine**. Local
theory and numerical work may share its authorized allocation with suitable
resource estimates. Local execution remains the default; neither a busy local
pool nor a configured cluster silently switches a calculation to another host.

The [PBS interface](../../prototype/autotqft/execution/PBS.md) owns the portable
configuration and operational instructions. Addresses, accounts, node names,
actual profiles and raw scheduler records remain in private work storage.

## Actual scientific receiving

The unchanged theory source is `6dc1c687d37d71abcfd765651fb77425c2e97625` from
the independent theory reconstruction line. Only its selected Python theory
sources, schema and dependency declarations were staged: 120 files, 1,401,025
bytes. This does not import that line or an older theory executor into numerical
production. Exact source and original input bytes are retained with the test.

The public command is `python -B -m autotqft.evidence.category verify`, followed
by the existing `reopen` command. Both local and remote scalar verification use
Python 3.12.13 and SymPy 1.14.0. The remote environment was prepared in a PBS
allocation. Verification inputs and temporary files use a fresh node-local
workspace; source/packages remain shared and read-only. The completed product
is copied once, checked and retained before the temporary workspace is removed.

| Case | Scientific result | Check |
| --- | --- | --- |
| Complete rank-two semion N/F | PROVED | Complete pentagons, invertible F matrices and nonzero duality bubbles. |
| R over that retained N/F parent | PROVED | Original parent binding and both exact hexagon equations. |
| Incorrect nontrivial F entry | DISPROVED | Exact pentagon counterexample with residue -3. |
| Incorrect nontrivial R entry | DISPROVED | Exact hexagon counterexample with residue -5. |
| Matrix input without its required native runtime | UNRESOLVED | Missing runtime does not become a category refutation. |

Each command requested one CPU and 512 MiB. These are test requests, not
production defaults or measured memory peaks. The five command-plus-retention
times were approximately 0.48–1.04 seconds. Scheduler history was unavailable,
so no absent RSS measurement is invented.

All five original category records are byte-for-byte equal to their local
baselines. Public reopening preserves their scopes, inputs and outcomes, with
the parent proof present in the braided record. An independent read control
forbids importing the verifier or execution adapter and still reopens all five
products. This is persistence and composition qualification; the local and
remote runs use the same mathematical implementation, not independent proofs.

The first four scientific cases preceded the explicit-host addition; the final
parent-dependent case uses the new placement constraint. Two separate real PBS
controls also ran under the theory and numerical destination profiles, observed
different physical compute hosts, and excluded login. Earlier ordinary success,
nonzero exit and cancellation controls retain their separate evidence. Native
queue/node inspection checks final resource release rather than inferring it
from the command's own exit message.

## Validation and handoff

The final placement change passes 24 portable PBS tests, including wrong-host
refusal before command execution, missing PBS allocation, duplicate destination
configuration, resource requests, receipt recovery and native cleanup. The
unchanged local runner's 47 controls also pass. Privacy checks include 26
self-tests and the affected files; real site configuration remains ignored.

The theory owner can use its existing command and public record reader with the
same backend. Its next selected remote mathematical runtime needs its own small
scientific qualification. Julia/Singular, high-multiplicity verification and
remote ED/DMRG runtimes are not qualified by this scalar receiving. No new
controller, scientific result protocol, universal cost model or theory-source
modification was needed.

Evidence and exact reproduction material are retained under
`WORK/shared-pbs-theory-yu7i1qtp`: source reference, inputs, local/remote original
records, environment versions, commands, comparison, execution and placement
observations. The reusable remote environment and small proof products remain;
per-command scratch and transfer staging do not. Private handles suffice for
later inspection. Independent receiving and publication remain separate.
