# The agent HARNESS (framework design, the lead's brief 2026-07-22)

What we hand to contributors and to AI: one contract-and-verb surface serving three lanes
with three different AI-involvement levels.  Details iterate; this fixes the shape.

**Vendor neutrality (the lead's ruling, 2026-07-23):** the running agent is not
necessarily Claude — OpenAI, Kimi, DeepSeek or any other model must be able to drive the
same surface.  This costs nothing at the trust layer (agents were ALWAYS untrusted
clients; correctness lives in contracts + verbs + mechanical gates), so the rule is
purely architectural: nothing load-bearing lives in a vendor surface.  Single source,
generated adapters (harness/profiles/ -> .claude/agents/ + generic system prompts);
enforcement ladder = CI/branch protection (authoritative) > native git hooks
(vendor-proof local floor) > per-vendor harness hooks (UX only).  AGENTS.md is the one
router; CLAUDE.md is a pointer.  No abstraction OVER vendor agent frameworks is built:
the repository IS the framework, agents are its clients.

## The inter-side interface (the load-bearing fact)

The lattice speaks ONE sentence -- measured (S, T, c) with an error model -- and the theory
side proposes a correspondence to a complete object: recognition produces exact candidates
with explicit rounding gates; `st_intake` tests Verlinde integrality and proposes N; the
solver-verifier chain reconstructs F/R with completeness certificates; the derived exact
S/T must agree within the declared measurement model; and only then may a versioned exact
spine support an identity edge. A measured modular signature can remain ambiguous even when
S and T agree, so the ambiguity table records candidate correspondences rather than treating
modular data as a complete categorical invariant. The second honest boundary is the solve
window for the proposed N.

## AI-involvement spectrum

| lane | AI role | trust semantics |
|---|---|---|
| T (theory) | one main agent controls eligible actions; deterministic enumerators/constructors own completeness; AI candidate proposal may be direct or delegated but a permanent topology-specialist role awaits experiment | every proposal untrusted; exact / witnessed admission and coverage remain mechanical |
| R-verify (numerics) | ANALYST: read Hamiltonian -> nominate symmetries -> choose method (= algorithm: ED \| DMRG \| ...; the library/implementation — ITensor, TeNPy — is a SEPARATE field, the two independent untrusted proposers of the cross-check pair per lattice-verifiables.md) -> assemble the run -> extract GSD, TEE, S/T; judgment lands as pre-registered code-evaluable criteria, extraction sessions BLINDED from targets (protocol owner: docs/design/realization-protocol.md) | scoped (error models; two independent implementations cross-checked) |
| R-search (lattice proposal) | LLM-BASED SEARCHER: emits family + coupling-region proposals (2+1 now, 3+1 slot — the slot is now exercised by the admitted Walker-Wang-boundary tier: 3+1d bulk in Stage-I scope as the chiral positive control, realization-protocol.md 2026-07-24) with mechanism dossiers and falsifiers through the P-ladder + multi-fidelity funnel (engine owner: docs/design/realization-protocol.md); the proposal is data, validation is mechanical end-to-end, the search is RECORDED not replayed | untrusted proposal, adjudicated downstream |

Named FUTURE producer (registered, not scoped): an EXPERIMENTAL intake lane -- real-device
measurement stacks (instrument-control MCP servers and the like) speak the same one-sentence
interface, measured (S, T, c) behind an extraction@v1-shaped contract.  Integration is "one
more producer behind the contract", never a framework change; trust status identical to CAS
backends (untrusted producer, the exact chain adjudicates).  Sequencing: after the Stage-I
Track-R numerics lanes, demand-pulled (ADR 0013 ordering; stage naming per ROADMAP —
realization is INSIDE Stage I).

## The four layers

1. CONTRACTS (spec@v1 transplanted): lattice-model@v1 (geometry, Hilbert space, terms and
   couplings; dimension field with 2+1 now and 3+1 reserved — the 3+1 slot is now
   exercised by the admitted Walker-Wang-boundary tier, whose 3+1d bulk is in Stage-I
   scope as the chiral positive control; realization-protocol.md 2026-07-24) — evolving to the
   MODEL-PROFILE REGISTRY (the lead's ruling 2026-07-23: statistics-agnostic envelope +
   qudit@v2 + orbital@v1; owner docs/design/realization-protocol.md section 8) —,
   numerics-plan@v1 (method, sizes, bond dims, convergence protocol, PRE-REGISTERED
   analysis), extraction@v1 (GSD / TEE / S / T + error model + method provenance, blinded
   from targets), correspondence@v1 (model <-> theory entry + grade).  Free-form agent
   reasoning NECKS DOWN at contracts.
2. VERBS (ops.py grows lanes): model analyze | numerics plan/run | extract | match; humans
   and AI call the same verbs.  No verb edits data content; adjudication verbs do not exist
   -- adjudication belongs to verifiers.
3. ROLES (harness profiles): main agent / constrained verb executor / analyst /
   proposer / engineer = system prompt + allowed verb set + writable contract
   set. `main-agent` is the tool-free strategic nomination profile over
   `main-agent-action@v1`; `orchestrator` remains the separate constrained verb
   executor. The deterministic kernel, not either profile, checks capabilities,
   source/snapshot/accounting state and every downstream postcondition.
4. GOVERNANCE: the no-leak audit, honest lanes, registries, and dossiers extend to the R
   lanes unchanged.

## Judgment vs mechanism (the "autonomously determine symmetries, lossless conversion" brief)

The agent may NOMINATE; every nomination has a mechanical CONFIRMER:
- symmetry nomination -> commutator checks ([H, S] = 0 computed, not trusted);
- "lossless conversion" -> ROUND-TRIP equality (converted verifier input inverse-converts to
  the original Hamiltonian, term by term);
- convergence claims -> a scaling protocol fixed in the contract (size/bond-dimension
  sequences + extrapolation model).
Intelligence nominates and diagnoses; correctness always rides mechanical gates --
correctness-first, extended to the realization side verbatim.
