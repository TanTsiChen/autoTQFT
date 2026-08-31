# Automation harness interface

**Status:** claim-scoped framework interface, not the live theory architecture.

The vendor-neutral harness lets a constrained executor produce typed proposal
or realization artifacts. Correctness remains in deterministic contracts,
verifiers, and gates. The maintained task/executor details are in
[Claim-scoped automation harness](agent-system.md); model proposal policy is in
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

## Four layers

1. **Contracts:** typed proposal, lattice-model, analysis, extraction, and
   correspondence artifacts.
2. **Verbs:** bounded operations over declared inputs and fresh output roots.
3. **Profiles:** source policy for tools, backends, budgets, and writable
   surfaces; vendor adapters are generated.
4. **Governance:** deterministic adjudication, no-leak/source firewalls, exact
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

Failure, timeout, or malformed output remains operational/nonterminal. No verb
may edit a verifier, write product state, or promote its own proposal.

## Current theory boundary

The bounded pointed-V4 calibration uses a direct one-request runner outside
this harness. Its model response and portable manifest are untrusted proposal
provenance and then enter the normal deterministic
completion/verifier/identity chain. The harness is not a required model
transport, search lane, verifier, resume system, or release gate. Current
execution state belongs in [Status](../../STATUS.md).
