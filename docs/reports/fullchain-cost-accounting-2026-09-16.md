# Complete recorded validation CPU

The PR #41 review found that Python validation work disappeared from method
cost summaries when no native child ran. Original request and worker records
were accurate; scientific results and runtime success were unaffected.

New DSH terminal records include optional `validation_cpu_seconds`, summing
the existing per-request parent-plus-child totals once. Historical records need
no migration. The yield report derives the same quantity from their original
requests, and method allocation uses parent-plus-child worker costs for its
equal-yield tie-break. Repeated attempts are all charged once even when candidate
rows repeat. Legacy child-only `verifier_cpu_*` fields remain separately readable.
This is validation-path CPU, not isolated verifier or model-inference cost.

Eight focused Python tests pass, including Python-only cost reversing a wrong
allocation decision, mixed parent/child costs, repeated attempts, denials and
historical manifests without the new total. Two actual-host scripted-model
controls pass in 6.42 seconds after TypeScript compilation; a Python-backed A1
validation produces a positive total equal to the sum of its requests.

Read-only receiving of the original PR #41 category run reports **28.027 CPU
seconds**, replacing the erroneous cost view of zero child CPU. The new frozen
research category run similarly reports **26.928 seconds**, including 0.136
parent seconds. Their original manifests and ledgers remain unchanged. These
are accounting checks, not a measured research-efficiency improvement.

Work `lattice-followthrough-zpi_lm28` retains focused logs and original-record
comparisons. An initial build command used the repository root instead of the
DSH workspace; the corrected workspace build and tests pass. The ongoing real
scientific allocation keeps its unchanged producing source.
