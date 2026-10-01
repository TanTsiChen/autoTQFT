# Memory estimates and persistent numerical waiting

## Scientific and implementation boundary

Memory estimates coordinate concurrent work. C must remain a small execution
tool: retain requests, account for explicit threads and reasonable memory
requirements, execute, observe and control. It does not choose physical accuracy,
reject a phase, enforce estimated walltime or introduce a second research policy.
An estimate above an instantaneous observation is not proof of physical
infeasibility. A feasible necessary calculation obstructed by an erroneous
estimate needs correction, not merely an instruction to abandon it.

This increment receives no new solver or scheduling mechanism. It corrects
contradictory instructions at the existing prepared-job boundary: preserving
scientific requests and collecting evidence must not mean waiting indefinitely
for every submitted attempt. The role, periodic follow-up, control help and
analysis error now agree on cost review, useful independent work, justified
waiting and explicit operational deferral. Existing C admission checks and
fixed dispatched reservations remain unchanged.

## Actual large retained-state evidence

The original finite complex-fermion bond-512 energy-variance measurement waited
for hours with no pool reservations. Its requested 32 GB exceeded observed
headroom, but an independently selected identical calculation completed on the
same host with normal pressure and no increase in swap. Receiving PR #109
corrected the old dense estimate; its charge-aware estimate is 36.075 GB for
this retained frame. All quantities below use decimal GB.

| Execution | Requirement | Sampled process-tree peak | Time |
| --- | ---: | ---: | ---: |
| Independent original-request probe | operator-selected diagnostic | 19.236 GB | 229.92 s |
| Original unchanged C request after ordinary admission | 32 GB | 21.451 GB | 221.49 s |
| Agent-selected second retained state, same native operation | 27 GB | 21.511 GB | 217.80 s |

The first two return the same variance `0.030256291233151874`. The second
state returns `0.030103651912796354`. These assess finite variational states;
they do not establish ground-state ordering, convergence or a phase. Sampling
does not prove a universal peak bound. The agent selected the later 27 GB
requirement using the earlier complete same-operation peak with spare capacity,
without changing state precision or the contraction. The original research
subsequently collected all jobs and returned; scientific acceptance remains
separate. This demonstrates that existing estimate revision and execution
interfaces can support the needed work.

Native source review covered TeNPy's sequential double-MPO contractions and
both Python and Cython packing paths. A candidate reduction based only on
old/new tensor lifetimes would bring this estimate closer to the larger run,
but undercounts an already measured bond-256 control. It is **not adopted**.
Allocator, packing and block overhead cannot be removed solely to fit an
available-memory observation. Further estimator changes need representative
native evidence, not a benchmark on every production size.

## Focused qualification

The new actual Worker/C control follows a complete sequence:

1. Solve and retain an ED frame.
2. Correct a prepared measurement's requirement and execute the same frozen
   request; collection preserves its original science.
3. Stop a different unstarted measurement with its reviewed reason, collect
   its operational nonresult, and finish and reopen the study with the missing
   evidence intact.
4. Create a later study using the original frame and compute that measurement
   without repeating ED or reusing the earlier nonresult as scientific output.

All **286** affected Python tests pass, partitioned into **105** job tests and
**181** execution, partial-study and numerical-program controls after the final
correction. **19** selected DSH composition controls pass, including actual
transient waiting, startup/periodic review, inference failure, recovery and collection;
29 unrelated controls were not selected. TypeScript compilation, lifecycle
inventory, privacy self-test and diff checks pass. The new dynamic control
does not independently qualify autonomous agent judgment.

The actual generic-role agent control at `ed168cb3` completes in 241.84 s.
It receives only an anonymous Hamiltonian, an existing complete small ED
calculation, a pending entropy measurement and a general evidence-assessment
question. No model name, target phase, preferred action or expected answer is
supplied. The control deliberately restricts its separate pool to 64 MiB after
the original solve has completed, with no running jobs or competing
reservations. This is an explicit adverse allocation control, not a production
default or a test that larger physical host capacity should be ignored.

The agent inspects the request, estimates and current capacity, distinguishes
pool authorization from host headroom, and makes an explicit deferral after
two reviews. It does not invent a smaller requirement, endlessly lengthen
polling or equate the absent entropy with negative physical evidence. Its
scientific screening uses the supplied Hamiltonian's exactly factorized local
degeneracy; analytic deductions and computed observations stay distinct.
The request, original states, missing measurement and continuation remain
retained. The completed study reopens through the public reader.

This run exposes two interface defects. First, restored `inspect` omitted the
completed solve's measured peak and elapsed time even though its original C
result retained them. The same inspection now reads that small bound result
record, including allocation and sampling limitations, without loading state
arrays or reconnecting a retired producer. Missing observations stay unknown.
The original control's 155,205,632-byte sampled peak is now readable, while
the unstarted measurement has no invented zero-cost observation. The same
reader also recovers the original large measurement's 27 GB allocation and
21.511 GB sampled peak, without rereading its MPS. Actual dense, matrix-free
and native-MPS export/retirement/continuation controls cover
this path, and corruption after restoration is still rejected.

Second, the agent's justified `stop` with `review_notes` was refused, requiring
a second call without the notes. The existing notes field now accepts reasons
for stops and cancellations too; only `review` schedules another inspection.
This removes an unnecessary two-call sequence without adding a control action.
Four focused whole-path tests and an independent read of the original agent
artifacts pass. Regression testing caught an unnecessary cost-record read on
repeated collection acknowledgements. Cost reading now belongs only to
`inspect`; acknowledgements reuse accepted metadata. All **105** job tests
pass after this correction, including the previously failing ED/native-MPS
source checks and archived producer retirement. The actual archived-job DSH
consumer also passes again. TypeScript, lifecycle and diff checks pass.

Issue #110 remains a scoped receiving/publication item. This increment supplies
qualified correction, observation and deferral paths; it does not establish
six-model scientific release acceptance or guarantee that estimates never need
review. A deferral path is not a substitute for correcting an estimate that
obstructs feasible, scientifically necessary work.

## Retention and continuation

Original benchmark states, C outputs and research checkpoints retain their
existing owners; no large state copy or recomputation was needed for this
review. Native forecast probes, test logs and the agent-control preparation are
local work-unit evidence. Ordinary test temporary roots are cleaned by their
existing fixtures. Continue numerical correctness, physical measurements and
whole-path performance work independently of longer research runs; do not
grow a resource-management subsystem to resolve this incident.
