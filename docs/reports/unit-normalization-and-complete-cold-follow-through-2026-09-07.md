# Unit normalization, completed-result reads and the complete cold consumer

This dated increment follows the
[time-first review](time-first-whole-repository-performance-review-2026-09-07.md)
and [fixed-source/proposal cut](fixed-source-completion-and-proposal-contraction-2026-09-07.md).
Local work key: `cold-unit-8traid`. Base commit `0d5891c5` plus the recorded
working-tree changes, not that commit alone, identifies the candidates.
The `source`, `r4-source` and `final-source` snapshots preserve the initial
cold consumer, first normalization candidate and qualified correction.
All 622 current executable sources match `negative-final-source` at final
review. It differs from the G0/G1-qualified `final-source` only by 26 added
lines in the C4 test: additional negative-route controls, not production code.
No subagent, remote publication, authentication change, protected-worktree
merge or completed-database rewrite occurred.

## Exact R4 change and its proof boundary

The same default-gauge QQ localized ideal has 5,458 generators in 122 ambient
variables. The opt-in `binomial_unit_content_scalar_dedup@v1` normalization
is implemented in existing `Solve.jl`/`Toric.jl`; `Witness.jl` reconstructs it
independently from its full rebuilt presentation. It is not the default solver.

For a relation `a*m+b*n` in the complete ideal `I`, nonzero rational `a,b`
and a unit monomial `m` imply that `n` and each of its factors are units in
`QQ[x]/I`. Inference starts at the empty monomial, not at an assumed nonzero
coordinate, and reaches a finite fixed point. The inverse equations have
already been adjoined; inferred units are never inserted into the earlier
M1/presolve assumptions.

If a generator is `p=u*q`, with `u` proved invertible modulo `I`, then `q`
belongs to `I`. Replacing every such generator gives `I=J`: `I` is contained
in `J` by multiplication, and `J` is contained in `I` by the proved units.
Thus the ideal, including nilpotents and scheme multiplicity, is preserved.
This is stronger than point-set equivalence and does not justify adding branch
`vdim` values. No new inverse coordinate, radical or omitted equation is used.

| Full presentation | Generators | Terms | Maximum degree | Ambient variables |
| --- | ---: | ---: | ---: | ---: |
| Existing M1 normalization | 5,458 | 25,221 | 81 | 122 |
| Binomial-unit normalization | 5,427 | 25,154 | 78 | 122 |

Independent Python/Fraction replay checks every input, 18 unit implications,
31 inferred coordinate units and all 1,470 divisions. Omitted-unit and
omitted-generator mutations are rejected. The recorded replay takes 3.605
monotonic seconds. Julia producer and independent Witness normalization agree
on the complete fixed system. Full C4 regression passes, including positive
completeness reconstruction from N and trace, exact bidirectional ideal
membership controls, cyclic implications without a unit seed, zero components,
and a four-dimensional quotient retaining nilpotent multiplicity. The final
expanded C4 control also independently replays a complete negative witness
using the opt-in normalization and checks the unit-ideal case. It passes in
66.74 reported seconds, RSS 2,048,147,456 bytes, zero swaps. The first expanded
test copied a handoff after certification had consumed it; its failure remains
in `negative-controls.log`. The corrected test copies before consumption. No
production implementation changed for this test correction.

The initial preparation did not reach Singular: at the 90-second preparation
bound its stack was compiling Set membership for a term-count-dependent Tuple
key in Witness. Replacing that private key with a complete delimited exact
string removes this unnecessary type-specialization cost. It is not a digest
or a shared proposer implementation. Scalar-equality classes and persisted
polynomial bytes remain unchanged. The corrected full C4 test passes with
2,112,159,744-byte RSS and zero swaps; a large-key regression covers the shape.

### Timing qualification, not a premature solver winner

The first post-fix timing pair is **not a matched performance comparison**.
Its external launcher mixed a Julia wall-clock start marker with Python
wall-clock polling; observed monotonic totals of 269.024 and 45.369 seconds
conflict with the purported 300-second basis limits and much larger wall-clock
file intervals. The cause of the clock discrepancy is not established.
These records remain under `r4-02`; their algebra checks remain valid, but
their cost labels cannot decide an algorithm winner.

The corrected `r4-03` pair uses only the parent's monotonic clock, starting
when the basis-start marker is first observed. The polling interval is two
seconds; marker-observation latency is excluded from that 300-second budget.
It retains the 90-second preparation
bound, and records preparation separately. Both methods run serially with
native internal protocol, the same source/input and no partial-state reuse.
The approximately 32-GB design budget is not an automatic RSS stop. The pair
has finished:

| Method | Preparation seconds | Basis plus cleanup seconds | Whole monotonic seconds | Sampled group RSS bytes |
| --- | ---: | ---: | ---: | ---: |
| Original complete ideal | 18.200 | 301.270 | 319.470 | 2,733,670,400 |
| Unit-normalized complete ideal | 18.186 | 301.497 | 319.683 | 2,346,336,256 |

Both reach the 300-second basis limit without a returned basis. All input and
normalization documents are exactly equal to the prior preparation/replay
pair. The reduction is correct, but no solver-time winner, generic R4 solution,
gauge-cover closure or enumeration follows. The default is unchanged. Both
workers are terminal; their tmux session is closed and evidence is retained.
Stronger exact elimination/decomposition, not a longer repeat, is the next
mathematical question.

## Completed evidence versus current execution

The outer bounded-cohort reader no longer compares an archived implementation
record with today's source files. It still checks canonical unique recorded
paths, schema and body IDs, the exact result/freeze implementation join, the
frozen cohort, every ordered attempt/archive/proposal/receipt join and Python
identity evidence. Fresh immediate execution still requires the complete
current implementation binding. This does not extend resume or claim fresh
algebraic verification, provenance authenticity or a signature.

Actual `before-real` and `after-real` results from `r4-cohort-aRTbJs` both
reopen under the new owner: 18 complete identity occurrences, all 534 files
unchanged and zero process launches. The frozen combined historical-read
command takes 6.055 monotonic seconds. Rank3/rank4 projection and adversarial
controls pass in 27.888 seconds. A fresh real low-rank execution and deep reopen
take 84.786 seconds and reproduce the entire retained scientific comparison:
three rings, five complete F candidates, nine complete R candidates and nine
identity occurrences. Old schemas and completed JSON are not reminted.

Frozen G0/G1 passes in 423.006 monotonic seconds, with 3,335,651,328-byte RSS
and zero swaps. Raw `/usr/bin/time` wall readings are retained but visibly
inconsistent with monotonic/CPU durations in this session; they are not used
to assert a speedup or recover historical cost targets. This gate ran alongside
two independent scientific tasks and is not a standalone benchmark.

The six changed existing sources add 229 lines: implementation/replay and
focused controls. There are no new executable sources, schemas, wrappers or
frameworks. Current inventory is 622 sources / 260,645 lines, including
66 live-core / 18,209 and 556 claim-scoped / 242,436. The 300-source /
120,000-line ceilings remain unmet. This correction supports future physical
retirement but does not itself count as repository contraction or a completed
Python/native architecture migration.

## Complete Z14 cold consumer

The second fresh output root, `cold-02`, uses the initial immutable snapshot.
The first attempt completed only a control before its external cost writer
rejected a floating-point value in exact JSON; that failure is retained.
Elapsed costs now use decimal strings. No mathematical source was hot-patched.

The public artifact/progress/failing-observer controls pass in 86.829 seconds;
the orbit controls pass in 12.916 seconds. Fixed-branch completion freshly
derives and strictly writes both source inputs in 245.800 seconds. Chosen
`root-1` exactly matches the b coordinates of the prior complete deterministic
sign-1 input. That reference is used only for the final differential, not to
seed completion. The category has rank 15 and is separate from generic R4.

Complete construction is running, followed by the ordinary complete matrix
verifier and scoped Corollary-5 source identity. Existing writers and the
previously qualified full source/construction/positive-verifier/identity join
are reused. The final comparison includes every N/F/R coordinate (R is empty
for this fusion-only profile), not selected rows or a seed score. No prior
F, verifier result or partial exact state skips a stage. Construction,
verification and orbit have 7,200/6,000/1,200-second monotonic command budgets;
memory is reviewed against approximately 32 GB including children and aggregate
host headroom. These are new experiment budgets, not changes to old results.

The source-completion cost remains separate when comparing the three common
cold downstream stages with the old 10,274.657-second chain. A complete new
chain, end-to-end speedup, novelty, braiding, all-Z14 coverage and general-GL
identity remain unclaimed until their respective endpoints return.

## Next work

Finish the complete cold consumer. The corrected R4 comparison is closed as
unresolved; use the proved unit structure to investigate stronger exact
elimination/decomposition, keeping the default until a complete gain is shown.
Continue the whole
scalar/matrix execution/evidence contraction and solver-dependent serialization
review; these do not wait for generic R4 or Z14 to finish. The next LLM search
question must be outside the closed fixed source branch with a strong matched
deterministic floor. Z5, selected external claims and the protected realization
review remain explicit in the [roadmap](../ROADMAP.md).
