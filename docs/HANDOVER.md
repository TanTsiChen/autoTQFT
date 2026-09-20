# Maintainer handover

autoTQFT is a scientific-development repository connecting complete exact
category search to lattice proposal and verifiable numerical assessment.
The theory loop, lattice definition and integrated proposal/numerical/feedback
connection have qualified bounded consumers. Broader numerical coverage and
scientifically useful size/geometry studies remain separate work.
It is not a production database and currently makes no new-category claim.

This handover is deliberately short. Current facts live in
[STATUS.md](../STATUS.md), execution order in the [roadmap](ROADMAP.md), and
module ownership in the [architecture](ARCHITECTURE.md). Do not rebuild a
second status timeline here.

Theory, full-chain integration and numerical methods are the three development
sessions in the [working agreement](FULLCHAIN_PARALLEL_WORK.md). Numerical
methods maintains C execution and D algorithms; full-chain integration owns
shared consumers and F research coordination. These development assignments
do not replace isolated scientific numerical planning and initial analysis.

## The scientific center

The live loop is:

```text
method-labelled untrusted proposal
  -> deterministic exact completion to complete N/F or N/F/R
  -> qualified exact verification
  -> exact identity/equivalence at the declared scope
  -> content-bound retained evidence
```

Category coordinates and symmetry coordinates are search lanes. LLM, GAP,
deterministic constructors, literature, and humans are proposal methods. A
method never validates its own output.

The development focus is symmetry plus LLM category proposal for nontrivial
high-rank/multiplicity problems, including complete generators and isolated
mathematical method research. Small finite-symmetry controls are not the final
objective. Whole-repository P1-A/P1-R closeout remains the goal; one case study
or theory-only cut is not completion. “Rapid” never weakens complete N/F or
N/F/R verification and the declared identity scope.

There are two qualified result profiles, not two verification frameworks:
scalar braided finite-symmetry results and supplied-source cyclic matrix
fusion results. Both use the shared closed-object owner. The latter has full
N/F and a Corollary-5 source identity, not braiding or unrestricted GL. Use
the [documented public entrypoints](INSTALL_AND_OPERATE.md), not old experiment
assembly scripts, and never infer a broader identity or novelty claim.
Fresh Z5 verification uses that public cyclic result. Its former dedicated
producer is retired; historical results and general C7/partition consumers
remain at their existing read and proposition boundaries.

Complete primary proofs also have a public construction-input route for exact
scalar/matrix N/F and N/F/R. It preserves the original receipt and complete
coordinates, reports unresolved identity and does not invent construction
provenance or physical predictions. This is not a third identity profile.
Presented-worker proof joins and local lattice consumers are tested. The same
evidence-owner join supports experimental matrix-method availability and
fresh-session reuse, without granting identity or a method theorem. Later
counterexamples revoke availability; each new output is fully verified.
Formal full-chain acceptance and selected identity remain roadmap tasks.

## Current code map

The active Python implementation is under `prototype/autotqft/`:

| Stage | Package |
|---|---|
| proposal | `search` |
| exact completion | `completion` |
| verification | `verification` |
| identity/equivalence | `identity` |
| retained evidence | `evidence` |
| runtime adaptation | `backends` |
| physical model definition | `lattice` |
| proposal, numerical study and frozen comparison | `realization` |

The active Julia exact-kernel closure is listed in
[the Julia guide](../prototype/jl/README.md). Python owns control and evidence;
Julia owns only selected exact kernels.

The flat `prototype/` corpus is mostly claim-scoped. Consult
`scripts/source_lifecycle_inventory.csv` before treating any old driver as
current. Do not restore deleted flat owners through compatibility wrappers.

## Work order

The [roadmap](ROADMAP.md) is the only current ordered backlog and release map;
read it rather than reconstructing priority from dated reports or task order.
Use the [case-study policy](design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
to distinguish intended isolated research permissions from implemented tools
and trusted-source adoption. Generated complete matrix intake is implemented
through the existing worker, including scoped method reuse; identity/formal
receiving and native-backend case-study
execution remain unfinished, not enabled by a documentation update.
Existing long computations do not block disjoint development and must not be
stopped or multiplied without reviewing their scientific value, terminal
output, and resource cost.

## Claims to keep separate

- A proposal is not a category.
- A complete presentation is not verifier-positive until checked.
- A positive verifier result is not a category identity, family census, or
  novelty result.
- Pair equivalence is not a complete quotient.
- A control or reproduction is not a discovery observation.
- Progress, resource use, and resume state are not scientific evidence.
- An external-source mismatch is not a source-error theorem without the
  source-level proposition and independent evidence.
- A completed database or released artifact is immutable historical evidence,
  not attempt-resume state.

Failures must remain typed. Unsupported, unresolved, interrupted,
resource-exhausted, and implementation failure are not mathematical
disproofs.

## How to work here

Start every change from the proposition it must establish. Name the exact
subject, denominator, output, authority boundary, and focused test before
adding framework.

Prefer the smallest executable implementation that preserves correctness:

- one public owner per stage;
- no predecessor chain or cross-stage private calls;
- no generic resume or supervisor framework;
- no logging layer that replaces in-kernel progress;
- no language rewrite without an exact differential and measured benefit; and
- no duplicated schema/receipt when an existing contract already expresses
  the same scientific boundary.

Scientific code quality is part of correctness. A reviewer must be able to
trace a candidate through completion, verification, identity, and evidence
without traversing obsolete wrappers or chronological filenames.

## Long work

Known-long tests and real runs execute from frozen safe copies with fresh
external output roots, normally in named `tmux` sessions. Keep the primary
`main` worktree available for development.

Before launch, validate progress on a small representative input and fake
failure. Instrument the expensive phase itself. Finite work reports an exact
denominator; opaque symbolic work reports honest internal state and phase
boundaries. Never invent a percentage or ETA.

Resume is local to a whole independently validated unit under identical input,
code, runtime, and rule bindings. Partial solver state is not reusable. A
watcher is read-only and one watcher observes one worker.

See [Install and operate](INSTALL_AND_OPERATE.md) for the executable rules.

## Validation

Load the local environment and run focused tests for the changed proposition.
The structural floor is:

```sh
source .autotqft/env.local
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
"$AUTOTQFT_PYTHON" -B scripts/development_gate_entry_inventory.py --check
"$AUTOTQFT_PYTHON" -B scripts/validation_gate_policy.py --check
```

The ordinary development gate is:

```sh
./scripts/prepush_suites.sh
```

Known-long full regressions run in a frozen safe copy. A gate pass proves only
its declared proposition; publication still requires an exact outbound-diff,
privacy, documentation, and scientific-claim review.

## First review checklist

1. Read the root README, status, roadmap, architecture, and ADRs 0051--0053.
2. Confirm the active worker/watcher inventory before changing or cleaning any
   safe copy.
3. Run the lifecycle and gate-policy checks.
4. Inspect the exact diff; assume unrelated dirty changes belong to the
   existing work until proven otherwise.
5. Select one roadmap proposition and keep its code/test/document boundary
   narrow.
6. Record detailed one-off results in a dated report, not by prepending another
   status block to a living document.

If history is needed, use `docs/reports/`, `docs/decisions/`, the task ledger,
and Git. Do not move that history back into the live architecture.
