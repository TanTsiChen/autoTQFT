# Credibility grading

**Audience:** verifier, knowledge-base and view designers; scientific contributors
**Status:** draft exploratory contract; not released
**Purpose:** define one project-wide `VERIFIED` label whose meaning is fixed per module by a versioned assurance bar

> **Current implementation boundary (2026-08-16):** no project-wide E4/Lean
> assurance bar or uniform `VERIFIED` view described below is released. Current
> Stage-I theory work reports the exact claim-specific profile and achieved
> replay/assurance rung directly. E4 remains a valuable stronger target and is
> mandatory only where a released claim profile selects it; this exploratory
> document must not make universal formalization a prerequisite for the causal
> current-view/writer bridge, source-blind discovery, or three-source union
> validation. [ROADMAP section 5](ROADMAP.md) owns current status; the
> [repository audit](reports/repository-science-code-and-documentation-audit-2026-08-27.md)
> records the current point-in-time evidence.

Scope: how every result — exact-algebraic, exact-finite, numerical-lattice, or
human/LLM judgment — is graded for credibility, and what the single word
"verified" is allowed to mean.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are
design intent in this draft. They are binding only where a committed validator,
hook or gate enforces them. This document **assembles existing primitives** —
the epistemic classes and outcome schemes of [CORE_MODEL.md](CORE_MODEL.md), the
assurance ladder of
[VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md),
and the numerical evidence axes of
[SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) — into one
credibility view. It defines no parallel claim schema.

## 1. Core rule: one label, per-module bar

The project uses a single status vocabulary across every part of the pipeline.
`VERIFIED` is one derived predicate:

> A result is `VERIFIED` exactly when its asserted outcome satisfies the
> **released assurance bar of the module that owns it**.

The difference between a verified theory result and a verified lattice result is
**not** in the label. It is in each module's assurance bar:

- the **theory** (exact-algebraic) module's bar is a Lean formal-kernel proof
  (`Lean4FormalKernelProfile@v1`);
- the **lattice** (numerical-realization) module's bar is `LatticeNumericalBar@v1`,
  a scoped numerical evidence assessment met at its top outcome
  (`TARGET_SUPPORTED_WITHIN_SCOPE`).

Each module sets its bar at the highest standard achievable for the kind of
proposition it decides. "Verified" is therefore lane-relative by construction
while the vocabulary stays uniform. [PROJECT_CONSTITUTION.md](PROJECT_CONSTITUTION.md)
owns this as a principle; this document owns the mechanism.

The **assurance bar** is a released, versioned binding of a
`MethodAssuranceProfile` (and, for numerical modules, an evidence profile) to a
module. It is distinct from an `AcceptanceRecord`, which governs release and
publication, and from the mathematical `VerificationProfile`, which states what
must hold. The three are bound independently in the canonical claim.

## 2. Two guardrails that keep one label honest

A single uniform `VERIFIED` is safe only under two rules. Without them it
recreates the exact cross-domain confusion the project exists to prevent.

**(a) The label is never authoritative without its bound bar.** Every rendered,
stored-as-view or queried `VERIFIED` MUST carry its `assurance_bar_id` and
version. A bare "Verified" badge is forbidden, consistent with
[SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) §13 and
invariant #1 (§14.1).

**(b) The outcome scheme is not unified.** A theory claim keeps the exact outcome
scheme (`PROVED` — unconditional under its recorded assumptions); a lattice claim
keeps the numerical evidence scheme (scope-bound, defeasible by a new competing
hypothesis). The uniform label is honest only because the outcome scheme beneath
it carries the irreducible difference between "true" and "supported within a
declared scope." **Unify the label; never the outcome scheme.**

## 3. A grade is ⟨lane, rung, scope⟩, not a number

Credibility is not a scalar. An exact theorem and a finite-size numerical
assessment decide different propositions and are not points on one axis. Every
grade names:

- **lane** — the kind of proposition and admissible evidence (Section 4);
- **rung** — the assurance level achieved within that lane; and
- **scope** — the subject/domain scope and quantifier of the claim.

Dominance (stronger/weaker) is defined **only within a lane**. Across lanes there
is no total order: a Lean-proved consistency and a numerically-supported
realization are reported as a **vector of grades**, never collapsed into one
symbol. Putting numerical evidence "below" a proof on a single ladder is the same
category error as identifying a category with a TQFT, and is forbidden for the
same reason.

## 4. The lanes and their rungs

### L1 — Exact algebraic (theory)

Propositions: based-ring and fusion consistency, F/R coherence, rigidity,
braided/ribbon/modular structure, exact topological data, categorification
existence or obstruction. The checker records the gauge-invariant
pseudo-unitarity predicate
$\sum_a|a|^2=\sum_a\operatorname{FPdim}(a)^2$, where
$|a|^2=1/(\mathrm{bubble}(a)\mathrm{bubble}(a^*))$. A positive,
nondegenerate braided result may use the canonical spherical structure and is
tagged `MTC_pseudounitary`; compatible full unitarizability is a separate
existential claim. A negative pseudo-unitarity result obstructs
unitarizability, but `(N,F,R)` alone does not prove a non-unitary ribbon/MTC
profile, so the implemented terminal tag remains at the braided/Müger-center
rung pending an explicit pivotal/spherical/ribbon witness. The rungs are
**method-agnostic** and keyed on the independence of the re-check, not on who
produced the witness:

| Rung | Name | Achieved when |
|---|---|---|
| E0 | `PROPOSED` | asserted with no independent replay — a human/literature/LLM assertion, or an engine reporting "UNSAT/no solution found" with no re-checkable certificate |
| E1 | `SELF_REPLAYED` | the producing engine rechecks its own serialized result from persisted inputs |
| E2 | `EXACT_CERTIFIED` | a checker independent of the synthesis re-verifies a re-checkable certificate (`SeparatedExactCertificateCheckerProfile@v1`, assurance level 2) |
| E3 | `EXACT_CROSS_CHECKED` | an independent representation/implementation differentially confirms the result (`IndependentExactCrossCheckProfile@v1`, level 3). **E3 is defined by the INDEPENDENCE CRITERION, never by an engine name (lead ruling, 2026-07-24): a full E3 cross-check requires an independent implementation path — different language, parser/canonicalization, and arithmetic kernel, process separation preferred.** Under this criterion: the **sympy oracle lane** is full E3 (independent stack); **witness replay** (engine-free SparsePolys re-derivation) is E3-grade or stronger for completeness claims (its own trust annotation is "replayed"); **in-process Singular-vs-Nemo cross-checks are E2-internal hardening, NOT E3** — they share the Julia parsing/canonicalization layer, and VERIFIER_TRUST_RELEASE_AND_INCIDENTS already records that such shared-surface checks cannot supply full independent level-3 evidence. *(Historical reconciliation: "Singular supplies the E3 cross-check" was true in the sympy-primary era, when Singular was the cross-ENGINE; in the Julia era Singular is the primary engine, so R4's independent confirmation comes from witness replay and, where applicable, the sympy oracle.)* The cross-check machinery covers **both** rational-coefficient ideals (`ring r=0`) **and** number-field / algebraic-coefficient ideals, via a `Q(a)`/minpoly ring built from a primitive element of the coefficients, so radical-coefficient hexagons also reach cross-checking, not only the rational ones. R4 completeness counts are certified against `vdim_radical` (the vdim of the radical = the count of **distinct** solutions): an enumeration is complete iff its distinct count equals `vdim_radical` [under the W1 presolve knife the R4 certificate migrates to the reduced ring — localized completeness; see docs/design/ring-pipeline.md], which distinguishes under-enumeration (a missed solution → `UNRESOLVED`) from benign multiplicity (`vdim > vdim_radical`). N-version cross-check is **development-stage error-correction scaffolding**, not permanent architecture; its permanent counterpart is the §7 encoding-common-mode audit ([ADR 0008](decisions/0008-layered-search-tooling-assurance.md) §6) |
| **E4** | **`VERIFIED` (theory)** | `Lean4FormalKernelProfile@v1` (level 4): kernel proof plus fresh and independent replay, bound to the canonical input |

These rungs describe the evidence achieved by a result; they do not require
every ordinary production claim to target E3 or E4. Under
[ADR 0046](decisions/0046-qualified-canonical-verifier-and-claim-scoped-independent-evidence.md),
a versioned canonical verifier is first qualified for its exact domain, then
runs once per ordinary in-domain candidate. A result reaches E3 or E4 only
when its selected assurance profile actually executes and binds that
per-result evidence. Qualification evidence is not silently copied onto a
candidate, and a fresh same-implementation replay does not raise the result to
E3.

The theory assurance bar is **E4**. E2–E3 are first-class, citable results
labelled "exact, pending formal verification"; they are **not** `VERIFIED` and
are **not** worthless — for the foreseeable future most hard results (e.g. a
categorifiability obstruction resting on a Gröbner/Nullstellensatz certificate
over a number field) will sit at E2/E3 until a Lean checker for that predicate
exists. E0 is near the bottom: an engine's bare "no solution" is close to
failure-to-find, not evidence.

### L2 — Exact finite

Propositions: exact statements about explicitly finite instances — small-system
exact spectra, Hermiticity, symmetry commutators, compiler conformance over an
enumerated size/geometry set. Rungs: self-check → independent-backend
differential → optional Lean over the finite instance. L2 is distinct from L1 (a
finite instance, not the infinite structure) and from L3 (not a
thermodynamic-limit inference). Its top supplies L3's implementation-conformance
facet and uses `IMPLEMENTATION_CONFORMANCE_OUTCOME`.

### L3 — Empirical numerical (lattice)

Proposition: a scoped phase-realization inference. It is **never** a theorem. The
grade has two facets, both required for the lattice bar:

- **(3a) implementation conformance** — that the simulated Hamiltonian is the
  declared one; graded on the L2 ladder and **not waived**;
- **(3b) inference strength** — the four registered axes (`direction`,
  `discrimination`, `robustness`, `data_adequacy`) evaluated across a registered
  analysis family.

The lattice assurance bar is `LatticeNumericalBar@v1`; it is met — `VERIFIED`
(lattice, within scope) — when (3a established) **and** (3b at top:
`SUPPORTS_TARGET` × distinguishes within the
frozen hypothesis set × robust across the registered analyses × adequate data =
`TARGET_SUPPORTED_WITHIN_SCOPE`). It is **always scope-bound** (hypothesis-set
snapshot, analysis family, sizes) and is never promoted to an exact proof. An
exact lattice-construction theorem, if one exists, is a separate L1 claim.

**(3c) effective-theory consilience — DEMOTED to companion-evidence ANNOTATIONS
(lead ruling 2026-07-24; supersedes the ADR 0004 framing).** The converged ET design
(design/realization-protocol.md, master invariant) rules that effective-theory
existence or quality NEVER affects whether a result is verified nor its confidence
tier: the L3 grade is decided by the numerical axes (3a/3b) ALONE — the numerical
floor is also the ceiling. The two names below survive as ANNOTATIONS recording
true facts about companion evidence (they feed the ET artifact's track record and
the argument-path archive), never as grade modifiers:

| Annotation | Records that |
|---|---|
| `NUMERICALLY_SUPPORTED` | (3a) established and (3b) at its top — the numerical L3 grade itself |
| `EFT_CORROBORATED` *(annotation)* | a rigid effective action (Chern–Simons / BF / K-matrix …) reproduces the measured invariants **including the discriminating ones** (chiral central charge, edge), tying independent observables into one over-constrained structure |
| `EFT_DERIVED` *(annotation)* | that action is produced by a **machine-checked derivation** through an audited paradigm kernel (`paradigm@v`: parton, flux-attachment/CSGL, coupled-wire, …) applied to declared ansatz data, with the non-rigor quarantined to two explicit, numerically-tested premises: the paradigm+ansatz choice and the faithfulness of the mean-field to H's IR |

Annotations stay outside the grade: **non-proof, scope-bound, never `VERIFIED`,
never grade-raising.** `EFT_DERIVED`'s faithfulness premise is its irreducible
epistemic residual — recorded in the annotation, invisible to the grade. Where the lattice realizes a **Witt-trivial** entry via the LW/QD construction, the
lattice→object relation is instead a **theorem** and moves to **L1** (the
Drinfeld-center / quantum-double construction bridge), not L3. *(Corrected
2026-07-24 — the earlier "commuting-projector ⟺ c = 0" biconditional was wrong.
The theorem structure, STRICTLY IN (2+1)d: commuting-projector ⇒ c = 0
(Kapustin-Fidkowski); Witt-trivial ⇒ commuting-projector realizable (LW). The
converse fails: c = 0 does not imply a commuting-projector realization (c = 0
Witt-NONTRIVIAL classes are not Drinfeld centers), and "commuting-projector ⇒
Witt-trivial" is itself only partially established. The (2+1)d restriction is
essential: a 3+1d Walker-Wang bulk is commuting-projector and hosts a chiral
c ≠ 0 boundary — see design/realization-protocol.md.)* The paradigm
kernels are part of the released rule/checker library whose growth raises the
reachable ceiling (§6); an unformalized paradigm is a first-class **blocker**.

### L4 — Judgment

Human mathematical argument, literature assertion, LLM-assisted analysis, and
curation. Rungs by review independence. Properties:

- a judgment result graduates **into** L1/L2 only by an admitted replay run that
  produces machine evidence; the argument itself is not the machine claim;
- it is **capped below `VERIFIED`** — no human or LLM analysis can confer
  `VERIFIED` on any lane;
- it is **explicitly non-replayable** — an LLM re-run is not a scientific replay
  ([SCIENTIFIC_CLAIMS_AND_EVIDENCE.md](SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) §8.3);
- it is a **lower bound** on a subject's credibility, never an upper bound;
- **LLM judgment is graded at or below human-expert judgment**, because it is
  non-replayable and carries hallucination risk; an LLM "review passed" and a
  reviewed human sign-off are distinct records.

## 5. The unified `VERIFIED` label, derived

`VERIFIED` is never stored as a boolean. It is derived under the rule in
[CORE_MODEL.md](CORE_MODEL.md) §7 and resolved with its inputs exposed:

```text
VERIFIED(subject, proposition)
  = the claim's asserted outcome meets the owning module's released assurance bar
  rendered as:  VERIFIED @ <assurance_bar_id@version> [outcome_scheme, scope]
```

A subject with claims in several lanes accumulates several grades and is
presented as a vector, for example:

```text
Consistency (FusionCategoryProfile@v1):  VERIFIED @ Lean4FormalKernelProfile@v1
                                          [EXACT, GROUND, CONCRETE_PRESENTATION]
Lattice realization (target T@v1):        VERIFIED @ LatticeNumericalBar@v1
                                          [NUMERICAL, within hypothesis-set H@v1,
                                           analysis-family F@v1, sizes ≤ L]
```

Because the assurance bar is the single point that turns a result into
`VERIFIED`, a bar is a released, versioned policy; changing it creates a new
version and never retroactively relabels existing claims. Whoever can weaken a
bar can manufacture `VERIFIED`, so bar changes follow the ordinary release and
review controls.

### 5.1 These are display labels, not a parallel enum

The lane rungs and the `VERIFIED`/`EXACT_CERTIFIED` names in this document are
**derived display labels owned here**; they map onto existing registry concepts
and MUST NOT be stored as a second authoritative enum
([KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) §6.1):

- the authoritative machine outcome remains
  `PROFILE_PROVED(profile_id, version)` of
  [KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) §6.1 — the
  mathematical-profile axis;
- `VERIFIED` composes that with the assurance axis:
  `VERIFIED(P) = PROFILE_PROVED(P) ∧ achieved assurance meets the module's bar`;
- the exact rungs `E1…E4` are the assurance **levels 1–4** of
  [VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) §5;
- `EXACT_CERTIFIED`/`EXACT_CROSS_CHECKED` (E2/E3) is the **strict machine-exact
  view** and `VERIFIED` (theory, E4) is the **Lean-formal view** of
  [CORE_MODEL.md](CORE_MODEL.md) §2.1.

The lane labels `L1`–`L4` are names, not ranks. The assurance levels 1–4 are a
separate within-lane scale; rung `En` achieves assurance level `n`. A grade cites
its lane and its rung, never a lane number as if it were an assurance level.

## 6. Highest reachable grade and the blocker

The project goal is to carry every result to the **highest grade it can reach**
and to make the shortfall actionable. Therefore:

- an autonomous pipeline attempts to climb each result as far up its lane as the
  released rules allow; and
- when a result stops below its lane's bar, it records a **blocker** — the exact
  missing capability (e.g. "no released Lean certificate-checker for
  Gröbner-UNSAT over this number field") — as a first-class field, not free text.

Blockers form a queryable work frontier. When a new checker or profile is later
released (raising the ceiling), dependency tracking
([KNOWLEDGE_BASE_AND_GOVERNANCE.md](KNOWLEDGE_BASE_AND_GOVERNANCE.md) §10)
identifies and re-attempts every result blocked on that capability, so
raising the ceiling **auto-promotes the affected backlog** across the whole
database. The reachable ceiling for a lane is itself a function of the released
rule/checker library, not of compute.

## 7. The encoding common-mode: a permanent, lane-general audit gate

This is the **irreducible trust floor no tool removes**, and it is a **standing
per-profile gate independent of the rung achieved** — not merely a residual at the
Lean apex. Every method — a single checker, N independent backends, or a Lean kernel
— consumes the same *encoding* of the intended mathematics into checked predicates;
feed them all a faithful-looking but wrong encoding and they agree on the wrong
answer. So while N-version cross-check (the E3 rung) is retirable development-stage
scaffolding, the encoding audit is **permanent** and applies across all lanes and
rungs ([ADR 0008](decisions/0008-layered-search-tooling-assurance.md) §6).

`VERIFIED` at E4 is a mechanical proof under recorded definitions; it does not by
itself prove that those definitions faithfully encode the intended mathematics.
That faithfulness rests on a **reviewed semantic crosswalk**
([VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md](VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md)
§5.1), which is an L4 judgment artifact. So even the theory apex inherits one
irreducible L4 dependency. This residual is **amortized per profile**, reviewed
once and reused for every candidate under that profile — never re-incurred per
result. A subject's honest credibility is bounded by the weakest link in its
grade vector, including that crosswalk.

## 8. Ownership and build discipline

- `CORE` owns this cross-cutting taxonomy, the `VERIFIED` derivation, and the
  `assurance_bar` binding (to be registered in the `CORE_MODEL` registry),
  alongside the epistemic classes, outcome schemes and
  the §7 derivation rule it assembles.
- `TYPE` owns the theory module's assurance bar; the realization owner owns the
  lattice module's bar. Each bar is a released, versioned policy.
- The **judgment lane, ceiling and blocker** are first-class fields on the claim
  or its linked records, not prose.

Design the full taxonomy now; **implement rungs bottom-up as real results
appear**. The first based-ring slice needs only E0–E2 and the `VERIFIED`
derivation; E3–E4, L2 and L3 are added when the results and checkers that
populate them exist. Building L3's adversarial machinery before any numerical
result exists would be effort spent on a scope-tangential corner.
[Historical: this staged build plan completed — the full E2 ladder is
validated; see docs/reports/verifier-validation-report.md.]
