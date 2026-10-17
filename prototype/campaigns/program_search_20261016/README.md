# Rank–dimension law (A419): an AI-proposed conjecture (program search rounds 4–5, 2026-10-16)

These are inert, claim-scoped copies of the records of a two-thread search for a flagship conjecture
about TQFTs. The search ran gpt-6-astra at maximum reasoning effort through `codex exec`.
Machine-local paths and host settings are replaced by placeholders, and copies of literature
texts stay machine-local. Nothing here is a live owner, a test or an entry point. The
conjecture below is **not a theorem**.

## The conjecture (card A419, round 4 thread A)

Every unitary fusion category C satisfies

    FPdim(C)  ≤  ((5 + √5)/2)^(rank(C) − 1),        (5 + √5)/2 = FPdim(Fib) ≈ 3.618,

where FPdim(C) = Σ_i FPdim(X_i)² and rank(C) is the number of simple objects.

- **Sharp at low rank.** Rank 1 gives equality. The Fibonacci category attains equality at
  rank 2, which forces the base. At rank 4 the sharp maximum for pivotal categories is
  24 + 12√3 ≈ 44.78, attained by Z3+6 (arXiv:2609.33272); the bound gives 47.36.
- **Needs categorical input.** A Schur-positive fusion ring of rank 7 and dimension 7224
  violates it. No categorification of that ring is known.

## Consequences (why it is a flagship candidate)

1. **Rank-finiteness for unitary fusion categories.** A bound on FPdim in terms of rank
   leaves finitely many fusion rings of each rank, and Ocneanu rigidity then leaves finitely
   many categories. For general fusion categories this is open (Ostrik's question). It is
   known for the modular, braided and G-crossed cases (Bruillard–Ng–Rowell–Wang,
   arXiv:1310.7050; Jones–Morrison–Nikshych–Rowell, arXiv:1902.06165), but those bounds are
   very large.
2. **A conjectural answer to BNRW's Question 4.6:** "is there an explicit upper bound on
   FPdim(C) solely in terms of the rank?" A419 proposes an explicit answer, sharp at rank 2,
   for the wider class of unitary fusion categories.
3. **Finite groups.** For C = Rep(G), A419 reads |G| ≤ 3.618^(k(G)−1), that is,
   k(G) ≥ 1 + ln|G| / 1.28593, where k(G) is the number of conjugacy classes. A lower bound
   of the form C·log|G| is a well-known open problem (Brauer's Problem 3). The best known
   bound is about log|G| / (log log|G|)^(3+ε) (Pyber; Keller; Baumeister–Maróti–Tong-Viet).
   Bertram asked whether k(G) > log₃|G|. That would imply A419 for Rep(G) of large order, and
   it is proved when the solvable radical is trivial. Bertram's tight examples, PSL₃(4) and
   M22, are exactly the groups this search found closest to the bound.

## Evidence

The round-5 decide run reports the verdict **SURVIVES**
(`round5_A419_decision/A419_DECISION.tex`).

- **Groups.** About 3,150 groups were checked, by computation or formula: sporadic groups and
  extensions, small groups of Lie type, maximum-order groups for small k, affine semilinear
  and Frobenius groups, extraspecial groups and Kovács–Leedham-Green p-groups.
  - The maximum of ln|G|/(k−1) is attained by M22: 1.182 against the threshold 1.28593.
  - M22:2 has 21 classes; the two split 2^10:M22 extensions have 43 and 47.
- **Categories.** Extended Haagerup at rank 6 comes closest, at 92.0% of the bound. Haagerup,
  Asaeda–Haagerup, the 2D2 category, the near-groups and 275 WZW cases all pass.
- **Group-double gauntlet (round 4).** 128 group presentations, 1,481 electric and 455
  magnetic condensation walls, twisted and sequential condensations, and fiber-product
  powers. All pass.

**Proved cases** (on paper, in the decision report):

- pointed categories;
- Rep(G) for every nilpotent group, via the class-equation lemma
  k(P) − 1 ≥ n(p − 1) for |P| = pⁿ, hence |P| ≤ 2^(k(P)−1);
- closure under central extensions and Deligne products of categories that satisfy it;
- ranks 1–3, from Ostrik's classifications;
- rank 4, conditional on the rank-4 classification.

**Lean-checked (`lean_A419/`, Aristotle with a local check on Lean v4.35.0-rc3 and Mathlib).**
These are statements about Rep(G) only, that is |G| ≤ b^(k(G)−1) with b = (5+√5)/2. All
of them depend only on `propext`, `Classical.choice` and `Quot.sound`. Aristotle built the
file on Lean v4.28. The local check needed one patch: Mathlib's `TFAE` indices became
1-based, so `.out 0 4` became `.out 1 5`.

- Part I:
  - the arithmetic of b and the Fibonacci equality;
  - closure under products;
  - k(G×H) = k(G)k(H), and the same for finite products;
  - the class-equation lemma n(p−1)+1 ≤ k(P) for |P| = pⁿ;
  - A419 for p-groups, nilpotent groups and abelian groups.
- New theorems:
  - A419 passes from G/A to G when A is central;
  - a criterion for an abelian normal subgroup A, namely m² + m ≤ 3^k(G/A) where m = |G/A|;
  - A419 for every **metabelian** group (abelian [G,G]), which covers dihedral groups,
    AGL(1,q) and Frobenius groups with abelian kernel and complement;
  - A419 whenever G/Z(G) is metabelian.
- Still open: `a419_group`, for all finite groups. It is the only `sorry`.
- Novelty of the metabelian theorem: **not new**. It follows from classical results.
  Gallagher (Math. Z. 118, 1970) proves k(G) ≥ k(N)/|G:N|. Take N = G′, which is abelian, so
  k(G) ≥ |G′|/m, and k(G) ≥ k(G/G′) = m, where m = |G:G′|. Hence |G| ≤ k(G)³. The literature
  also has k(G) > |G|^(1/(2^d − 1)) for solvable groups of derived length d (Israel J. Math.,
  doi:10.1007/BF02776026), which gives k > |G|^(1/3) when d = 2. What is new here is only the
  Lean proof.

**Main-workflow independent check** (`independent_check/classcount.py`, its own conjugacy
counter): A5 1.02, A6 0.98, A7 0.98, M11 1.00, M22 1.182. The workflow also checked the
threshold, the extended Haagerup ratio, the p-group lemma on the Kovács–Leedham-Green and
dihedral 2-group families, and M(D(S6)) = 13.

**Open weak points:**

- the general supremum of ln|G|/(k(G)−1), which is essentially the group-theory problem;
- arbitrary integral categories;
- low-rank Morita partners of large categories;
- complete counts for sporadic covers.

## Novelty check (2026-10-16; targeted web searches, not exhaustive)

- No exponential-in-rank upper bound on FPdim for general fusion categories was found. The
  literature has lower bounds (Ostrik; arXiv:2609.35287, where Yang–Lee is extremal) and
  finiteness without explicit form.
- Closest related work:
  - "Maximal total quantum dimension at bounded rank" in WZW categories (arXiv:2608.20333)
    proves a quasi-polynomial envelope log D ~ c(log R)² inside that class.
  - The companion paper on Dijkgraaf–Witten theories (arXiv:2609.26914) proves the same
    envelope for almost-simple groups and discusses a general quadratic-logarithmic envelope
    conjecture for modular categories.
- A419 is a different statement: exponential order, which is the right order for fusion
  categories such as Rep(G) if k(G) ~ C·log|G|; a sharp base fixed by Fibonacci; and the
  wider class of unitary fusion categories. For modular categories it is much weaker than
  the conjectured quasi-polynomial envelope, and consistent with it.

## Other results of these rounds

- Round 4 thread B (physical probes): 16 cards, no flagship. Physical probes do not
  determine a TQFT; for example, rank-49 twisted doubles collide under interferometry, and
  D(D8) and D(Q8) have identical entropy data.
- Round 5 thread B ("what physical processes force"): 17 cards, no flagship. One card is
  unresolved: E01, the cubic conductor cost N(C) | a³ N(D).

## Files

- `common.txt`: the shared round-4 brief.
- `round4_threadA/`, `round4_threadB/`: the round-4 threads.
- `round5_A419_decision/`: the A419 decide run.
- `round5_threadB/`: the round-5 thread B run.
- `independent_check/`: the main workflow's independent checks.
- `lean_A419/`: the Lean formalization (`A419.lean`), Aristotle's prompt, summary and status.
- `shared_tools/`: the exact group-double tools inherited from the A13 and C15 refutations.
