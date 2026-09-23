# autoTQFT

autoTQFT aims to automate propose-and-verify research for topological phases:
search for and exactly verify categories, propose lattice models for a given
typed TQFT target, and assess their low-energy realization using verifiable
finite-size numerical evidence. Results feed subsequent proposals and tests.
The eventual knowledge base connects theory and numerics to experimental
predictions and evidence, preserving the distinct requirements of real
materials and quantum simulators.

The repository is in rapid scientific development. It is not a production
category database, and no search miss, proposal, partial associator, numerical
fit, or running computation is a released mathematical claim.

## Scientific mainline

The scientific objective spans category search, model proposal, numerical
characterization, and evidence assessment. A suitable verified target can
support a realization study while category development continues. Concrete
realization designs are confirmed incrementally. The integration work connects
verified category inputs, model proposal and staged numerical evidence through
the released human- and AI-readable lattice contract. Known categories can
exercise the full design; new-category discovery is a separate scientific
result. Coupled-wire,
continuum model, and action outputs remain within the broader
[scientific scope](docs/SCIENCE_OVERVIEW.md#from-category-to-realization).
See the [realization design](docs/design/realization-protocol.md).

The [first executable lattice contract](docs/design/lattice-model-v2-release.md)
provides `lattice-model@v2`, mechanical validation, independent and unified
interpretation, reviewed examples and the numerical handoff. It defines the
physical operator; category predictions and study protocols remain separate.
The [category input exporter](docs/design/category-proposal-input.md) supplies
complete retained data and provenance for proposal development through public
theory readers, with physical TQFT interpretation explicitly separate.

The current theory loop is:

```text
method-labelled untrusted proposal
  -> deterministic exact completion to complete N/F or N/F/R
  -> qualified exact verification
  -> exact identity/equivalence and deduplication
  -> retained result and claim-selected evidence
```

The bounded-enumeration/coverage lane and the symmetry/structured-construction
lane are both scientific search coordinates. “Category” names their common
output, not just enumeration. Existing `category_coordinate` artifact tags
retain their historical meaning; no artifact rename is implied. LLM,
deterministic, GAP-backed, literature-informed, and human proposals are
replaceable methods inside those lanes; none is a validity authority.
The development focus is symmetry/structured construction with an LLM category
proposer, including high-rank and multiplicity-bearing categories. Low-rank
examples calibrate the tools, not the discovery objective. The target research
loop accepts complete data, exact formulas/programs and structured ansatze,
with candidate-specific mathematical improvements to completion and verification.
Generated complete matrix intake, selected fusion comparison and explicitly
granted Python/Julia method experiments now use the existing exact owners.
The completed high-multiplicity generated-method study qualifies its named
known-case question, not general research effectiveness, novelty or model
advantage. Broader usefulness and formal consumer acceptance remain open;
constructors and execution controls alone do not imply them.
Only complete verifier-positive categories count as positive scientific
outputs. Proposal/failure records and incomplete attempts remain separately
labelled diagnostic evidence, never category results.

External source assertions also support [targeted exact validation](sources/README.md#targeted-fp-scientific-comparison)
without category enumeration. Such field-level proofs and counterexamples
test the mathematics but do not substitute for complete category data.

The maintained scalar/matrix theory implementation is stage-shaped:

| Stage | Current owner |
| --- | --- |
| proposal | `prototype/autotqft/search/` |
| exact completion | `prototype/autotqft/completion/` |
| exact verification | `prototype/autotqft/verification/` |
| identity/equivalence | `prototype/autotqft/identity/` |
| retained evidence | `prototype/autotqft/evidence/` |
| exact runtime boundary | `prototype/autotqft/backends/` and selected `prototype/jl/` kernels |

The flat `prototype/` tree is not the current production namespace. Its
remaining claim-scoped and historical sources are transitional repository
debt, retained only until whole-consumer source/artifact review either names a
continuing scientific role or permits physical removal. Lifecycle entries in
`scripts/source_lifecycle_inventory.csv` cover every executable source. Its
enforced scientific-package/kernel boundaries and remaining operational gaps
are described in [architecture](docs/ARCHITECTURE.md#3-repository-lifecycle);
classification is not retention or refactor-completion evidence. Scalar and
matrix verification now share execution and receipt reopening. The public
construction-input reader also accepts complete primary scalar/matrix N/F and
N/F/R proofs without inventing identity or physical predictions. Authorized
experimental methods remain untrusted source, without a separate qualification
or hash-lock lifecycle; every generated category requires full verification.
Historical successes and counterexamples are feedback, not method authority. Formal downstream
acceptance remains a separate task. The public
cyclic matrix consumer additionally joins complete supplied sources, N/F and
scoped source identity; this does not provide unrestricted matrix GL identity
or finish physical contraction of the legacy corpus. It replaces the old
Z5-specific fresh verification producer. Fresh C7 pairs retain their original
pair/result/replay evidence through the general executor; finite partition
planning uses the identity-stage graph owner. The obsolete category-v2 archive
protocol remains readable at its qualified producing revision, not through a
second current-main identity or archive implementation.

## Current position

[STATUS.md](STATUS.md) is the audited current state, including the live search
vertical, unresolved scientific claims, and retained long computations.
[docs/ROADMAP.md](docs/ROADMAP.md) alone owns the ordered remaining work and
release nodes. External-database reproduction and long inherited calculations
do not serialize disjoint rapid-search or repository development.
The goal remains whole-repository P1-A/P1-R implementation, qualification,
integration and closeout. A scalar pilot, high-multiplicity case study or local
refactor is an intermediate result, not completion of either whole goal.

The shared symmetry route includes a fixed complete untwisted A4 double
(rank fourteen, maximum multiplicity two), with all exact N/F/R and
group/module/fusion-basis data. It uses the ordinary full verifier and public
category-to-lattice input. Identity remains unresolved, so this known-category
capability is not counted as a distinct discovery or a physical TQFT result.

The [first matrix research release](docs/ROADMAP.md#first-matrix-research-release)
requires usable high-rank/multiplicity-bearing construction and method research,
complete exact verification, scoped identity, actual receiving and whole-repository
P1-A/P1-R closeout. It does not promise arbitrary-rank completion or discovery
on demand. The [earlier scalar qualification](docs/reports/theory-first-developer-release-qualification-2026-09-11.md)
retains its bounded local M3 evidence; it is not qualification of the expanded
matrix release, remote publication, production activation or refactor completion.

The original cold Z14 chain and the selected C2 source now have complete
exact N/F, verification, scoped source-orbit identity and retained evidence;
neither establishes braiding, general-GL equivalence or novelty. The
[complete-path report](docs/reports/unit-normalization-and-complete-cold-follow-through-2026-09-07.md)
records the original cold comparison; [status](STATUS.md) owns the subsequent
C2 result. For R4_005, the ordinary original-N solver returns three complete
verifier-positive N/F presentations through reversible quotient-unit reduction;
independent replay also closes the six omitted gauge charts. The ordinary
public coverage/quotient join proves three fusion-equivalence classes for
this selected ring. Its six complete N/F/R follow-ups now also have per-parent
R coverage and a six-class joint quotient. The full ten-original-input
multiplicity-free R4 join is also closed at its declared scope. Unrestricted
rank-four classification, physical refinements and whole-repository
contraction remain open.

The [source-completion follow-up](docs/reports/z14-source-elimination-and-partition-proof-join-2026-09-08.md)
resolves the remaining four representative Z14 source systems and contracts
duplicate proof-handoff code. Exact source solutions are still upstream of
complete categories; they do not confer category counts or novelty.

The integrated [DeepSeek Harness surface](integrations/dsh/README.md) retains
the tools-on proposal arm, program interfaces and rank-16 stacking evidence.
It uses the same scientific owners. The closed fixed S1 experiment retains
its original evidence. New tool-free category proposal questions use the general
development-local or release-API contract; host and transport changes confer
no mathematical authority.

## Trust and completeness

A retained braided category requires all of the following for the same frozen
subject:

1. complete exact fusion data `N`;
2. complete exact associator data `F`;
3. complete exact braiding data `R` when braided structure is claimed;
4. a qualified exact verifier result;
5. exact identity/equivalence accounting appropriate to the claim; and
6. content-bound evidence that can be reopened without treating partial work
   as scientific state.

Operational progress, resume checkpoints, backend output, and proposal-model
responses carry no scientific authority by themselves. Completed databases
are never rewritten under attempt-resume policy.

## Start here

- [Scientific overview](docs/SCIENCE_OVERVIEW.md)
- [Current architecture](docs/ARCHITECTURE.md)
- [Ordered roadmap](docs/ROADMAP.md)
- [Claims and evidence](docs/SCIENTIFIC_CLAIMS_AND_EVIDENCE.md)
- [Install and operate](docs/INSTALL_AND_OPERATE.md)
- [Documentation map](docs/README.md)
- [Architecture decisions](docs/decisions/README.md)

The decisions governing the current search and repository shape are
[ADR 0051](docs/decisions/0051-complete-category-proposal-portfolio-and-rapid-verified-search.md),
[ADR 0052](docs/decisions/0052-python-first-control-plane-and-native-exact-backend-boundaries.md),
[ADR 0053](docs/decisions/0053-scientific-mainline-repository-contraction.md),
the [S1 transport decision](docs/decisions/0054-development-local-and-release-api-s1-transports.md),
[DSH host decision](docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md),
and [realization decision](docs/decisions/0055-category-to-lattice-research-and-incremental-ed-design.md).

## Local checks

Create a machine-local environment from `.autotqft/env.local.example`; do not
commit local paths or credentials. The ordinary development gate is:

```sh
./scripts/prepush_suites.sh
```

Useful structural checks are:

```sh
python3 scripts/source_lifecycle_inventory.py --check
```

Long tests and real searches run from frozen safe copies, preferably in a
visible `tmux` session. A known long computation must not occupy the main
development worktree or block unrelated development.
