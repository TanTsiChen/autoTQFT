# Physical sector reuse: bounded numerical qualification

This work addresses [#301](https://github.com/TanTsiChen/autoTQFT/issues/301),
with the research-decision boundary in #148. It follows the ninth full-chain
delivery received under #299. This is a focused method study, not another
fresh-model release campaign, a new eigensolver, or a symmetry-discovery gate.

## Selected problem and scope

The original constrained kagome ring-exchange study checked exact translation
equivalences after starting its four-sector calculation. Those checks correctly
supported an unavailable excitation energy without inventing its vector. On
the 5x4 instance, the two second-of-pair solves consumed 8971.86 seconds out of
17019.78 seconds total. This identifies duplicate spectral work; it is not a
measured optimized speedup, since state transformations and measurements also
cost time.

The finite Hamiltonian and the zero-magnetization condition on **every**
hexagon remain the physical input. The additional seam parities are
computational sectors; no new physical restriction or phase conclusion follows
from their labels. The original report binding is
`143ac1e73992fa9996dc8396f5852975176aab19497610024a538e8cc8baa96d`.

This bounded unit was selected against further refinement of the unsuccessful
Dehn seam and an unsupported larger-MPS escalation. Its useful outcome is
reliable reuse of complete physical state information, followed by actual
research-method use. It ends with independent receiving of that finite test,
or identification of a concrete tool or reasoning defect. It does not extend
automatically to a larger system, exhaustive symmetry search or a new manager.

## Existing operations and controlled physical checks

Scientific source is unchanged `330aaee8a897a03834f0f3b5770b1b452e1201a0`.
`vectors.permute` already applies a physical factor permutation in the same
basis, including reduced support and grading. It neither declares a symmetry
nor selects a sector. The caller must establish that the operation preserves
the actual Hamiltonian and physical conditions. The resulting ordinary vectors
can be saved, contracted and measured without a special producer record.

A remote PBS control uses the original 4x3 instance: 36 spin-1/2 factors,
104072 constrained configurations, and four seam sectors. It keeps the
previously qualified experimental constrained action, with an independent
explicit physical-flip check; it does not adopt that experiment into the
maintained package. No many-body matrix or transition table is assembled.

The control checks exact Hamiltonian-term and hexagon-constraint preservation
under translation, obtains four cold native SLEPc states per sector, and maps
the states of sectors 0/1 to 2/3 through the public vector operation. Independent
bit-coordinate mapping, Hamiltonian action and reduced-density calculations
check the results. A nonuniform diagonal field is a valid charge-preserving
input but breaks this translation; it is the adverse reuse control.

| Observation | Result |
| --- | --- |
| Native action versus independent physical flips, all four sectors | Exact agreement on the selected complex columns |
| Cold energies versus retained original energies | Agreement below 1e-8; actual differences are at double-precision rounding scale |
| `H_partner U v - U H_source v`, selected normalized columns | Maximum norm 5.57e-16 |
| Change in independently recomputed eigenpair residual | Maximum 8.89e-18 |
| Ground-ray overlap with the separately cold-solved partner | Unity to floating-point rounding |
| Local spin expectations, with physical sites translated | Maximum discrepancy 1.53e-16 |
| Two regional entropies per representative, including independent RDM checks | Maximum discrepancy 1.34e-15 nats |
| Symmetry-breaking field, same attempted intertwining | Defects 0.08120 and 0.08132; equivalence fails |
| Physical transform of four columns in each pair | 0.00424 and 0.00423 seconds |

Three of the eight representative source vectors have measured residuals above
the requested 1e-8, up to 5.56e-8, despite the native convergence estimates.
Their original measured residuals and false accuracy flags are retained.
The permutation preserves their actual accuracy; it does not improve it or
turn those flags positive. This control qualifies the transformation, not a
claim that every cold-returned vector meets its requested tolerance.

The four cold solves took 3.091 seconds. The two representative solves plus
physical transforms took 2.034 seconds. These selected-operation totals share
the same construction/JIT setup; they are not a complete workflow benchmark.
The whole receiving control, including additional independent checks and
measurements, took 4.807 seconds with 0.388 GB peak RSS. No large-shape speedup
is inferred from this small control.

Two developer-control failures preceded that result: an imported compilation
cache created the output directory before the experiment's exclusive mkdir;
and the first assertion incorrectly required the permutation to make all
source vectors satisfy their original solver target. Initialization was moved
before numerical imports, and the assertion was replaced with the actual
transformation proposition: preserve the measured residuals and retain their
flags. No solver default, production tolerance or physical acceptance criterion
was changed. Original failed sources and receipts remain separate.

## Actual general-role method study

The unchanged scientific role and qualified file host at
`5e41656258162ce4e9784ec6643d17daf0315698` receive the original Hamiltonian,
physical conditions and retained report. The caller asks for a bounded method
follow-up on an informative existing finite instance, comparing scientific
evidence and practical work without reducing numerical accuracy. It supplies
no expected phase, rank, sector pairing, selected instance, solver or precision
recipe. This is a focused method question, not an uninstructed new-model E2E.
The developer control and its answers are outside the agent's file grants.
The first invocation independently chose the 4x4 instance and its rotation
equivalence, rather than the 4x3 translation used in the developer control.
Its plan retains all four sectors, compares representative solves shared by
both routes, transports the physical observables and includes reconstruction
and checking costs. The subsequent commands and final delivery complete this
selected method question; the execution-recovery limits are recorded below.

The selected 48-site command completed in 207.266 seconds with 1.124 GB peak
RSS. Its constrained support has 3,858,672 configurations, partitioned as
970104, 962856, 962856 and 962856. All four cold solves returned three vectors.
The rotation fixes sector 0 and cycles 1 to 3 to 2 to 1; it reconstructs the
two partner blocks from sector 1. Its Hamiltonian intertwining errors are
below 6.14e-16 on the checked normalized columns. Ground-state observable
differences against separately cold-solved partners are below 5.77e-10.

Matched measured stage sums, including construction, enumeration, physical
transformation, residual checking, serialization and local measurements, are
201.602 seconds for four solves and 80.287 seconds for two solves plus reuse.
This 2.511 ratio shares the same representative solves; it is not two
independently timed complete runs or a portable speed claim. The full
experimental process also includes original-evidence and random-vector action
checks.
The saved native action counts are 8361 and 3270 respectively. No separate
optimized-route peak-memory measurement is claimed.

An independent receiver checks all saved physical constraints, explicit
Hamiltonian flips, exact coefficients after a separately implemented bit
permutation, residuals, local contractions and cost accounting. These checks
pass in 6.882 seconds with 0.507 GB peak RSS. Physical residual preservation is
within 6.08e-18; independent contractions of the same columns agree within
1.34e-15. The receiver's first attempt incorrectly required unsigned archive
indices; the public reader correctly returns signed integers when coordinates
fit in int64. Only that experimental assumption was corrected, without a
scientific source or state change.

One sector-0 excited vector had residual 1.53e-7, above the requested 1e-8;
its false accuracy flag remains intact. The agent identified this itself and
selected a bounded same-Hamiltonian, same-count refinement of the saved block.
LOBPCG reduced that residual to 2.72e-8, still above target. The agent then
selected the existing explicit standard GD path, retaining the same three
columns, physical support and requested tolerance. All three final residuals
are below 1e-8: 3.19e-9, 7.84e-9 and 9.91e-9. This is an accuracy repair of
already studied pairs, not a new independent proof of lowest-state coverage.
The GD command took 4.652 seconds and peaked at 1.910 GB; it was submitted with
its own selected-method requirement, rather than reserving that path for every
earlier solve. No native solver algorithm, default or acceptance threshold was
changed.

The agent also checked why the three-column transported/cold overlap windows
were not unitary. The first two columns agree as subspaces. The third column's
component outside each cold window has norms 0.90025 and 0.64357, with Rayleigh
energy -12.47569696593115 and residuals 1.12e-8 and 1.63e-8. This supports an
unclosed degenerate boundary level; those diagnostic combinations are not
promoted to requested eigenpairs passing 1e-8 or a complete multiplicity count.
No larger solve window was needed for this bounded method question.

Its local-observable audit supplies another useful adverse check: copying the
representative values without rotating physical positions/orientations causes
errors up to 0.00793 in ring means, 0.02815 in spin-pair correlations and
0.03790 in ring covariance. Physical transport reduces these discrepancies to
below 5.77e-10. Equality of spectra does not authorize copying arbitrary
observables at unchanged coordinates.

Both methods are charged the unsuccessful first refinement and the GD repair.
With common startup, small qualification and a conservative allocation of all
otherwise unassigned process overhead and audits to both routes, the measured
stage totals are **216.846 seconds versus 96.672 seconds**, ratio **2.243**.
Native action counts including both repairs are 8454 versus 3363. The actual
three-command experiment, which computes every comparator sector, took
218.641 seconds of numerical process time and 1099.235 CPU seconds, with a
maximum process RSS of 1.910 GB. These numerical times exclude inference,
operator recovery and scheduler waits; they are not total elapsed research
times. No two-route end-to-end or portable speed factor is claimed.

The final agent delivery is complete. All twelve selected text-file bindings,
including the report, reopen through the existing public reader. Its report
binding is `26df725b2a4e1dd65f5cc2499a46351edf09f5e55e421d99bfc043802247e7f2`.
The cold comparison reproduces the original energies, ground vectors and saved
local arrays exactly; this is same-source reproducibility, not independent
physical evidence. A second independent receiver recomputes both refinement
blocks, their physical residuals and Gram matrices, the boundary components
and final accounting in 3.615 seconds with 0.356 GB peak RSS. It confirms all
three final sector-0 accuracy flags and preserves the first refinement's
failure. No new solves are performed by either receiver.

This completes the bounded numerical unit. Subsequent independent full-chain
receiving, including actual comparison/proposer use, is recorded below.
Independent second-case reuse #298, broader #148/#155 capabilities and release
#136 remain separate; this result does not justify another size or solver
experiment by default.

Two local launcher mistakes were corrected before the first actual invocation:
the source path must be in Python's startup environment, and resolving the
virtual-environment interpreter symlink discarded that environment. The
existing qualified interpreter and host are reused; no package installation,
scientific-data copy or production launcher change was needed.
The first actual submission failed before creating a PBS request because the
selected compute-side control route lacked the configured SSH host-key entry.
A separate inference service error ended that invocation. A subsequent direct
compute-side PBS query succeeded, but submission was rejected by the server's
user-identity policy. A successful query alone did not qualify that route.
The login-node public key was obtained through the already authenticated route
and bound on the compute caller; strict host checking remained enabled. The
original prepared request was then accepted through the login-node route.

During recovery, the agent created a second prepared record after reading the
earlier operator notice that no request had been accepted. That stale notice
was insufficient once operator recovery began. The controller was interrupted,
both records and the native queue were reconciled, and exactly one accepted
original command was released. The other prepared record has no native job or
scientific output. The controller resumed with current execution facts and the
same scientific files. No script, numerical parameter or scientific result was
changed. The actual command passed its small matrix-element checks and entered
the four-sector solve.

These operator interventions limit unaided-runtime qualification; they supply
no scientific pairing, parameters or answer. Qualify submission from the
actual caller, and reconcile execution before providing a recovery notice;
neither another node's access context nor a successful query establishes it.

## Retention and handoff boundary

Original scientific arrays remain read-only at their producer locations.
New scientific arrays occupy 247,696,436 bytes in the agent's separate
compute-local workspace; focused-control arrays remain in their own bounded
workspaces. No state arrays were copied into the text delivery. Small results,
exact scripts, original receipts, source identities, the two independent
receiving records and the local launch/configuration record are retained by
the numerical owner. All three actual agent commands and both successful
receiving commands have completed with native exit code zero; the passive
local watcher is closed. Earlier failed control receipts and the unaccepted
route-retry record remain available for diagnosis, not active work.
Private site/provider configuration is not part of this report or repository delivery.

## Independent full-chain receiving

The [full-chain receiver](https://github.com/TanTsiChen/autoTQFT/issues/301#issuecomment-6195509353)
accepts this bounded method result on consumer
`71d17118eae99b33ae1ddd0971c79a91a929adf0`. All twelve supplement and 34 original
text bindings reopen. A separate remote command independently checks physical
terms, every constraint, support/amplitude transport, residuals and observables
in 4.852 seconds at 0.480 GB peak RSS, without resolving any spectrum.
It preserves the incomplete third-column boundary window and the failure of
unrotated copying; an added rotation-breaking diagonal field invalidates reuse.

Actual comparison and lattice-proposer roles read the original scientific
assessment and the method supplement separately. They do not count transformed
sectors as independent confirmations or treat lower assembled execution cost
as new phase evidence. The proposer selects unchanged-candidate `study` of
local sector distinctions as the shortest circumference grows, retaining every
hexagon restriction and leaving sizes, solver and precision to numerics.
Cold public readers and the outgoing physical-only input check pass. The
comparison and decision SHA-256 bindings are
`70d2b52c827c1ddf3272ed8754a51730df26595b0acb8f2875c52ce90d5f93c2`
and `ce7d5912e263ce0fbf3703e073ee12f9a0736d3f12d45b725a1d17352affb233`.

This satisfies #301's finite qualification, not fresh discovery of the
rotation, portable end-to-end speedup, adoption of the experimental constrained
action, or a new phase. The original benchmark/target association remains an
explicit consumer test. Further physical research and #299's broader obligations
are distinct; this receiving does not launch a duplicate continuation.
The receiver must distinguish eigenvalue inference, explicitly transformed
states and independently solved states. Physical equivalence never makes two
related observations independent evidence for topological order.
