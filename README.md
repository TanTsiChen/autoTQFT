# autoTQFT

autoTQFT is a scientific system for discovering and studying topological
quantum field theories. Its long-term product is a growing, queryable and
human-readable knowledge base of candidates, exact proofs and refutations,
topological data, lattice proposals and numerical evidence.

The project begins from a deliberately theory-first direction:

```text
candidate fusion rules
  -> exact categorical consistency or obstruction
  -> exact categorical and topological data
  -> typed TQFT construction
  -> lattice-model proposals
  -> reproducible numerical evidence
  -> queryable scientific record
```

A later major version may connect this chain to material proposals. Material
search is not part of the current implementation.

## Scientific boundaries

- Candidate generators may be exhaustive, heuristic, numerical, human-guided
  or AI-assisted. Their output is a proposal, not a verdict.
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
- LLMs may propose, critique and explain at any scale that is scientifically
  useful. They do not issue authoritative scientific results.
- The durable object is the scientific record: claims, evidence, provenance,
  versions and history remain available even when current views change.

## Current stage

The D0 repository foundation is complete: it established the documentation and
continuity structure plus a lightweight privacy leak lint and CI check. Passing
these checks says only that repository checks passed; it says nothing about
TQFT consistency.

The current scientific milestone, T0, is a literature-grounded reference set of
well-known positive and negative examples. That set will drive the first
machine-readable knowledge records and the first Lean-backed exact verifier
slice, beginning with fusion rules and based rings.

See the [roadmap](docs/ROADMAP.md) for the ordered capability path.

## Start here

- [Project principles](docs/PROJECT_CONSTITUTION.md)
- [Scientific overview](docs/SCIENCE_OVERVIEW.md)
- [System overview](docs/SYSTEM_OVERVIEW.md)
- [Project continuity: accumulated working knowledge](PROJECT_CONTINUITY.md)
- [Documentation map](docs/README.md)
- [Documentation guide](docs/DOCUMENTATION.md)
- [Contributing and repository workflow](CONTRIBUTING.md)

Detailed design notes are exploratory unless a released machine-readable
contract explicitly adopts them. New contributors should read only the
overview and the documents relevant to their task.

## Repository checks

Run the small privacy-rule test and scan the working tree, index and reachable
history:

```bash
./scripts/test_privacy_scan.sh
./scripts/privacy_scan.sh all
```

CI runs the same two scripts after checking their shell syntax.
