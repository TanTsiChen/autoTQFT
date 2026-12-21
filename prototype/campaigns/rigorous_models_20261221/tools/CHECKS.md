# Main-workflow independent checks (written from the threads' text, not their code)

| When | Target | Check | Result |
|---|---|---|---|
| 2026-12-21 09:53 | B card 05 | ordered energy-denominator sum over 720 corner orderings = 63/8; alpha = t^4; r = e^{±3πi/5} | pass (corner-product identity not re-derived) |
| 2026-12-21 10:53 | B24 H3 F-symbols (B/results/r2/h3.json) | own pentagon checker, 1431 entries, 46,494 equations | pass, max residual 2.3e-41 at 40 digits |
| 2026-12-21 12:14 | A23 eq. (4) (FLAGSHIP_A23.md §§2–3) | tools/check_a23_identity4.py: 36-gate logical flux circuit rebuilt from §2; K0 R Qv = P_net⊗|0><0| for all 64 exterior words and all spare words; X Hermitian, X^2 = I+X, P_net projector, [R,K0]=0 | pass, max residual 1.4e-16 (binary64); adverse wrong-F and dropped-gate variants fail (1e-1, 5.7e-1); 186 s, 0.75 GB |
| 2026-12-21 12:15 | A23/A43/A46 gap constants (eq. 6, §7 table) | exact Fraction re-evaluation of rho, delta, p, gamma, g1, g2, C' | all six stated constants reproduced |
| 2026-12-21 12:18 | A23 coefficient file (A/results/r3_a23_terms.json) | tools/check_a23_terms_file.py: physical V = Σ hop D/√2 composed along the file's tree route 0→62 (59 positions, 36 data steps); label-62 tests pulled back, label-4 tests as K0; compared with P_net⊗\|0><0\| for all 64 exterior words | pass, residual 4.2e-15, path unitarity 8e-15; 127 s, 0.87 GB |
| 2026-12-21 12:19 | A23 eq. (5) ingredients | range of K0 R K0 inside the vertex-5 rule Q5 (64 exterior words); vertex-branch transpositions (12),(01),(01) + test h≠1 fail exactly on h+a0+b0=1 for clean input (by hand) | pass, residual 3.7e-17 |
| 2026-12-21 12:21 | A43 (§6) | tools/check_a43_rows.py: circuit rebuilt (step 7 of list 4 deleted, B', b4 logical test); (1-K0)R K0 = 0 and K0 R43 K0 = K0 R23 K0; rank 8 per exterior word; two-pass row-span table (illegal even patterns surviving) | pass: pass 1 {0:001; 2,4: all}, pass 2 {0:001; 2:none; 4:100} exactly as claimed (left tuple rotation); mirror rotation gives {2:100; 4:none}, also closing the argument. 7 s, 0.29 GB |
| 2026-12-21 12:27 | A23 eq. (3) on two faces | tools/check_a23_two_face.py: X1, X2 on adjacent hexagons sharing b0 (7,985 admissible configurations of 19 edges) | pass: Hermitian, X^2 = 1+X, [X1,X2] = 1.1e-16; adverse reflection F(0.7) fails all (~0.5) |
| 2026-12-21 12:31 | A23 §4 Proof II step 2 (general lemma D*^2 ≥ (1−δ)D*) | tools/check_proofII_lemma.py: 400 random conflict graphs (3–10 choices) + a 3-cell model-like instance with A23 weights | holds in every case, min margin 0.12; unique zero mode. Toy-instance sanity test of a lemma, not evidence about the model's gap |
| 2026-12-21 12:40 | C04 eq. (1) gauge structure (C/FLAGSHIP_C04.md §1) | tools/check_c04_gauge.py: exact Pauli algebra on a 3x3 torus; 27 Gauss operators vs 45 H terms (summed T field) and each other; G^2 = 1 | pass, 0 nonzero commutators; adverse G_A without its y flip fails. Novelty (quick search): D(D4) from gauging layer swap of bilayer toric code is known (Prem–Williamson SciPost Phys. 7, 068 (2019); Teo–Hughes–Fradkin 1503.06812); the exactly solved Kitaev-honeycomb bilayer version with a whole-ray gap proof was not found |
| 2026-12-21 12:41 | A43 round-4 gap, eq. (9) of FLAGSHIP_A23 §10 | own Fraction evaluation of c, β, G, B, h, d_v and (9) from the §10 definitions (path tree, stem 1/3, A46 ratio 1, tests at 4 and 56, a0=18, W=1) | pass: c=13444/9, β=520/873, h=81376880/43046721, d=3989/46629, inverse gaps 2,971,183.3 (A43+A46) and 11,550,823.6 (A43), matching J/2,971,184 and J/11,550,824. Inequalities (7)–(8) themselves were audited by REF, not by me |
| 2026-12-21 12:33 | Referee REF (independent codex) on A23/A43 | REF/REFEREE_A23.md | core claims SOUND (two-body expansion, grouped FF, rank-4 kernel, uniform gap, Z(Fib) identification, §10 argument); ERROR only for the unqualified "termwise pair frustration-free" wording (A58, acknowledged in the flagship) |

Not re-derived by the main workflow (but audited as SOUND by REF, 12:33): the
global transport/clock argument of §3, Proofs I/II of §4 (read, not re-derived), the exact (field) version of the A43 elimination and its coefficient bounds b*, c1, c2 .

## Main-workflow novelty notes for A23 (12:19, quick web search, not exhaustive)
- No prior exact (non-perturbative) two-body Hamiltonian with Levin–Wen/Fibonacci ground space found.
- Commuting 2-local no-gos do not apply: Bravyi–Vyalyi (quant-ph/0308021, commuting 2-local => trivial),
  Marvian–Lidar arXiv:1410.5487 ("two-local is too local", commuting). A23 is frustration-free but NON-commuting.
- Two-body frustration-free graph-state trade-offs (arXiv:1403.2402) concern unique ground states; A23 has a degenerate
  topological ground space and a proved gap, so no contradiction, but the positioning must be explained.
- Perturbative two-body: Brell et al. arXiv:1011.1942 (quantum doubles), Brell–Bartlett–Doherty arXiv:1407.4829 (double
  semion PEPS), Eck–Fendley arXiv:2408.04006 (Fibonacci, 4th order).
- Liu–Zhao arXiv:2609.28120: frustration-free non-commuting Levin–Wen-type models (not two-body; no gap claim seen in abstract).
- 13:25 addendum: exact two-spin parent Hamiltonians for non-Abelian CHIRAL lattice states incl. Z_k Read–Rezayi (Kapit–Simon
  1307.3485; Ji–Wang 2605.13978; Shen–Ji–Wang 2611.24935; Ji–Zhang 2609.25585) have Gaussian-range exchange and numerical gaps only.
  A23's distinguishing conjunction: strictly finite range + proved uniform gap + exact full ground space, doubled (non-chiral) order.

## D14 (thread D, exact two-body Z(H3)) — main-workflow checks, 2026-12-21

| When | Target | Check | Result |
|---|---|---|---|
| 2026-12-21 17:33 | D14 gap constant (FLAGSHIP_D §3, A23 Eq. (9)) | own Fraction evaluation: linear clock 0..450, r_t=1/3 for t≤4, thresholds 1,3,5, tests at 5/25/450 (anchor and tip orthogonal → max, corner added), a0=1, W=2 | pass: rho=422/2187, beta=4336/7827, c=24345449/243, h=170468002639/94143178827, costs 122741/261861/3407286, D0=3669147, inverse gap 14,497,090.5 → J/14,497,091 exactly as claimed |
| 2026-12-21 17:55 | D14 single-face identity (MODEL eq. (3)) from the LITERAL contacts.json | tools/check_d14_contacts.py: V_t = M_c + M_k from contacts (286 controlled transitions, unitary, exterior contacts diagonal and never targets, 19 failure projectors); one-site frames inferred and re-unitarized (polar), so represented gates are exactly sparse (round-off < 1e-14, genuine entries > 0.1); Π U^†SU Π vs P_net (MODEL eq. (1), logical b_j/a_j duals) from B's h3.json; rank P_net vs dim Hom(1,⊗a) from fusion rules | pass on 1,059 exterior words (all 729 all-noninvertible words incl. ranks 36/37, 300 random, 30 dirty-spare): max residual 1.34e-14, P_net projector 2.7e-16, rank = Hom in every word; first-corner pullback K U25^†MU25 K = K(1−Q0) exact on all 16 a0 states; one word (all-ρ) over ALL 46,656 clean inputs: dirty leakage 0, range of KRK inside Q5; 929 s, 1.08 GB |
| 2026-12-21 18:00 | adverse controls for the above | one target rotated 0.05 rad (t=224); one controlled transition dropped (t=318); labels without the stated duals | fail as required: 1.5e-3, 3.1e-2, 9.3e-2 |
| 2026-12-21 17:50– | D14 neighbouring plaquettes (MODEL §1 geometry/orientation) | tools/check_d14_two_face.py: two faces sharing b5/b2, 19 edges, both views of shared vertices; P_0, P_1 Hermitian idempotent, [P_0,P_1]=0 and [X_s^(0),X_t^(1)]=0 for all s,t | pass so far (25 words, 138,357 configurations, ≤ 2e-16, view mismatches 0; run continuing); adverse undualized face-1 labels: X leaves the admissible space |

Not re-derived by the main workflow: the sector/charge argument and the global unitary of FLAGSHIP_D §§1–3, the data inequality (8) and the extensive bound; these go to the referee REF2.

## C57 (thread C round 4, chiral star lattice with dynamical sheet exchange) — main-workflow checks

| When | Target | Check | Result |
|---|---|---|---|
| 2026-12-21 18:14 | C57 emergent theory (C/results/r4/c57_nfr.json; FLAGSHIP_C57 F5) | tools/check_c57_modular.py: from N and R only (field x^32+1, root e^{iπ/32}): PF dims, θ_a = Σ (d_c/d_a) R^{aa}_c, S from N and θ; modularity; Gauss sum; (d,h) vs the c=1 orbifold U(1)_16/Z2 | pass: D²=64, c = 1 mod 8, S symmetric unitary, S²=C, (ST)³=p S² (≤ 9e-15); (d,h) multiset = U(1)_16/Z2 (4 bosons, h=k²/32 k=1..7 at d=2, h=1/16,9/16 twice at d=√8); |F^{aa*a}_a[1,1]| = 1/d_a. Modular-data identification only; the microscopic spectral/gap theorem (L ≥ 2^3400 thermodynamic statement) was not re-derived |
| 2026-12-21 18:17 | D14 two-face run, final | tools/check_d14_two_face.py --nrand 80 (seed 11) + 20 all-noninvertible words | pass: 71 words, 398,655 admissible configurations, Hermitian/idempotent/[P0,P1]/[X_s,X_t] ≤ 2.6e-16, 0 view mismatches; 29 words SKIPPED (explicitly) above 40,000 configurations; adverse undualized labels fail. NOTE: peak RSS 9.2 GB (exceeded the 1.5 GB guideline; no guard pause, 9–12 GB were free) — rerun larger words only with a sparse key index |
| 2026-12-21 18:09 | Referee REF2 on D14/D17 | REF2/REFEREE_D14.md | SOUND on every item (sectors and locality, transport incl. nondiagonal boundary control at t=22 handled by exclusion, data bounds a0=1 W=2 E≤7ΣS, A23 §10 applicability, phase/rank 12, D17 gap independently J/1,056,190,866); wording fix: "all their controls" → "on shared exterior wires" |

## D28 (thread D round 2, Z(½E6) with multiplicity) — main-workflow checks

| When | Target | Check | Result |
|---|---|---|---|
| 2026-12-21 19:08 | D28 gap constant (FLAGSHIP_D2 §4) | own Fraction evaluation of A23 Eq. (9) for the 810-position path, r_t=1/5 for t≤3, thresholds 1,3,5, readouts (5,17,19,21,49,50,52,809) all orthogonal (a0=W=1, D0 = max) | pass: ρ=1457/15625, tails (1457,807,805)/15625, β=341/949, c=203789757/625, h, G, B and all eight d_v reproduced; inverse gap 30,099,993.5 → J/30,099,994 |
Not yet re-checked by the main workflow: the D28 contact-file identity (multiplicity registers) and THEOREM_COMPILER.md; A's FLAGSHIP_WW.md; B's FLAGSHIP_NATIVE.md.

## C69 (thread C round 5, exactly solvable D(C2×A4) with multiplicity) — main-workflow checks

| When | Target | Check | Result |
|---|---|---|---|
| 2026-12-21 20:14 | C69 emergent theory (C/results/r5/c69_nfr.json, 286 MB; FLAGSHIP_C69) | tools/check_c69_modular.py: N and R sections only (F not loaded, 0.33 GB): PF dims, θ from multiplicity traces of R^{aa}_c, S, modular relations, Verlinde diagonalization of all 56 fusion matrices, (d,h) vs D(Z2)⊠D(A4) from group theory | pass: rank 56, D²=576, c=0 mod 8, S symmetric unitary, S²=C, (ST)³=pS², Verlinde ≤ 1.0e-14; (d,h) multiset = D(Z2)⊠D(A4); max N = 2 (368 triples), the three dimension-3 electric bosons have N_aa^a = 2. Modular-data level only; the Majorana solution, the 14-state invariant block and the gap 2^-30 J λ^4 were not re-derived |
