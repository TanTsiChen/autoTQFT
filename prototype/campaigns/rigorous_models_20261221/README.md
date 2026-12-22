# Rigorous microscopic models for complex categories (2026-12-21)

Claim-scoped research records from an external research campaign. It searched
for almost-rigorous, Kitaev-grade lattice models whose emergent category goes
beyond the usual abelian and weakly integral cases. Four research threads (A–D)
ran with `gpt-6.3-astra` at maximal reasoning effort through the Codex CLI. A
separate novelty checker (NOV) and the referees (REF, REF2–REF7) ran with the
same model. Each thread was asked to make no numerical claims. The main workflow
then re-checked selected statements independently, from the text of the
write-ups. From 2026-12-22 the threads worked under a physical filter: at most
six sites per cell (eight with a reason), local dimension at most four, and
interactions of a recognizable physical form with a named platform. C138 was
found before that filter; A237, A265 and D187 were found under it.

This directory commits eight results:

| Model | Category | Size per cell | Claim | Gap lower bound |
|---|---|---|---|---|
| A23 / A59, Z(Fib) ([write-up](A/FLAGSHIP_A23.md)) | doubled Fibonacci, not weakly integral | 22 ququarts (A59); 25 sites (original A23) | exact, full ground space on the periodic tensor product, frustration-free grouped one- and two-site terms | J/2,971,184 (A59); J/792,620 (A23) |
| D14 / D17, Z(H3) ([write-up](D/FLAGSHIP_D.md)) | Drinfeld centre of the Haagerup H3 fusion category, rank 12 | 168 ququarts and 1 qutrit | exact, twelve-dimensional zero space, one- and two-site terms | J/14,497,091 (D14); J/1,056,190,866 (D17, individually minimized projectors) |
| A146 / A164, Z(Fib) from qubits ([A146](A/FLAGSHIP_DIM.md), [A164](A/FLAGSHIP_DIM2.md)) | doubled Fibonacci | 351 qubits, 2,705 pairs (A146); 127 qubits, 1,050 pairs (A164) | exact four-dimensional torus zero space for both lengths ≥ 10, grouped frustration-free one- and two-qubit terms | J/97,147 ≤ Δ ≤ J/25,325 (A146); J/89,962 ≤ Δ ≤ J/9,269 (A164) |
| C98, gauged Ising cube ([write-up](C/FLAGSHIP_C9x.md)) | Z₃ cyclic permutation orbifold of Ising³: rank 35, prime, c = 3/2, fusion multiplicity two | 18 ququarts and 6 qutrits, support ≤ 3 | 35-state band of width ≤ 16JL·4^(1−L) on tilted tori (L,L), (L,−L), L ≥ 12, gap in the full Hilbert space | > J/240 above the band |
| C138, three-site singlet magnet ([write-up](C/FLAGSHIP_C13x.md)) | doubled Fibonacci, not weakly integral | 9 qutrits and 6 ququarts; real orthogonal projectors on ≤ 3 sites with coefficients J and 3J | exact four-dimensional torus ground space; a bounded-depth local unitary identifies the ground projector with the Fibonacci string-net projector | 451J/10000 |
| A237, Ising-selected spin–orbital sheets ([write-up](A/FLAGSHIP_PHYS.md)) | Ising⊠Ising of one chirality, selected by an Ising order: rank 9, L1 by product | 2 sites: one spin–orbital quartet and one Ising spin; couplings J and J/4 | exact in Kitaev's sense: free-Majorana reduction in a static gauge background; 18 low states (9 per Ising vacuum) | > 39J/500 for 4 ∣ L, L ≥ 84 |
| A265 / A266, six-ion exchange-gauged Ising bilayer ([write-up](A/FLAGSHIP_PHYS3.md)) | prime Z₂ exchange gauging of two same-handed Ising layers: rank 15, FPdim 64, c = 1 | 6 four-level ions; one- and two-ion terms with magnitudes D, t, j, 2j | R1: perturbation theory at order K = 4 (A265) or K = 2 (A266), plus a full-space stability proof at a fixed small ratio λ = t/D; 15-state band of width O(L^−∞) | > Dλ⁴/8000 (A265) on large tori with 4 ∣ L |
| D187, four-hexon exchange gauging ([write-up](D/FLAGSHIP_PHYS4.md)) | the same prime rank-15 order as A265 | 4 hexons (four-state Majorana islands) per doubled cell; 47 four-island ring contacts, 35 pairs and 2 fields | exact (R0) in Kitaev's sense: exact local Gauss law and a free-Majorana band | > 111J/2000 for 4 ∣ L, L ≥ 52, 5/8 ≤ m ≤ 11/8, J/8 ≤ D ≤ J (> J/12 at m = 1) |

These records are research findings. They are not complete-category products.
For C138, A265 and D187 the thread ran the frozen exact category verifier on the
*target* category's N/F/R data. It returned PROVED
([C138](C/results/r10/c138_nfr.txt), [A265](A/results/phys3_verify.log),
[D187](D/results/r11/d11_nfr.log)). That proves the abstract braided data. It
does not prove that the lattice phase realizes them. No identity stage was run.
No claim here is a release, admission or novelty authority.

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

**C138 (thread C, round 10).**
- [check_c138_terms.py](tools/check_c138_terms.py) decodes the 23 term templates of [c138_terms.json](C/results/r10/c138_terms.json) independently. Every template is an exact real orthogonal projector on at most three sites of dimension at most four, with ranks 3–13 and penalty ratio 3. The projector identities P = Pᵀ and P² = P are checked exactly in sympy, modulo t⁴ + t² − 1 ([log](tools/check_c138_terms.log)).
- Referee REF4 found the headline SOUND ([REFEREE_C138.md](REF4/REFEREE_C138.md)): the four-state vacuum, the gap ≥ 451J/10000 and the Z(Fib) identification. It found one false microscopic reading in §3: a single corner selection was described where another face's edge test applies. The eight-selection sum in Eq. (4) still commutes.
- The main workflow did not re-derive the face identity, the vacuum count or the gap. The engineered three-spin singlet selection (§7) has no known native material.

**A237 (thread A, redirected round 12).**
- [check_a237_fluxes.py](tools/check_a237_fluxes.py) decodes the literal Pauli table [phys_model.json](A/results/phys_model.json). It uses exact symplectic Pauli arithmetic on 8×8 tori and builds no many-body matrix. The checks cover the cell size (2 sites, 6 two-site lines, 2 couplings) and the on-site Clifford algebra. Every centre spin and every claimed square loop commutes exactly with all 384 terms. Both compass lines factor as Majorana bilinears.
- Two adverse controls fail as required. A flipped bond sign gives Schmidt rank 2, and a wrong port gives 128 loop failures. Loop conservation alone depends only on supports, so a sign flip is not a control for it ([log](tools/check_a237_fluxes.log)).
- Referee REF5 found A237 SOUND ([REFEREE_A237.md](REF5/REFEREE_A237.md)) and reproduced the exact moments on a 2×4-cell instance. The passage from the gauged band to braided anyons uses the same physical input as Kitaev 2006 (§7 of the write-up).
- The main workflow did not re-derive the free-fermion spectrum or the gap.

**A265 / A266 (thread A, round 14).**
- [check_a265_gauss.py](tools/check_a265_gauss.py) decodes the literal 46-row table [phys3_pairs.json](A/results/phys3_pairs.json). It builds the Gauss unitaries as qubit permutations times Paulis and conjugates the Hamiltonian exactly over Q(√2) on a 4×4 torus, with 1,184 monomials. Every Gauss unitary maps each scale group (D, t, j) to itself. Removing the face unitaries or the sheet swap gives 16 failures each, as required ([log](tools/check_a265_gauss.log)).
- Referee REF6 found all six audited items SOUND, and A266 sound ([REFEREE_A265.md](REF6/REFEREE_A265.md)).
- Scope limit: the result holds for a fixed, sufficiently small λ. [WINDOW_PHYS3.md](A/WINDOW_PHYS3.md) makes that threshold explicit, and the value it gives is far too small to use. No moderate-ratio statement is made.
- The write-up depends on A252 ([FLAGSHIP_PHYS2.md](A/FLAGSHIP_PHYS2.md)), which is committed as a dependency and was not refereed separately. The main workflow did not re-derive the fourth-order coefficients, the disk estimates or the gap.

**D187 (thread D, round 11).**
- [check_d187_gauss.py](tools/check_d187_gauss.py) uses exact Majorana algebra on a 4×4 torus of doubled cells: six Majoranas per island, parity reduction to degree ≤ 2, Gaussian-rational coefficients. The data are [d187.json](D/results/r11/d187.json).
  - The literal star rows of each vertex sum exactly to −J G_v.
  - All 16 Gauss operators G_v and all 32 midpoint operators commute exactly with every row family and with each other.
  - Two adverse controls fail as required: 48 and 32 failures ([log](tools/check_d187_gauss.log)).
- Referee REF7 found all five audited items SOUND ([REFEREE_D187.md](REF7/REFEREE_D187.md)). It reconstructed the bound 111J/2000 with [check_prices.py](REF7/check_prices.py) and the ribbon data with [check_ribbons.py](REF7/check_ribbons.py).
- Hardware scope: 117 weak links per cell, and the device assumptions in §7 matter. Majorana-box hardware of this kind has not been demonstrated.
- The write-up builds on D165–D169 ([FLAGSHIP_PHYS3.md](D/FLAGSHIP_PHYS3.md)), A252 and the C57 presentation ([FLAGSHIP_C57.md](C/FLAGSHIP_C57.md), checked by [check_c57_modular.py](tools/check_c57_modular.py)). These are committed as dependencies. The main workflow did not re-derive the free-Majorana gap.

**Novelty.** NOV gave all eight models the verdict "novel with caveats" ([REPORT.md](NOV/REPORT.md) §§1, 5, 17, 19, 27, 29, 34, 35; [candidate cards](NOV/candidates)). The closest prior works it named for the four new models are:
- C138: Liu–Zhao 2609.28120.
- A237: Bachmann–Goller–Porta 2611.14658.
- A265: Teo–Hu 2107.07242, who propose the same rank-15 orbifold with interacting wires and a mean-field gap.
- D187: no external exact solution; its internal parent is A252 Eq. (10).

For the first four models, note the following. For C98 the verdict covers the lattice realization and its proved band gap. The orbifold order itself is known, and a claim of obtaining it by gauging alone would be INCREMENTAL relative to thread C's own C83. For A23 and D14 it found no prior exact two-body Hamiltonian with a Levin–Wen ground space and a proved gap; for A146 the closest work is Ocko–Yoshida 1107.2697 (abelian, larger local dimension). The caveats name the closest prior work: perturbative two-body constructions, commuting two-local no-go theorems, and frustration-free non-commuting Levin–Wen models. That literature search was broad, but it is not exhaustive.

**Nonclaims.**
- No experimental proposal and no claim of physical naturalness beyond the stated locality. The platform paragraphs of A237, A265 and D187 (spin–orbital materials, trapped ions, Majorana boxes) are prescriptions for ideal couplings, without device tolerances.
- The gap bounds are rigorous lower bounds, not estimates of the true gap. §14 of the A write-up gives upper bounds.
- The stability statement ([WALK_STABILITY.md](A/WALK_STABILITY.md)) and the coefficient-selection theorem (§16) are separate results with their own premises.

## Layout and what is not committed

The directory keeps the campaign's relative layout (`A/`, `B/`, `C/`, `D/`, `REF/`, `REF2/`–`REF7/`, `NOV/`, `tools/`), so links between the committed files resolve.

Some files are referenced but not committed:
- Literature text caches (`refs/`, `references/`, `litcache/`) are not committed.
- One failed-launch log of A252 (`A/results/phys2_guard_path_attempt.log`) is not committed. It contains local paths and has no scientific content.
- REF4 and REF5 also refereed B178 and D156; those reports and models are not committed.
- The thread logs (`A/MODEL.md`, `D/MODEL.md`), the novelty reports and some write-ups also link to later-round results, other flagships and their scripts. Those remain in the external campaign workspace.
- Cached literature PDFs are not committed.
- The thread replays (`A/scripts/r8_run.zsh`, `A/scripts/r9_run.zsh`, `C/scripts/r7_replay.sh`, `C/scripts/r10_replay.sh`, `A/scripts/phys_run.zsh`, `A/scripts/phys3_run.zsh`, `D/scripts/d11_run.zsh`) source a machine-local `../theory.env` that is not committed. Literature fetchers that need network access are not committed either. The C98 F table is stored as [c98_f.json](C/results/r7/c98_f.json) (coefficient alphabet) plus the binary index stream [c98_f.u16](C/results/r7/c98_f.u16).
- [CHECKS.md](tools/CHECKS.md) also records checks of uncommitted models (C04, C69, C113, D28, D53, B141, B161, D156, A290). Their scripts and data are not committed. C57 is now committed as a dependency of A265 and D187.

Two write-ups are committed without their scripts and results. They are [D/FLAGSHIP_PHYS.md](D/FLAGSHIP_PHYS.md) and [C/FLAGSHIP_PHYS2.md](C/FLAGSHIP_PHYS2.md), kept only for the separation-of-fast-terms lemmas (§5) that A265 cites. Their internal links do not resolve here.

Absolute local paths were replaced with placeholders in [common.txt](common.txt) (the shared research brief) and in [run_check_d14.sh](tools/run_check_d14.sh).

To re-run the D14 checks, run them from this directory:

```sh
PYTHON=python tools/run_check_d14.sh
python tools/check_d14_two_face.py --nrand 80 --seed 11
python tools/check_a146_structure.py r8   # A146
python tools/check_a146_structure.py r9   # A164
python tools/check_c98_modular.py
python tools/check_c138_terms.py
python tools/check_a237_fluxes.py
python tools/check_a265_gauss.py
python tools/check_c57_modular.py
python tools/check_d187_gauss.py      # about 100 s
```

The two-face check reached 9.2 GB peak RSS with the arguments above. The other checks stay below 1 GB. The last five passed when run from this directory on 2026-12-22, each below 100 MB RSS.
