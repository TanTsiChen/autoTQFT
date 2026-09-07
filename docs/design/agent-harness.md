# Typed proposal interface

**Status:** active contract boundary. Per [ADR 0054](../decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md)
the external DeepSeek Harness is the proposal host; no scheduler, subagent,
or vendor surface is load-bearing for validity.

Bounded callers may produce typed proposal or realization artifacts.
Correctness remains in deterministic contracts, verifiers, and gates; no
general ledger scheduler, sandbox runtime, retry loop, or autonomous commit
path is part of the current architecture. Model proposal policy is in
[LLM proposal experiments](agentic-theory-control-and-proposal-experiments.md).

## Cross-domain interface

Theory, realization, and external inputs communicate through typed artifacts,
not free-form agent conclusions. For realization, a measured `(S,T,c)` plus
error model may propose correspondence to an exact category. Recognition and
exact checking still reconstruct the categorical input and preserve ambiguity
when modular data are not a complete invariant.

## AI roles

| Surface | Permitted role | Authority |
|---|---|---|
| theory proposal | nominate parameters, ansätze, or heuristics | untrusted proposal only |
| numerical analysis | propose a pre-registered plan or interpretation | scoped empirical proposal |
| lattice search | propose Hamiltonian families and falsifiers | untrusted proposal only |
| main workflow | select tasks and integrate reviewed code | no mathematical verdict by role |

No persistent subagent or vendor surface is load-bearing. A real model result
requires a configured real endpoint; a fake backend is transport evidence.

## Three layers

1. **Contracts:** typed proposal, lattice-model, analysis, extraction, and
   correspondence artifacts.
2. **Bounded callers:** one selected experiment owns its explicit backend,
   budgets, fresh output root, and portable provenance manifest.
3. **Governance:** deterministic adjudication, no-leak/source firewalls, exact
   validation, and claim-selected release gates.

Free-form reasoning narrows into a contract before it can affect scientific
state.

## Nomination versus confirmation

An executor may nominate a symmetry, conversion, convergence rule, or physical
mechanism. A separate deterministic confirmer must check it:

- symmetry: explicit commutator/action predicate;
- lossless conversion: round-trip equality;
- convergence: pre-registered scaling analysis;
- category proposal: complete exact construction and verification; and
- correspondence: declared observable/error-model comparison.

Failure, timeout, or malformed output remains operational/nonterminal. No
proposal caller may edit a verifier, write product state, or promote its own
proposal.

## Current theory boundary

The bounded pointed-V4 calibration uses one direct one-request runner. Its
model response and portable manifest are untrusted proposal provenance and
then enter the normal deterministic completion/verifier/identity chain. The
direct runner is not a reusable agent framework, search authority, verifier,
resume system, or release gate. Current execution state belongs in
[Status](../../STATUS.md).
