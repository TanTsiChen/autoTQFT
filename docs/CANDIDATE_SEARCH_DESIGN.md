# Candidate search design

Candidate search maximizes distinct complete verifier-positive categories per
scientific and computational cost. It does not maximize plausible snippets,
model fluency, raw solver outputs, or number of background jobs.

This document defines the maintained search design. Current priorities are in
[the roadmap](ROADMAP.md), and exact live ownership is in
[the architecture](ARCHITECTURE.md).

## Search contract

Every proposal is an immutable method-labelled record containing:

- scientific coordinate (`category` or `symmetry`);
- proposal method and ruleset;
- exact payload bytes and schema;
- requested profile and claim;
- source-firewall and experiment bindings; and
- false validity, identity, novelty, admission, release, writer, and product
  authorities.

Proposal identity includes the payload and method provenance needed for
evaluation. Scientific category identity is computed later and is independent
of who proposed the parameter.

## Terminal path

```text
candidate
  -> schema and scope validation
  -> cheap exact necessary filters
  -> deterministic exact completion
  -> complete-coordinate accounting
  -> canonical exact verification
  -> exact identity/equivalence
  -> retained outcome and public reopen
```

The first braided experiments require complete exact `N/F/R`. A candidate that
stops at `N`, an ansatz, an invariant, or a numerical seed remains proposal or
diagnostic material even if it is mathematically suggestive.

Every slot receives a typed disposition. Invalid, rejected, unresolved,
unsupported, resource-exhausted, implementation failure, duplicate, and
complete positive must not be collapsed into one success/failure bit.

## Coordinates

### Category coordinate

Enumerate complete based-ring intents inside a frozen finite window, apply
proved obstructions, solve the exact categorical equations, and verify every
normal-return presentation. Exhaustiveness is limited to the declared rank,
multiplicity, and solver/completion proposition.

### Symmetry coordinate

Freeze a family and parameter manifest, construct complete exact categorical
data for selected parameters, and verify them identically. Coverage is
family-relative and does not replace category-window completeness.

The same category may be reached from both coordinates. Their results meet at
exact identity/equivalence, not at matching names, rank, fusion rules, or
modular summaries.

## Proposal methods

Supported method classes include deterministic enumeration, LLM-guided
selection, GAP-backed structure, literature-informed heuristics, and human
proposal. A method may operate in either coordinate and cannot change the
downstream success predicate.

The initial real-model calibration asked for four bounded pointed-V4 parameters
and compared them with four deterministic slots. The response had no tools or
feedback. All eight slots completed the exact terminal path; the model arm
yielded two distinct SP2 identities and the deterministic arm one, with one
identity in common. This remains instrument calibration on a known stratum,
not discovery or a permanent proposal allocation.

A constructor domain may be qualified without thereby becoming S2. Before S1,
the current `Z/2 x Z/4` pointed-quadratic profile enumerated 64 compact source
parameters. Its exact finite audit computes 30 automorphism orbits, and one
nontrivial mate of the designated control shares its SP2 identity after both
traverse the complete verifier/retention path. The first S2 plan now reserves
that complete four-point control orbit and freezes the other 29 orbit
representatives as its eligible denominator. Four local-Codex slots are
matched with four deterministic maximin-trace slots; zero feedback and a
deterministic floor remain. The plan is deliberately absent from the
full-family campaign registry. Its strict response consumer now accepts only
four eligible representative codes and reuses the existing bounded zero-tool
local transport. The model prompt contains the frozen eligible representative
features but neither control-orbit membership nor any downstream answer.
One real response is frozen externally. The parameter-independent terminal
consumer delegates every slot to the existing complete-category bridge and
adds only root-last method accounting. All eight category slots are now
terminal and publicly reopened. Both arms produced four distinct SP2
identities, with two identities shared; this is one development observation,
not a method-advantage or novelty verdict.

The next non-pointed question audit demonstrates why constructor availability
does not imply an LLM allocation. Braided-TY E3 has sixteen exact parameter
orbits, but a cheap self-braiding invariant partitions them into eight
two-member fibres. Four deterministic slots can guarantee four distinct
fibres, which is already the maximum four-slot identity yield. E3 therefore
remains a complete stress/control family. A successor fixed odd-metaplectic
`so(5)_2` member completes exact `N/F/R` and passes the common terminal path,
but its tiny classified parameter set is likewise not exposed as a model
choice. The next proposal denominator must be selected only after measuring
this deterministic information floor.

See [LLM proposal experiments](design/agentic-theory-control-and-proposal-experiments.md).

## Allocation and scoring

No permanent LLM or method share is fixed. After a frozen denominator closes,
compare:

- complete materialization rate;
- verifier-positive rate;
- distinct exact identity yield;
- duplication;
- typed failures;
- elapsed, CPU, and memory cost by stage; and
- reproducibility across held-out strata.

Proposal-generation resources are reported separately from completion,
verification, identity, and external comparison. Hidden model inference
compute is not assumed equal to deterministic compute.

Keep a deterministic exploration floor and use held-out source-blind strata
before adapting method shares. Do not optimize to one exposed finite family.

## Cheap filters

Use only proved necessary conditions that preserve the selected proposition.
Each filter records:

- exact predicate and scope;
- whether rejection is of one presentation, one completion problem, or a
  finite domain;
- complete input/decision accounting; and
- focused positive and mutation controls.

A heuristic score may order work but cannot reject a candidate unless a
separate exact necessary predicate does so.

## Completion

Completion is family/profile-specific but its output contract is common:

- every required coordinate key is present exactly once;
- exact values use canonical encodings;
- source and constructor inputs are content-bound;
- no undeclared truncation or sample cap is used; and
- the complete spec can be validated without trusting producer state.

Completion is not verification. A source theorem or constructor may justify
how bytes were produced; the canonical verifier still checks coherence.

## Verification and identity

The qualified exact verifier checks every complete candidate in its admitted
domain. Candidate-specific code cannot declare a pass. Independent evidence is
added only when verifier qualification or the selected claim requires it.

Identity/equivalence runs after positive verification. Cache/reuse is allowed
only for exact immutable subjects under the identical identity proposition.
One pair decision does not create a partition; a selected partition must cover
its complete member and pair denominator.

## Retention

Retain proposal provenance, complete specs, verifier receipts, identity
results, and terminal disposition through canonical content references. Write
the result root last and reopen it through the public validator.

Interrupted staging output, progress events, logs, and resume checkpoints have
no standalone scientific authority. Preserve complete negative/unresolved
evidence when it answers a bounded algorithmic question; do not fill the
scientific catalog with arbitrary process debris.

## Source blindness and external comparison

A source-blind experiment freezes what the proposer may see before generation.
Known source rows, product identities, post-freeze comparison answers, and gold
witnesses remain outside its context unless the experiment explicitly studies
literature-informed proposal.

External comparison begins after terminal identity retention and uses a named
authenticated source snapshot. It may finish asynchronously. It does not block
early search development and does not retroactively change whether the
candidate was complete or verifier-positive.

## Performance and observability

Instrument completion, solver, verifier, and identity separately. Finite loops
report exact denominators. Opaque symbolic kernels expose phase boundaries and
available basis/queue/degree/protocol movement.

An optimization is accepted only on a frozen workload with unchanged exact
scientific projection and complete accounting. Once a real run starts, do not
hot-patch it; use its observations to design a new version.

## Conservative resume

Resume skips only a whole independently reopened unit under identical input,
source, code, runtime/dependency, ruleset, and denominator bindings. It does not
reuse partial symbolic bases, incomplete numerical iteration, compiler staging,
or verifier state.

Completed compiler, verifier, retained-result, and database artifacts are
immutable downstream inputs, not attempt checkpoints.

## Live implementation

The maintained vertical is under:

- `prototype/autotqft/search/`
- `prototype/autotqft/completion/`
- `prototype/autotqft/verification/`
- `prototype/autotqft/identity/`
- `prototype/autotqft/evidence/`
- `prototype/autotqft/backends/`

Claim-scoped generic solvers and past campaigns remain in the flat prototype
corpus. Do not add compatibility imports from the live package to those files.
The shared pointed-quadratic owner currently contains the frozen V4 profile
and the held-out `Z/2 x Z/4` profile; it is one constructor implementation, not
two scientific workflows. The shared braided-TY owner covers V4 and fixed E3
controls, while the odd-metaplectic owner covers only one fixed published
member. Neither constructor's presence opens a campaign or family census.

## Deliberate nondecisions

This design does not choose:

- a permanent proposer fraction;
- one universal category or symmetry family;
- a generic LLM-agent topology;
- a global category-equivalence algorithm;
- one CAS for every exact workload;
- product admission or public writer policy; or
- an external novelty claim.

Each requires evidence from the preceding complete scientific boundary.
