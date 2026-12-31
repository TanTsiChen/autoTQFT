# Scientific environments

[Documentation](../README.md) / [Operation index](../INSTALL_AND_OPERATE.md#operation-index)

Set up Julia for exact verification or the numerical libraries for larger ED and DMRG calculations. Select the environment required by the calculation.

| Environment | Topics |
| --- | --- |
| **[Exact calculations](#theory-environment-setup)** | Julia installation, packages and checks |
| <a id="numerical-environment-setup"></a><a id="reuse-and-binary-installation-before-compilation"></a><a id="native-runtime-qualification"></a>**[Numerical calculations](environments/numerics.md)** | Solver libraries, native binaries and runtime checks |
| <a id="environment-profiles"></a><a id="dependencies-for-exact-calculations"></a>**[Environment profiles](environments/profiles.md)** | Profiles and dependencies for exact calculations |

## Theory environment setup

Start with the [core environment](../INSTALL_AND_OPERATE.md#first-installation). Set `JULIA_DEPOT_PATH` to a single
absolute directory outside the checkout. A path containing multiple
depots fails the theory check even when Julia itself starts. Install the
Julia project and the pinned Python dependencies for SAT evidence.
Install them in the environment of the selected interpreter. The verifier
replaces `PYTHONPATH` in the child process with the frozen scientific
source, so an extra dependency visible only through the parent's
`PYTHONPATH` will be missing.

```sh
mkdir -p "$JULIA_DEPOT_PATH" "$AUTOTQFT_WORK/sysimages"
"$JULIA_BIN" --project="$JULIA_VERIFY_PROJECT" \
  -e 'using Pkg; Pkg.instantiate()'
"$AUTOTQFT_PYTHON" -m pip install -r requirements-sat-evidence.txt
"$AUTOTQFT_PYTHON" -B scripts/check_environment.py theory
```

After `ENVIRONMENT THEORY: PASS`, try the
[category example](../INSTALL_AND_OPERATE.md#verify-a-category-and-interpret-its-braiding).
The calculation runs independently of the optional ED and DMRG environments.

For remote execution, stage the required source and original mathematical
inputs and select this environment in the ordinary
[PBS command](../../prototype/autotqft/execution/PBS.md). Supply Julia settings and
thread counts per job. Qualify the actual compute-side complete N/F and N/F/R
paths, counterexamples, unavailable-runtime behavior and retained-proof reads
for the intended mathematical scope. A scalar control alone does not qualify
multiplicity data; missing runtime support is an operational nonresult.
Theory instructions and receiving evidence remain separate from numerical
runtime/BLAS qualification. Keep concrete deployment settings private.
Reuse the qualified runtime for routine jobs. Repeat the affected environment
controls when setup changes or execution evidence contradicts that qualification,
not for every submission. Each new mathematical claim still requires its own
scientific verification.

The following is theory's execution policy, not a rule that the common PBS
adapter applies to numerical or full-chain tasks. All callers use the same
[submission and job-control boundary](../../prototype/autotqft/execution/PBS.md);
policy and private site settings determine requests without being embedded in
the verifier, completion methods or a theory-specific submitter. Use the same
operator-owned cluster configuration as numerical and full-chain callers;
full-chain maintains that common authority and the shared policy/application
boundary. A distinct theory runtime does not require a copy of cluster settings.

Classify resources per scientific command. Complete supplied-data verification
has fixed coordinate and predicate domains; estimate work and memory using
fusion/path block sizes, coefficient field degree and bit sizes, live workspace,
parallel-child replication and comparable complete-path measurements. Allow
several such jobs on one theory host when aggregate requests fit with headroom.
Finite work is not constant-cost arithmetic or a universally tight peak estimate.
Exact input encoding/root isolation needs its own measured requirement, not an
assumption that it costs the same as verification. Imperfect estimates require
reasonable headroom and observation, not blanket whole-host reservations.

Use command-specific CPU and memory requirements for ordinary shared-host
admission, including numerical and full-chain work. An uncertain theory memory
estimate does not justify reserving the entire host. Estimate the actual next
operation with reasonable headroom, observe its growth and reconsider work at
meaningful checkpoints. A concrete need for isolation must be explicit; a
theory/module label does not establish it. Configure the available destinations
and their existing queue/server routes, separately from login hosts. The common
executor selects each new command using current compute-local observations and
native allocation facts, without per-job owner approval.
A login route alone does not authorize computation. If the operator explicitly
permits a host to serve both purposes, its destination can set
`allow_login_compute: true` in a shared-only profile with positive CPU and memory
headroom. Keep prohibited hosts outside the destination allowlist. See the
[PBS host and headroom contract](../../prototype/autotqft/execution/PBS.md#shared-host-observations-and-access)
for observation, startup and concurrency limits.
The common submission owner excludes a destination from new shared placement
when a copied profile or destination minimum would inflate its KiB-rounded memory
allocation. Other qualified authorized destinations remain usable; the refused
candidate has a configuration diagnostic, separate from capacity contention.
Remove that arbitrary minimum from the operator configuration; do not lower the
scientific estimate. Earlier accepted originals keep their requests and IDs and
remain readable/reusable. This rule applies to direct, hosted and all three
scientific callers; local configuration describes the available site and grants.
Qualify the required isolation outcome rather than one PBS placement flag.
An ordinary reservation
of the host's complete schedulable resources, including a shared consumable
resource that covers all of its CPU pools, can prevent another admitted task
from starting. Native exclusive placement is an alternative when supported,
not a mathematical prerequisite. Check the site's actual resource accounting
and test that a harmless competing command waits and starts after release.
All our theory and numerical submissions must respect the same accounting;
this does not control processes launched outside PBS. Use schedulable capacity
with system headroom, not physical nameplate memory. Record the reservation
allowance separately from predicted demand, observed use and actual thread
selection; reserving capacity does not require consuming it. Keep site values
and pool selections in private deployment instructions, not the verifier.
Do not request this whole-host allowance for every exact verification by default.
The [theory-site control](../reports/theory-cluster-receiving-2026-10-11.md#ordinary-whole-resource-reservation--2026-10-14)
qualifies this ordinary reservation across both existing CPU pools. It does
not establish an OS memory cap: record observed cgroup/address-space limits
and any untested scheduler over-limit behavior separately from admission.
Do not replace an unnecessary placement-flag dependency with a blanket wait
for new site administration before bounded scientific controls can proceed.
The [bounded complete native control](../reports/theory-cluster-receiving-2026-10-11.md#bounded-native-progress-and-memory-qualification--2026-10-14)
also qualifies actual current-source verification, internal progress,
process-tree RSS observations and cold proof reading under that allocation.
Reuse these deployment controls unless the relevant setup changes. A new
command still needs its own workload/occupancy assessment; a small successful
proof is not a general memory estimate or a requirement to rerun a pilot for
every larger input. Runtime thread capacity is not phase concurrency: the
qualified arithmetic may require a serial phase, as its progress records show.

Qualify the common profile's compute observation routes and service exclusions
before new submissions; see the [placement configuration](../../prototype/autotqft/execution/PBS.md#private-site-configuration).
Each new task scans its eligible nodes. A missing observer refuses new placement
while original-job reads remain available. Roll out the repaired short-lived
controller to each actual caller without rewriting its frozen science or jobs.

When handing an existing theory campaign a remote execution option, provide the
private profile/environment locator, the received command adapter, and the
specific access and resource authority to that caller. Documentation elsewhere
in the repository does not establish that the running agent received it. Keep
the short-lived submission controller's source separate from the frozen
scientific source; selecting a repaired PBS adapter must not silently change
the verifier or inherit a numerical environment. Confirm the actual caller can
read its permitted configuration and inspect the assigned destination, without
launching science or repeating completed mathematical qualification merely to
acknowledge access. Ordinary authorized SSH/PBS callers do not depend on the
separate confined research-host adapter's remote exposure. Conversely, neither
a readable profile nor a free scheduler listing proves heavy-job placement,
physical occupancy or effective memory limits. Keep any unresolved resource
decision specific to the affected command, not a blanket pause on research.
