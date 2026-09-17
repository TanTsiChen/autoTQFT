# Retained sector unions in target-aware size comparisons

## Finding and correction

[PR #40 review](https://github.com/TanTsiChen/autoTQFT/pull/40#discussion_r4019491449)
identifies a consumer error on `0300b993`: a size analysis can select
`sector_analyses`, making its plans anchors for retained unions. The target-aware
comparison instead read each anchor's individual spectrum. It also treated
every `sector` field as excluding a full-space claim, even when that field
described an unrestricted union.

The public-interface regression reproduces the error on the ordinary
`binary-cell` model. At shape `[2,1]`, all five charge sectors give a complete
16-state spectrum. The first four energies are 0, 2, 2 and 4; the next is 5.
The retained q=4 exterior gap is therefore 1, with internal splitting 4. The old
comparison reports `global_sector_ordering_unavailable` and loses that union
evidence. This is a finite spectral question, not a fourfold ground-manifold or
topological-order example.

The comparison now resolves each original `source_sector_analyses` binding,
scopes historical references through the existing public reference helper,
and consumes `conserved_sectors.spectral_screen`. The numerical producer and
reader already establish its anchor, physical model and source bindings; the
comparison does not repeat their construction or add a second union verifier.
Its dependencies cite the consumed union, whose original sources remain bound,
instead of an unused anchor's spectrum or state arrays.

Full-space eligibility uses the retained union's physical and scoped
denominators. A union excluding other charge sectors remains restricted; an
empty or constant charge condition need not reduce the physical space. Prefix ordering and
precision still follow the original per-q evidence: a complete high-energy
spectrum is not required for a supported low prefix. Hypothesis output retains
the union scope, denominator and coverage. Unretained q values stay unavailable.
The original nonunion and complete-dense historical paths remain supported.

## Validation

Work key: `sector-union-comparison-s0bx8_vf`. The initial two regression tests
fail on the original consumer: the full union has the wrong availability, and
the restricted-union output lacks its source scope. After the correction:

- complete ordinary charge unions recover the q=4 gap and internal splitting;
- omitting the second size's vacuum sector leaves ordering unresolved;
- a union retaining only q=1 does not invent a q=4 assessment;
- complete momentum unions at fixed charges preserve dimensions 6/16 and 20/64
  and do not become unrestricted statements;
- current size analyses over historical unions and original historical size
  analyses retain the correct sources despite a current plan-name collision;
- a cross-size union substitution is refused by the owning public interface;
- existing qualified-prefix controls permit unresolved high-energy dimensions
  without upgrading an unqualified low prefix;
- numerical/comparison archives reopen, and original numerical bytes agree.

The full affected `study_handoff`, `conserved_sectors` and `finite_size` suites
pass 109 tests. The final scope controls also cover empty/constant charge
conditions, and the public regression checks the internal splitting explicitly.
Setup uses only small standard
double-precision solves; the largest physical test space has dimension 64.
The history/comparison regression forbids Hamiltonian compilation and both
complete and sector ED during reuse. No LLM call or scientific campaign is
needed to qualify this deterministic consumer repair. Original failures and
test logs remain under the work key.

## Ownership and limits

This is a full-chain comparison repair. It changes no numerical solver,
scheduler, lattice contract or category interpretation. The numerical owner's
separate completed `bcfff452` delivery concerns action conventions and research
qualification; it is not silently included in this fix. Concurrent theory
contraction also remains independently owned. New combined receiving is a
separate work unit.

Finite gap evidence, internal splitting, physical ground-state interpretation,
thermodynamic extrapolation and TQFT identification remain distinct. Neither
restoring the missing evidence nor passing these controls admits a phase.
