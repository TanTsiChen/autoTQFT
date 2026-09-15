# Numerical review of retained-union comparison and measurement scope

## Received implementation and independent findings

The numerical session independently reproduces
[PR #40's review finding](https://github.com/TanTsiChen/autoTQFT/pull/40#discussion_r4019491449)
against its `bcfff452` worktree, which shares the affected consumer with reviewed
head `0300b993`. A complete `binary-cell` charge partition at shape `[2,1]`
has energies 0, 2, 2, 4, 5 at its lower edge. The old target-aware size consumer
substitutes an anchor sector and loses the q=4 gap of 1. This model is an
interface control, not a topological ground-manifold example.

During the numerical review, the full-chain owner completes `f90a3604`.
The numerical worktree receives that commit with its original ancestry and
[qualification report](sector-union-target-comparison-2026-09-15.md).
The overlapping numerical implementation is retired. The final choices are:

| Question | Retained solution |
| --- | --- |
| Which spectrum does a union size point describe? | The full-chain implementation reads its bound sector union, not an individual anchor run. |
| Does that union address the full physical space? | Compare physical and scoped dimensions. A nonempty charge label alone does not imply restriction: empty or constant charge conditions can still cover the whole space. This corrects an overly restrictive condition in the initial numerical variant. |
| Which sources support comparison? | Cite the original union, whose complete source bindings are checked by the numerical owner. Repeating all those sources in a new flat comparison dependency list adds no assurance. |
| What if q was requested but fewer states were returned? | The numerical follow-up preserves `insufficient_returned_levels` through the existing spectral read view. Target comparison reports `prefix_not_returned`, with no splitting or gap interval. |
| How are finite values checked? | Compare the retained levels with the corresponding prefix of an independent full tensor-sum spectrum, also checking the total returned count. Reuse the full-chain fixed-charge, historical-reference, unretained-q and omitted-sector controls. |

The insufficient-state case is distinct from the original PR finding and from
an unrequested q. Before the follow-up, `spectral_screen` raises a `KeyError`
because such a row has no `lowest_indices_checked` or returned-gap fields.
The correction preserves absent numerical values and unsupported coverage;
it does not compute more states, change an eigensolver or infer that the
physical spectrum has no gap. A qualified low prefix can still be supported
without complete high-energy spectra.

Work key `numerical-sector-comparison-t9blcdy3` retains the original failing
reproduction, the insufficient-state failure, the initial numerical variant,
receiving comparison and qualification logs. Two early launch/setup errors
(missing worktree-local environment and a base interpreter without SciPy)
precede the reproduced defect; the existing qualified numerical runtime is
then used. No environment fallback changes scientific acceptance.

## Qualification and preservation

The received implementation and insufficient-state correction pass 174 affected
Python tests, including numerical/comparison/history consumers, sector unions,
finite-size analysis and the detached C import boundary. The small regression
checks complete, omitted, unretained and insufficient prefixes; proper fixed
charge restrictions; empty/constant charge scope; and historical reuse with a
current plan-name collision. Comparison/history prohibits new Hamiltonian
construction or ED and preserves original numerical bytes. The additional
full-reference assertion passes in three focused controls. Its first version
mistook the union's retained low prefix for a full-spectrum output; the corrected
assertion uses the same denominator and checks the separately retained total
count. This test error did not change production arithmetic. The ordinary
G0/G1 development gate passes on frozen `source-02` in 251.798 seconds.
Executable and role bytes remain equal to that snapshot; subsequent changes
are current documentation and task records. The original failed snapshot and
both qualification logs remain available. No new scientific LLM run or large
ED is required by this consumer repair.

The original numerical ledger prefix is preserved. Seven full-chain event
bodies and the current numerical task are replayed through the canonical
writer, changing only local sequence positions. Completed scientific studies
and the full-chain worktree are unchanged. The received `f90a3604` fix and the
numerical action-convention delivery `bcfff452` retain their separate original
qualification; this receiving unit does not repeat their LLM experiments.

## Scientific planning boundary

The maintained [roadmap](../ROADMAP.md) now distinguishes developer receiving,
the research agent's physical questions and later DMRG integration. The
[measurement design](../design/first-round-numerical-protocol.md#cost-of-topological-measurements)
accounts separately for state preparation, estimator/contraction cost and
observable convergence in ED and MPS representations. Generic microscopic F/R
extraction is outside committed development scope; charge Chern response is
conditional and optional; qualified physical Berry transport remains useful.
TEE, MES and modular measurements retain separate prerequisites and
interpretations. No new solver, controller, mandatory observable bundle or
per-size qualification campaign is introduced.

Numerical-owner receiving and local delivery do not publish PR #40 or imply
that the full-chain owner has received this follow-up. The next shared step
is its review of the combined numerical increment. Further two-dimensional
physics and useful transfer of research experience remain research tasks,
not claims established by this deterministic repair.
