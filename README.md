# autoTQFT

autoTQFT is a scientific system for discovering and studying topological
quantum field theories. Its long-term product is a growing, queryable and
human-readable knowledge base of candidates, exact proofs and refutations,
topological data, lattice proposals and numerical evidence. The v1 deliverable
bar is a certified-complete classification catalogue
([ADR 0013](docs/decisions/0013-scope-axes-v1-deliverable-master-ordering-and-certificates.md)).

The project begins from a deliberately theory-first direction with two
required discovery coordinates:

```text
category-coordinate finite-window enumeration ----\
                                                    -> exact categorical consistency or obstruction
symmetry-coordinate construction families --------/
                                                    -> exact categorical and topological data
                                                    -> typed TQFT construction
                                                    -> lattice-model proposals
                                                    -> reproducible numerical evidence
                                                    -> queryable scientific record
```

A later major version may connect this chain to material proposals. Material
search is not part of the current implementation.

## Scientific boundaries

- Proposal methods may be exhaustive, constructive, heuristic, numerical,
  human-guided, or AI-generated. One main agent is intended to control the
  search through a constrained action surface; exact checkers and committed
  writers, not that agent, control scientific admission and canonical state.
  Deterministic enumeration and construction retain the completeness
  obligations; a heuristic proposal contributes positives but no negative or
  coverage claim.
- Category-coordinate rank/multiplicity enumeration and symmetry-coordinate
  family construction are both required production lanes. Their global-window
  and family-manifest coverage claims remain distinct and merge only through
  exact equivalence.
- One released verifier semantics serves multiple claim-calibrated execution
  lanes. A supplied object's declared profile selects its exact local checks;
  candidate novelty, finite-window or family census, and product genesis add
  separate obligations. Merely supplying multiplicity or optional stronger
  data does not request solver exhaustion or a global quotient. See
  [ADR 0024](docs/decisions/0024-claim-calibrated-verification-lanes.md).
- Exact mathematical claims require exact, replayable verification. Lean 4 is
  the intended highest assurance layer; symbolic packages may help construct
  witnesses but do not gain authority merely by producing them.
- Proof, refutation, obstruction and unresolved status are all useful results.
  Failure to find a witness is not a refutation.
- A fusion category or UMTC is not silently identified with an unspecified
  TQFT. Dimension, tangential structure, anomaly data and construction premises
  belong to the claim.
- Lattice calculations provide numerical evidence, not an exact proof of a
  thermodynamic phase. Hamiltonian conformance, numerical runs and analyses are
  recorded separately.
- LLMs may serve as the main planner, propose or critique candidates, and
  assist engineering. Whether a permanent specialized topological-data
  proposer subagent is useful remains an experiment, not an architectural
  premise. During a frozen campaign they cannot alter the verifier or advance
  canonical state, and they never issue authoritative scientific results. See
  [the agentic-control design](docs/design/agentic-theory-control-and-proposal-experiments.md).
- The durable object is the scientific record: claims, evidence, provenance,
  versions and history remain available even when current views change.

## Current status

The [roadmap](docs/ROADMAP.md) is the canonical map of scope, stages, current
status and todo. The immediate theory milestone is candidate-scoped: discover,
exactly verify, independently replay, and establish the novelty of at least one
previously uncatalogued complete category at its claimed profile. Exhausting
every category in a finite window remains a stronger retained census goal, not
an admission prerequisite for that first discovery. Theory-side production
nevertheless requires a second, separate gate: repeatable source-blind
generation from an empty product DB followed, after freezing, by complete
record-level validation against the authenticated union of all three external
databases. Both gates are required for activation; neither requires an
unbounded census outside the released windows, family manifests, and frozen
union. The [project
status](STATUS.md) retains finer phase history.

## Start here

- [Install, configure, and run the repository](docs/INSTALL_AND_OPERATE.md)
- [Project principles](docs/PROJECT_CONSTITUTION.md)
- [Roadmap: stages, current status and next work](docs/ROADMAP.md);
  [project status](STATUS.md) holds finer phase history
- [Scientific overview](docs/SCIENCE_OVERVIEW.md)
- [System overview](docs/SYSTEM_OVERVIEW.md)
- [Project continuity: accumulated working knowledge](PROJECT_CONTINUITY.md)
- [Documentation map](docs/README.md)
- [Documentation guide](docs/DOCUMENTATION.md)
- [Contributing and repository workflow](CONTRIBUTING.md)
- Agent sessions of ANY vendor boot from [AGENTS.md](AGENTS.md) (the router;
  [CLAUDE.md](CLAUDE.md) is a pointer to it) and
  [tasks/](tasks/README.md) (execution ledger + resumable checkpoint)

Detailed design notes are exploratory unless a released machine-readable
contract explicitly adopts them. New contributors should read only the
overview and the documents relevant to their task.

## Status dashboard

A read-only, single-file status view (NO-LEAK coverage audit, task ledger,
KB counts, event tail, rings) — every panel names its canonical source and the
page states what it does and does not cover:

```bash
python3 scripts/dashboard.py build   # static snapshot -> .autotqft/dashboard.html
python3 scripts/dashboard.py serve   # live local view on 127.0.0.1 (default port 8642)
python3 scripts/dashboard.py json    # the same state as JSON, for scripting
```

If the coverage panel reports UNAVAILABLE, rebuild the derived index first
(`python3 prototype/kb_index.py`) — the dashboard itself never writes into the
canonical trees.

## Repository checks

First validate the intended local run mode with the
[installation runbook](docs/INSTALL_AND_OPERATE.md). Then run the shared
development-push gate (repository checks plus the conservative current
scientific kernel):

```bash
./scripts/prepush_suites.sh
```

Before declaring the current scalar/A1 scientific milestone complete, run its
explicitly selected provenance and independent-replay verticals as well:

```bash
./scripts/scientific_milestone_suites.sh
```

Neither command is the Stage-I production-activation gate. A development-push
pass grants no scientific release authority; see
[ADR 0044](docs/decisions/0044-claim-scoped-validation-gates-and-artifact-lifecycle.md).
Unreleased candidate versions have no default backward-compatibility promise;
their focused tests remain available but do not automatically enter either
fixed gate.

`./scripts/privacy_scan.sh all` is the full audit (worktree + index + history
blobs and commit messages reachable from every ref). CI runs the incremental
current-`HEAD` scan on every push/PR, so an unrelated fetched branch cannot
misattribute its finding to the branch under test. The explicit all-ref audit
still runs weekly and on manual dispatch.
