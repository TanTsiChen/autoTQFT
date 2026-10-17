# The five-eighths law (B905): anomaly-free symmetry rank of chiral CFTs (program search rounds 9–11, 2026-10-17)

These are inert, claim-scoped copies of the records of a two-thread search for a flagship
conjecture about TQFTs. The search ran gpt-6-astra at maximum reasoning effort through
`codex exec`, and each candidate went through a novelty check followed by a validity check.
Machine-local paths, downloaded literature, vendored toolchains and regenerable files larger
than 2 MB are omitted. Nothing here is a live owner, a test or an entry point. The law below
is **a conjecture, not a theorem**.

## The conjecture

For a positive, strongly rational holomorphic VOA W of central charge c, let r_p⁰(W) be the
largest n such that the elementary abelian group (Z/p)ⁿ acts faithfully on W with trivial full
H³ anomaly, so that the orbifold W^G exists and Rep(W^G) ≅ D(C_pⁿ).

**Five-eighths law (B905, round 9 thread B).**

    r_2⁰(W) ≤ 5c/8,     equivalently     c_min(D(C2ⁿ)) = 8·⌈n/5⌉,

where c_min(C) is the least central charge of a unitary rational VOA V with Rep(V) ≅ C.
Physically, a stack of n toric codes needs a purely chiral CFT of central charge at least
8⌈n/5⌉, and a chiral CFT of central charge c carries at most 5c/8 independent anomaly-free Z₂
symmetries. The scope is purely chiral rational realizations. This is not a statement about
the thermal Hall response of a toric-code bulk.

**Odd primes (round 11).** r_p⁰(W) ≤ c/2 for every odd prime p, equivalently
c_min(D(C_pⁿ)) = 8⌈n/4⌉. The prime 2 is special because of the non-lattice seed V_{√2E8}⁺.

The extremal case matches coding theory. At c = 8 the bound is attained by Lam–Shimakura's
V_{√2E8}⁺, whose fusion group is F₂¹⁰. Its code counterpart is Liu's bound for triply even
codes, dim ≤ 5L/16 with L = 2c, attained by RM(1,4). Restricted to framed VOAs, the law is
the code bound. Its content is the claim for all holomorphic VOAs.

## Validity

**Proved for 1 ≤ n ≤ 15, so for c = 8 and c = 16** (`round10_B905_decision/`).

- **c = 8.** The holomorphic extension is V_E8, so every anomaly-free involution is of E8
  type 2B. For an all-2B (Z/2)ⁿ the fixed weight-one dimension is 2^(8−n) − 8 ≥ 0, which
  forces n ≤ 5.
- **c = 16.** The holomorphic VOAs are V_{E8²} and V_{D16⁺}. An anomaly-free rank-11 subgroup
  would give a triply even sign code of length 32 and dimension 11. That contradicts Liu's
  bound and the Betsumiya–Munemasa classification. Hence c_min(D(C2¹¹)) = 24.
- **Full anomaly for (Z/2)ʳ.** It is detected by restrictions to cyclic subgroups. A 3-cocycle
  restricts to a cubic polynomial on F₂ʳ, which is determined by its values on nonzero vectors.
  The main workflow verified this independently.
- **c = 24** (`round11_B905_validity/`). Anomaly-free rank 16 is excluded for 7 Niemeier lattice
  VOAs (exact maximum 13 for A6⁴, A12², A24) and for 23 of the 46 non-lattice Schellekens VOAs.
  The remaining 17 Niemeier cases and V♮ are open.
- **The Monster test.** In V♮ both Monster involution classes are anomaly-free: the twisted
  L₀-spectra are half-integral, with minima 1/2 for 2A and 1 for 2B. So **every** elementary
  abelian 2-subgroup of the Monster acts without anomaly, and the law at V♮ is equivalent to
  **m₂(M) ≤ 15**.
  - Meierfrankenfeld–Shpectorov, Lemma 6.11, construct an elementary abelian subgroup 2¹⁵,
    namely A_iA_j for two arks A_i, A_j through a singular 2⁵.
  - Gorenstein–Lyons–Solomon, *CFSG* No. 3, Table 5.6.1, records m₂(F₁) only as
    **"13 to 22"**. The main workflow read the table in the archived scan.
  - So **the five-eighths law predicts that the 2-rank of the Monster is exactly 15**, which
    leaves a sharp group-theoretic test. A (Z/2)¹⁶ in the Monster would kill the law
    immediately, with c_min(D(C2¹⁶)) = 24. The searches found no later determination of m₂(M);
    the searches were not exhaustive.
- **c = 32 check.** The Barnes–Wall orbifold's 2²⁷ is anomalous, which is consistent with the
  predicted bound of 20.
- **Odd primes** (`round11_B905_generality/`). r_p⁰ = 4 at c = 8 and 8 at c = 16 for every
  p ≥ 5. Combined with the p = 3 proof, c_min(D(C_pⁿ)) = 8⌈n/4⌉ for all odd p and n ≤ 12. The
  unique non-toral C₅³ in E8 has a nonzero type-III anomaly although all its cyclic restrictions
  vanish. That shows that for odd p the full H³ class must be used.

**Main-workflow independent check** (`independent_check/e8_check.py`, own code from the E8 root
system):

- inner involutions in the norm-2 and norm-4 classes fix 128 and 112 roots; their centralizers
  have dimensions 136 and 120, with adjoint traces 24 and −8 (2A and 2B);
- the all-2B fixed dimensions are 120, 56, 24, 8 and 0 for n = 1 to 5, and the formula is
  negative at n = 6;
- the E8 form is hyperbolic mod every odd p, so toral anomaly-free p-rank is 4.

The main workflow also re-derived the cyclic-detection lemma for (Z/2)ʳ.

## Novelty

The verdict is **NO-PRIOR-LOCATED** for the universal law. Three searches went into this: the
decide runs, the generality run, and the main workflow's own web searches. Coverage limits are
in each report's search log.

- **Known pieces.**
  - Höhn's genus paper (2002) already exhibits V_{√2E8}⁺ at c = 8 to show that VOAs beat the
    lattice bound c ≥ rank(A).
  - Wang–Wang (arXiv:2004.12048) give minimal realizations for indecomposable abelian forms,
    but no formula for D(C_pⁿ).
  - The triply-even code bound is classical (Liu; Betsumiya–Munemasa).
  - The c ≤ 16 maxima are corollaries of known classifications, though their proofs here are
    new write-ups.
- **Not found anywhere.** A bound on the rank of anomaly-free elementary abelian symmetry groups
  of holomorphic VOAs in terms of c, and a determination of m₂(Monster).

## Significance

- **VOA and CFT reconstruction.** It would give the exact minimal chiral central charge for an
  unbounded family of modular categories, D(C_pⁿ), and a new invariant, the "anomaly-free
  p-rank", that differs from the ordinary p-rank of Aut(W): E8 has 9 against 5, and HSpin(32)
  has 17 against 10.
- **Coding theory.** It is the VOA analogue of divisible-code bounds, with the same extremal
  object, RM(1,4) and E8.
- **Finite groups.** At c = 24 it predicts the open value m₂(Monster) = 15, inside GLS's range
  13–22, and its bound is attained by Meierfrankenfeld–Shpectorov's 2¹⁵.
- **Physics.** It bounds the anomaly-free Z₂ⁿ symmetries usable for orbifold model building in
  chiral CFTs, including heterotic settings, and the minimal chiral realization of stacked toric
  codes.
- **Non-claims.**
  - It is not proved beyond c = 16.
  - It says nothing about the thermal Hall response of a toric-code bulk.
  - Novelty is not certified by a human expert.

**Smallest open cases:** n = 16 at c = 24 (m₂(M) = 15? and the 17 remaining Niemeier VOAs), and
n = 13 for odd p.

## Other results of these rounds

- **Round 9 thread A** (structural open problems): 12 cards, no flagship. Example: SU(2)₈ has
  finite B₃ generator images but fails property F.
- **Round 9 thread B** (topological-order physics): 13 cards, with B905 the best.
- **Round 10 thread B** (envelope mining over 4,836 category presentations): 12 envelopes, no
  flagship.

## Files

- `common.txt`: the shared round-9 brief.
- `round9_threadA/`, `round9_threadB/`, `round10_envelope_mining/`: the card and mining runs.
- `round10_B905_decision/`: the decide run, with the c = 8 and c = 16 proofs and 7 Niemeier exclusions.
- `round11_B905_validity/`: the Monster 2-rank audit, 23 Schellekens exclusions and the Barnes–Wall check.
- `round11_B905_generality/`: the odd-prime law, the code analogy, the novelty audit and the significance assessment.
- `independent_check/`: the main workflow's E8 verification.
