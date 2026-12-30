# autoTQFT

[Data and code for *Agentic exploration of topological quantum matter*](data/manuscript-materials/README.md)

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

The project contains three cooperating research systems: category/TQFT search
and verification, lattice construction/full-chain coordination, and numerical
research. Each should accumulate and improve scientific methods, not just
dispatch a fixed tool catalogue. We build clear, adaptable mechanisms and
reusable tools; experimental code and reasoning remain distinct from qualified
acceptance. See the [research-system architecture](docs/ARCHITECTURE.md#research-systems-and-reusable-tools).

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

Full-chain automation aims to reach and present
[scientifically valuable points for human assessment and guidance](docs/design/lattice-proposer.md#scientific-progress-and-expert-intervention).
Promising leads, scoped adverse findings and consequential choices all matter;
recognizing a useful lead and confirming a phase have different evidence requirements.

The [first executable lattice contract](docs/design/lattice-model-v2-release.md)
provides `lattice-model@v2`, mechanical validation, independent and unified
interpretation, reviewed examples and the numerical handoff. It defines the
physical operator; category predictions and study protocols remain separate.
The [category input exporter](docs/design/category-proposal-input.md) supplies
complete retained data and provenance for proposal development through public
theory readers, with physical TQFT interpretation explicitly separate.

Numerical research uses independent [ED and finite-DMRG operations](prototype/autotqft/numerical/README.md)
and selects work from physical questions and observed evidence. Its general
topological-data goals and the project's [first-release evaluation](docs/ROADMAP.md#first-release-benchmark-and-publication-boundary)
have distinct scopes. [Status](STATUS.md#numerical-capability-and-qualification)
records qualified methods and remaining gaps; neither a callable tool nor a
completed study alone establishes release acceptance.

Theory is a [programmable research package backed by exact mathematics](docs/ARCHITECTURE.md#theory-package-boundary).
Agents and researchers can develop and revise methods; direct callers can use
mathematical operations without conceptually launching a search campaign.
Complete category DBs, scoped research findings and reusable methods are distinct
products with a [preservation and adoption boundary](docs/ARCHITECTURE.md#research-products-and-maintained-tools).
Keeping a method does not make it trusted acceptance code. The already scoped
[conditional TQFT output](docs/design/category-proposal-input.md#first-release-interpretation-boundary)
is separate from category validity and from full-chain observation comparison.
Exploration does not require formalizing every intermediate claim. The
[research-proof boundary](docs/design/agentic-theory-control-and-proposal-experiments.md#mechanically-checkable-research-claims)
requires matching evidence before automatic proved-claim acceptance or sound
exclusion, not before proposing, deriving or experimenting. Lean is an optional
selected tool; complete-category verification remains the hard acceptance boundary.

The current complete-category acceptance path within that research loop is:

```text
complete supplied/generated N/F or N/F/R
  -> qualified exact verification
  -> retained result and claim-selected evidence

optional research tools -> complete data, or separate findings/method source
scoped identity/equivalence: optional, separately recorded claims
```

Construction, completion and enumeration are available methods, not compulsory
research stages. Complete supplied data need no missing-data solve. Complete
positive results remain usable when identity is unresolved, without a
distinctness or novelty claim.

The bounded-enumeration/coverage lane and the symmetry/structured-construction
lane are both scientific search coordinates. “Category” names their common
output, not just enumeration. Existing `category_coordinate` artifact tags
retain their historical meaning; no artifact rename is implied. LLM,
deterministic, GAP-backed, literature-informed, and human proposals are
replaceable methods inside those lanes; none is a validity authority.
After P0 closeout, theory development prioritizes a usable framework for
high-rank/genuine-multiplicity research through symmetry/structured construction
and LLM category proposal. P1-A closes capability and qualification gaps; P1-R
makes the whole chain clear, maintainable and adaptable. Research cases expose
gaps and qualify improvements, not a parallel obligation to solve each next
scientific problem. Low-rank examples remain controls. The
[P1-A allocation](docs/ROADMAP.md#p1-a-allocation-framework-capability-and-research-validation)
selects framework outcomes, not automatic rank growth, a construction-family
checklist or wholesale adoption of contributed campaign code.
The target research loop accepts complete data, exact formulas/programs and
structured ansatze, with candidate-specific mathematical improvements to
completion and verification.
Generated complete matrix intake, selected fusion comparison and explicitly
granted Python/Julia method experiments now use the existing exact owners.
The completed high-multiplicity generated-method study qualifies its named
known-case question, not general research effectiveness, novelty or model
advantage. [Status](STATUS.md) records the qualified scopes and actual receiving;
neither a constructor nor an earlier acceptance qualifies later increments.
Only complete verifier-positive categories count as positive category outputs.
Methods, structural findings, counterexamples and incomplete research retain
their own assumptions and evidence strength; they are not category-validity
claims or reasons to expand the core automatically.

External source assertions also support [targeted exact validation](sources/README.md#targeted-fp-scientific-comparison)
without category enumeration. Such field-level proofs and counterexamples
test the mathematics but do not substitute for complete category data.

The maintained scalar/matrix theory implementation is stage-shaped:

| Stage | Current owner |
| --- | --- |
| proposal | `prototype/autotqft/search/` |
| exact completion | `prototype/autotqft/completion/` |
| exact verification | `prototype/autotqft/verification/` |
| conditional TQFT mathematics | `prototype/autotqft/verification/tqft.py`, independent of the downstream view adapter |
| category-level topological qualification | `prototype/autotqft/evidence/tqft.py` reads the original proof; `verification/qualification.py` calls exact pivotal, ribbon and modular mathematics without a preselected profile. [Scope](docs/design/categorical-refinement-profiles.md#category-level-topological-qualification); downstream receiving remains separate. |
| identity/equivalence | `prototype/autotqft/identity/` |
| retained evidence | `prototype/autotqft/evidence/` |
| exact runtime boundary | `prototype/autotqft/backends/` and selected `prototype/jl/` kernels |

The flat `prototype/` tree is not the live package namespace. Claim-scoped
sources include still-needed mathematics and independent controls, as well as
research material requiring review. Whole-consumer source/artifact review
determines what belongs in the maintained implementation and what can retire;
lifecycle is not a deletion list. Entries in
`scripts/source_lifecycle_inventory.csv` cover every executable source. Its
enforced scientific-package/kernel boundaries and remaining operational gaps
are described in [architecture](docs/ARCHITECTURE.md#3-repository-lifecycle);
classification is not retention or refactor-completion evidence. Fresh scalar
and matrix verification use the independent mathematical operation and original
`CATEGORY.json` product. The raw-data `evidence.category` CLI, structured CLI,
research Worker, known-reference producer and bounded scalar batches use that
path. Current scientific/consumer controls use independent records. The replaced
fresh verification executor and its native driver are retired; required original-
proof reading remains separately scoped.
Historical receipts remain original-reader inputs. The public
construction-input reader also accepts complete primary scalar/matrix N/F and
N/F/R proofs without inventing identity or physical predictions. Authorized
experimental methods remain untrusted source, without a separate qualification
or hash-lock lifecycle; every generated category requires full verification.
Historical successes and counterexamples are feedback, not method authority. Formal downstream
acceptance remains a separate task. The public
cyclic matrix consumer additionally joins complete supplied sources, N/F and
scoped source identity; this does not provide unrestricted matrix GL identity
or finish physical contraction of the legacy corpus. It replaces the old
Z5-specific fresh verification producer. Fresh research comparisons consume two
complete original products, then run exact matrix comparison and mathematical
certificate replay without category re-verification or a parent-receipt wrapper.
Finite partition planning uses the identity-stage graph owner. The obsolete category-v2 archive
protocol remains readable at its qualified producing revision, not through a
second current-main identity or archive implementation.

## Current position

[STATUS.md](STATUS.md) is the audited current state, including the live search
vertical, unresolved scientific claims, and retained long computations.
[docs/ROADMAP.md](docs/ROADMAP.md) alone owns the ordered remaining work and
release nodes. External-database reproduction and long inherited calculations
do not serialize disjoint rapid-search or repository development.
The goal remains whole-repository P1-A/P1-R implementation, qualification,
integration and closeout. P1-R now means the agreed new reconstruction line's
scientific and architectural work, not an endless maintenance or ablation queue.
Extract necessary structure from the science; old interfaces and workflows are
not inherited by default. A scalar pilot, high-multiplicity case study or local
refactor is an intermediate result, not completion of either whole goal.
The [development decision rule](PROJECT_CONTINUITY.md#periodic-scientific-focus-review)
guides task selection from expected value and relevant alternatives; an optional
case's next subproblem does not automatically become the project's next task.

The [minimum mainline scope](docs/design/theory-development-execution-plan.md#minimum-mainline-scope)
defines a shared mathematical-operation/product path for direct consumers and
open method research, with selective inheritance of qualified mathematics,
not a requirement to keep old runtime interfaces. Its finite cutovers must
change actual responsibility boundaries and callers, with important excluded
dependencies tested unavailable; existing capability tests are a scientific
baseline, not reconstruction completion. The
[construction harness](docs/design/theory-development-execution-plan.md#semantic-reconstruction-acceptance)
also tests semantic independence from old input/protocol assumptions. Current
reconstructed interfaces are selective reuse candidates, not the default
foundation. The [successor construction procedure](docs/design/theory-development-execution-plan.md#construction-procedure-for-the-successor)
has concluded for the agreed theory unit: the independent scalar/matrix
mathematical/product path, optional tools, actual callers and original readers
are independently reviewed and published in #157; the separate optional pointed
fermionic interpretation is published in #158. Main also contains the
independently received #161 research-boundary correction and #164 verifier
ownership repair; [Status](STATUS.md#current-code-state) owns the exact baseline.
The [unit closeout](docs/reports/theory-p1r-owner-handoff-2026-09-30.md#published-theory-reconstruction-unit-closeout--2026-10-08)
records receiving, retained research and remaining owner boundaries. Do not
repeat those cutovers or turn the next research question into another core reset.
Original scientific qualifications remain evidence at their scope; joint
whole-repository release and structural/scale acceptance are still separate.
The demonstrated verifier storage overhead led to a bounded
[whole-path qualification and correction](docs/design/theory-development-execution-plan.md#complete-verifier-path-qualification)
now independently received and published in #164. Its measured representation,
lifetime and proof-IO corrections do not establish a universal verifier cost
bound or justify an indefinitely renewed optimization task.
The operator guide names the current executor CLI; retained data and original
readers are unchanged. Status records completed
work, the roadmap owns subsequent order, and the plan names completion evidence.

The [first matrix research release](docs/ROADMAP.md#first-matrix-research-release)
delivers a usable, extensible agent-facing framework for high-rank/multiplicity
research: usable methods, complete exact verification, scoped identity, actual
receiving and whole-repository P1-A/P1-R closeout. It is not a promise to solve
every category problem or discover a new category on demand.
P1-R [rebuilds the supporting implementation](PROJECT_CONTINUITY.md#p1-r-supports-scientific-research)
at its defined scope; scientific preservation and architectural replacement
must both be qualified on the new line, not delegated to a parallel old route.
The [earlier scalar qualification](docs/reports/theory-first-developer-release-qualification-2026-09-11.md)
retains its bounded local M3 evidence; it is not qualification of the expanded
matrix release, remote publication, production activation or refactor completion.

The [Agentic Theory Research Campaign (2026-09)](docs/reports/theory-search-campaign-review-2026-09-22.md#research-system-milestone)
is a named research and learning node. Its original agent search, independent
scientific review, subsequent method/tool improvements and downstream receiving
have distinct attribution and evidence. Bounded results review is complete;
method assimilation and unresolved scientific questions remain active. Neither
known-family membership nor retained output alone settles every identity or
novelty question. Current complete matrix capabilities, bounded R4 results and
their limits are recorded in [status](STATUS.md), not a second chronology here.

The integrated [DeepSeek Harness surface](integrations/dsh/README.md) retains
the tools-on proposal arm, program interfaces and rank-16 stacking evidence.
It uses the same scientific owners. The closed fixed S1 experiment retains
its original evidence. New tool-free category proposal questions use the general
development-local or release-API contract; host and transport changes confer
no mathematical authority. Its tool catalogue is not the scientific capability
or release checklist; see the [catalogue review](docs/reports/active-documentation-inventory-2026-09-24.md#scientific-and-architecture-review-of-the-current-chain).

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
