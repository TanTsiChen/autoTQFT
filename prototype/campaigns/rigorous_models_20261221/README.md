# Rigorous microscopic models for complex categories (2026-12-21)

Claim-scoped research records from an external research campaign. It searched
for almost-rigorous, Kitaev-grade lattice models whose emergent category goes
beyond the usual abelian and weakly integral cases. Four research threads (A–D)
ran with `gpt-6.3-astra` at maximal reasoning effort through the Codex CLI. A
separate novelty checker (NOV) and three referees (REF, REF2, REF3) ran with the
same model. Each thread was asked to make no numerical claims. The main workflow
then re-checked selected statements independently, from the text of the
write-ups.

This directory commits four results:

| Model | Category | Size per cell | Claim | Gap lower bound |
|---|---|---|---|---|
| A23 / A59, Z(Fib) ([write-up](A/FLAGSHIP_A23.md)) | doubled Fibonacci, not weakly integral | 22 ququarts (A59); 25 sites (original A23) | exact, full ground space on the periodic tensor product, frustration-free grouped one- and two-site terms | J/2,971,184 (A59); J/792,620 (A23) |
| D14 / D17, Z(H3) ([write-up](D/FLAGSHIP_D.md)) | Drinfeld centre of the Haagerup H3 fusion category, rank 12 | 168 ququarts and 1 qutrit | exact, twelve-dimensional zero space, one- and two-site terms | J/14,497,091 (D14); J/1,056,190,866 (D17, individually minimized projectors) |
| A146 / A164, Z(Fib) from qubits ([A146](A/FLAGSHIP_DIM.md), [A164](A/FLAGSHIP_DIM2.md)) | doubled Fibonacci | 351 qubits, 2,705 pairs (A146); 127 qubits, 1,050 pairs (A164) | exact four-dimensional torus zero space for both lengths ≥ 10, grouped frustration-free one- and two-qubit terms | J/97,147 ≤ Δ ≤ J/25,325 (A146); J/89,962 ≤ Δ ≤ J/9,269 (A164) |
| C98, gauged Ising cube ([write-up](C/FLAGSHIP_C9x.md)) | Z₃ cyclic permutation orbifold of Ising³: rank 35, prime, c = 3/2, fusion multiplicity two | 18 ququarts and 6 qutrits, support ≤ 3 | 35-state band of width ≤ 16JL·4^(1−L) on tilted tori (L,L), (L,−L), L ≥ 12, gap in the full Hilbert space | > J/240 above the band |

These records are research findings. They are not complete-category products.
None of them went through the category verifier or the identity stage. No
claim here is a release, admission or novelty authority.

## Evidence and its strength

**A23 / A59 (thread A).**
- The main workflow rebuilt the A23 logical circuit from §2. It checked Eq. (4) for all 64 exterior words. It also checked the coefficient file [r3_a23_terms.json](A/results/r3_a23_terms.json), the A43 row table, the two-face commutation of Eq. (3) and the gap constants of Eq. (9). All of these passed in binary64 or exact rationals, and the adverse controls failed as required. See [CHECKS.md](tools/CHECKS.md).
- Referee REF found the core claims sound ([REFEREE_A23.md](REF/REFEREE_A23.md)). Its single error finding was the unqualified wording "termwise pair frustration-free", which the write-up now qualifies.
- Scope limit: REF and the main-workflow checks cover the original 25-site A23 and A43 (§§1–10). The 22-site A59 encoding (§11) and the A74 and A110 variants (§§13–15) rest on the thread's own audit ([r4_audit.py](A/scripts/r4_audit.py), [r4_audit.log](A/results/r4_audit.log)). They were not checked independently.
- The main workflow did not re-derive the global transport argument (§3) or Proofs I/II (§4). REF read and audited them.

**D14 / D17 (thread D).**
- [check_d14_contacts.py](tools/check_d14_contacts.py) rebuilds the single-face identity directly from the literal [contacts.json](D/results/contacts.json). It passed on 1,059 exterior words (max residual 1.34e-14), with rank equal to the Hom dimension in every word. Three adverse controls failed as required: a perturbed target, a dropped transition and missing duals.
- [check_d14_two_face.py](tools/check_d14_two_face.py) checks two neighbouring plaquettes. It passed on 71 words; 29 larger words were skipped explicitly.
- The gap constant was reproduced exactly from A23 Eq. (9).
- Referee REF2 found every item sound ([REFEREE_D14.md](REF2/REFEREE_D14.md)) and independently confirmed the D17 bound.
- The H3 F-symbols in [h3.json](B/results/r2/h3.json) come from thread B. The main workflow checked them against all 46,494 pentagon equations.

**A146 / A164 (thread A, rounds 8–9).**
- [check_a146_structure.py](tools/check_a146_structure.py) decodes the pair exports independently. For A146 ([r8_pairs.json](A/results/r8_pairs.json)) every operator is one- or two-qubit, hops stay in the cell, cell numbers are conserved, and there are 2,705 pairs with maximum degree 641. For A164 ([r9_pairs.json](A/results/r9_pairs.json)) there are 127 qubits, 1,050 pairs and maximum degree 92, and every data-qubit degree is ≤ 39. Logs: [A146](tools/check_a146_structure.log), [A164](tools/check_a164_structure.log).
- Referee REF3 audited A146 and found it SOUND ([REFEREE_A146.md](REF3/REFEREE_A146.md)): the four-dimensional kernel, the two-sided gap bound and the Z(Fib) identification. The full excitation spectrum remains unsolved.
- Scope limit: the A164 gap and kernel proofs (FLAGSHIP_DIM2 §§3–6, 12) rest on the thread's own exact certificates ([r9_check.py](A/scripts/r9_check.py), [r9_gap.py](A/scripts/r9_gap.py)) and on the A146 argument they reuse. No referee read them. The side theorems (A147, A152, A155–A179) and the general construction A166–A169 are separate claims.

**C98 (thread C, round 7).**
- [check_c98_modular.py](tools/check_c98_modular.py) recomputes the modular data from the N and R of [c98_modules.json](C/results/r7/c98_modules.json) in binary64 arithmetic (a check, not a proof): θ from R, S symmetric and unitary, (ST)³ and Verlinde. The fusion multiplicities and the subcategory enumeration are exact integer computations. The (dimension, twist) list is the Z₃ orbifold of Ising³, with global dimension D² = 576 and c = 3/2. The theory is prime, and it has 264 fusion triples with N = 2 ([log](tools/check_c98_modular.log)).
- Referee REF3 ([REFEREE_C98.md](REF3/REFEREE_C98.md)) found the spectral claim SOUND: a 35-state band and a gap > J/240 in the full Hilbert space, with exponential indistinguishability on fixed disks. The identification with the orbifold holds under the two explicit physical inputs of §6 (the sixteenfold identification and ordinary permutation sewing). An unconditional microscopic derivation of the anyons would have a SERIOUS GAP.
- [TORUS_R9.md](C/TORUS_R9.md) adds the microscopic torus S and T, and [PERMUTATIONS.md](C/PERMUTATIONS.md) adds the static-gauge weak-integrality theorem. REF3 found that theorem sound within its stated class.

**Novelty.** NOV gave all four models the verdict "novel with caveats" ([REPORT.md](NOV/REPORT.md) §§1, 5, 17, 19; [candidate cards](NOV/candidates)). For C98 the verdict covers the lattice realization and its proved band gap. The orbifold order itself is known, and a claim of obtaining it by gauging alone would be INCREMENTAL relative to thread C's own C83. For A23 and D14 it found no prior exact two-body Hamiltonian with a Levin–Wen ground space and a proved gap; for A146 the closest work is Ocko–Yoshida 1107.2697 (abelian, larger local dimension). The caveats name the closest prior work: perturbative two-body constructions, commuting two-local no-go theorems, and frustration-free non-commuting Levin–Wen models. That literature search was broad, but it is not exhaustive.

**Nonclaims.**
- No experimental proposal and no claim of physical naturalness beyond the stated locality.
- The gap bounds are rigorous lower bounds, not estimates of the true gap. §14 of the A write-up gives upper bounds.
- The stability statement ([WALK_STABILITY.md](A/WALK_STABILITY.md)) and the coefficient-selection theorem (§16) are separate results with their own premises.

## Layout and what is not committed

The directory keeps the campaign's relative layout (`A/`, `B/`, `C/`, `D/`, `REF/`, `REF2/`, `REF3/`, `NOV/`, `tools/`), so links between the committed files resolve.

Some files are referenced but not committed:
- The thread logs (`A/MODEL.md`, `D/MODEL.md`) and the novelty reports also link to later-round results, other flagships and their scripts. Those remain in the external campaign workspace.
- Cached literature PDFs are not committed.
- The thread replays (`A/scripts/r8_run.zsh`, `A/scripts/r9_run.zsh`, `C/scripts/r7_replay.sh`) source a machine-local `../theory.env` that is not committed. Literature fetchers that need network access are not committed either. The C98 F table is stored as [c98_f.json](C/results/r7/c98_f.json) (coefficient alphabet) plus the binary index stream [c98_f.u16](C/results/r7/c98_f.u16).
- [CHECKS.md](tools/CHECKS.md) also records checks of uncommitted models (C04, C57, C69, D28). Their scripts and data are not committed.

Absolute local paths were replaced with placeholders in [common.txt](common.txt) (the shared research brief) and in [run_check_d14.sh](tools/run_check_d14.sh).

To re-run the D14 checks, run them from this directory:

```sh
PYTHON=python tools/run_check_d14.sh
python tools/check_d14_two_face.py --nrand 80 --seed 11
python tools/check_a146_structure.py r8   # A146
python tools/check_a146_structure.py r9   # A164
python tools/check_c98_modular.py
```

The two-face check reached 9.2 GB peak RSS with the arguments above. The other checks stay below 1 GB.
