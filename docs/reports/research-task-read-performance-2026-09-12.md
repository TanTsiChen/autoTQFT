# Complete research input read cost

Profiling an actual completed lattice proposer input exposes repeated work in
`lattice_task.read_task`: each filename is compared with a newly case-folded set
of all earlier names. The 1,987-file task produces 1,977,065 `casefold` calls.
Commit `9acf43cd` retains one set during that read and performs 1,987 calls.
It changes no input order, file binding, decoding rule, role boundary or error
condition, and adds no cache across calls. Every original file is still read
and verified on every invocation.

The comparison uses the same completed research input, containing 148,349,189
bytes, on frozen sources `1e89973a` and `9acf43cd`. Each version warms a complete
read before measurement. Seven unprofiled runs per version alternate execution
order; the separate profiled pair is excluded from the timing comparison.

| Measurement | Before | After |
| --- | ---: | ---: |
| Median complete task read | 0.246133 s | 0.118994 s |
| Profiled filename case-fold calls | 1,977,065 | 1,987 |
| Returned files | 1,987 | 1,987 |
| Returned original bytes | 148,349,189 | 148,349,189 |

All returned file bindings, manifest bytes and their order agree. Eight invalid
input controls also retain the exact exception type and message: duplicate
names, case collisions, changed bytes, missing files, symlinks, the wrong role,
unknown kinds and non-UTF-8 text. The original manifest hash is
`b85e5bdaee27350e70aa67266ef061f8e08991430e7b4ecbc560064ec011645b`.
Work key `lattice-task-read-wr0mamwv` retains the original input reference,
both frozen sources, measurement programs and every measured row.

This is a reduction in task-reading cost, not a measured change in model latency,
research yield or complete episode time. The fixed-goal comparison episodes
keep their original `3944228c` source and exposure histories; this optimization
does not retrospectively change their costs.

Frozen `9acf43cd`, including the received numerical memory improvements, passes
the TypeScript build, all 55 DSH tests, all 147 affected Python controls and
ordinary G0/G1. Stage times are 1.030, 72.640, 64.735 and 292.994 seconds;
complete qualification takes 431.399 seconds. The passive observer records
the terminal result independently. These checks qualify the shared reader and
assembled runtime, not the mathematics in the retained research archive.
