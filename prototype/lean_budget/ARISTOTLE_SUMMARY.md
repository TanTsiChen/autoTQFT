# Summary of changes for run 0efb990c-48cd-44dc-a23d-242669ce2a14
`budget_core_N_ge_five` is still unproved. Its two `sorry`s are unchanged and are still the only ones in the project. (6,4) is not excluded: some character branches survive every equation I could apply exactly, so there was nothing to wire into the theorem (task 2). The full `lake build` succeeds. The new Lean files depend only on `propext`, `Classical.choice` and `Quot.sound`, and no existing statement or definition was changed.

**Task 1: all 24 character branches of Z/6 + 24 (k = 4).** These are 14 branches with ε = +1 and 10 with ε = −1. The integrated identities are encoded as `NormSystem` in `IntegratedBranch.lean`: the selection rule, the label symmetries from (p1), (p7), (p8) and (p9), and the integrated (p4) and (p5) with \(6t^2+24t-1=0\), where \(t=1/d\).
- **10 branches are excluded by the integrated identities alone** (`IntegratedBranchZ6K4Lin.lean`). This holds over ℂ with no positivity: each proof forces a rational value of t, which is impossible.
  - The ε = +1 branches are (0,0,1,5), (3,3,2,4), (1,5,1,5), (1,5,2,4) and (2,4,2,4).
  - The ε = −1 branches are (0,0,1,5), (1,5,1,5), (1,5,2,4), (2,4,2,4) and (2,4,3,3).
  - The ε = +1 branch (1,5,2,4), the one excluded earlier (`ROUTE_codex3.md`, `z6_branch_false`), is one of these.
- **4 more are excluded with positivity**, i.e. in the C* setting (`IntegratedBranchZ6K4Pos.lean`): ε = +1 with (0,0,0,3), (0,3,3,3), (0,3,1,5) and (0,3,2,4). Without positivity these four do have solutions.
- **10 branches survive**, each with an explicit non-negative solution (`IntegratedBranchZ6K4Surv.lean`). Shifting every character by 3 leaves the equations unchanged, and up to that shift they form 6 classes: ε = ±1 with characters (0,0,0,0), (0,0,3,3) or (0,0,2,4).
- **Rotation phases (script, not formalized).** I also ran an exact LP using per-element norms, support constraints, a Fourier eigenspace bound and an uncertainty bound. It excludes some rotation phases of the (0,0,2,4) classes; every other phase survives. Its input bounds come from floating point and are rounded up.
- **Quadratic relations (numerical, not a proof).** The linear part of Izumi's system, including the trace condition (p2), is consistent for every surviving choice of bicharacter and rotation phases (186 cases). A numerical search of the quadratic relations (p4) and (p5) over all 186 cases found no solution: the smallest residual was 0.27, and deeper reruns on four cases converged to the same local minima.

**Task 3: candidate or not.** Six classes survive every linear or positivity identity used, so a proof has to use the quadratic or cubic relations on them, and I found no such argument. The numerical search gives no evidence for a k ≥ 3 near-group candidate at (6,4), but it is not a proof that none exists. For (5,8), a script check (not formalized) leaves 10 of 30 branches surviving the integrated identities.

**Calibration.** Z/3 + 6 satisfies every equation used.
- `IntegratedBranchZ3Calib.lean` keeps Izumi's Case I, which contains the actual Z/3 + 6 categories, and also Case II. It excludes only Case IV.
- The numerical solver recovers Z/3 + 6 with residual \(3.6\times10^{-15}\), and the cubic equation (p10) holds to \(1.8\times10^{-15}\). It finds nothing in Case II, which agrees with Izumi.

**Limitation.** These Lean results are statements about Izumi's equations. The step from an actual realization to Izumi's coordinates is not formalized.

The full table and method are in `Z6K4_BRANCHES.md`, `BUDGET_STATUS.md` has a new top section for this round, and the scripts and logs are in `scripts/` and `scripts/results/`. The Properties table has five new entries: the definition `NormSystem` and four proved results. `budget_core_N_ge_five` stays in progress.

# Summary of changes for run b47fca45-fa85-48ad-9bfc-6d25d237385d
`budget_core_N_ge_five` is still unproved. Both of its `sorry`s are still in place: pointed `K` outside \(N\equiv 2 \pmod 3,\ 3\mid k\), and non-pointed `K`. They are the only `sorry`s left in the project. The full `lake build` succeeds. The new results depend only on `propext`, `Classical.choice` and `Quot.sound`, and no existing statement or definition was changed. I did not work further on the ν_p generalization.

**Task 1: non-pointed `K ≃ Rep(G)`.** The assumption "`K` is tensor equivalent to `Rep(G)`" is the structure `IntegralRepEquiv`, which I added last round and left unchanged.
- **New supporting files:**
  - `CatFiber.lean`: fiber functors on a monoidal linear category, how they carry over along a tensor equivalence, and the braiding of `Rep(G)` moved onto `K`.
  - `AbsorptionCatFiber.lean`: the two absorption functors \(Y\mapsto \mathrm{Hom}(X, Y\otimes X)\) and \(Y\mapsto \mathrm{Hom}(X, X\otimes Y)\) are fiber functors on `K`.
  - `CoendSymm.lean`: `coend_comm_of_symm`. If both absorption functors are symmetric for the same braiding, the coend algebra is commutative.
- **Galois characters:**
  - `exists_galChar_of_card_six` covers groups of order 6.
  - `GaloisCharCyclic.lean` (`exists_galChar_of_cyclic4`) covers groups of order 8 or 12 whose subgroups of order 4 are all cyclic. It relies on `M2Automorphism.lean` and `GaloisBlocks.lean`.
- **The general exclusion:** `no_integralRepEquiv_of_galChar` in `RepS3Exclusion.lean`. If `G` is nonabelian and every fiber functor on `Rep(G)` has a Galois character, then `K ≃ Rep(G)` is impossible. The proof goes through `budget_core_of_coend_comm`.
- **Proved:** `no_integralRepEquiv_S3` (and `no_integralRepEquiv_of_card_six`), plus `no_integralRepEquiv_Q8` and `no_integralRepEquiv_Dic3` in `RepQ8Dic3Exclusion.lean`.
- **Not proved: D₄ and A₄.** Both have a Klein four subgroup of central type, so `Rep(G)` has twisted fiber functors with no Galois character. If the absorption functors are twisted, the coend need not be commutative, and its degrees match those of `K`. So neither the commutativity criterion nor the degree-mismatch criterion applies, and I found no other invariant that rules these cases out.
- **General classification:** I did not formalize the classification of fiber functors by pairs \((H,[\psi])\). The proofs only need the existence of a Galois character, which I proved directly for the groups above.
- **Limitation:** these exclusions all assume an equivalence `K ≃ Rep(G)`. The hypotheses of `budget_core_N_ge_five` don't provide one, so the non-pointed `sorry` remains.

**Task 2: \(2f\mid M\).** This was finished last round as `CentreDataEven.conductor_doubling_dvd` in `QuadraticConductor.lean`, and is unchanged.

**Task 3: pointed (5,8) / (6,4) using the associator.** I did not attempt this. I derived no contradiction and did not check which `NGGroupOutSystem` equations are consistent for these cases.

**Calibration:** Z/3 + 6 (N = 3, k = 2) is still outside every exclusion. The new results require a nonabelian `G`, which a pointed `K` cannot have.

`BUDGET_STATUS.md` has a new section at the top describing this round, and the Properties table now lists the Q₈, Dic₃ and general exclusions as proved. All work is committed and pushed.

# Summary of changes for run 7e035088-7032-4dc2-84d0-be14af9c0de9
`budget_core_N_ge_five` is still not fully proved. Its proof in `Budget.lean` is now split into three cases. One case is proved: pointed `K` with \(N \equiv 2 \pmod 3\) and \(3 \mid k\). The other two cases are still `sorry`: pointed `K` with \(N \not\equiv 2 \pmod 3\) or \(3 \nmid k\), and non-pointed `K`. These two are the only `sorry`s left in the project. The full `lake build` succeeds. All new modules have no `sorry` and use only `propext`, `Classical.choice` and `Quot.sound`. No existing statement or definition was changed.

**Task 1(a), non-degeneracy (`hnondeg`).** The commutation pairing of the strand actions is, by definition, the Heisenberg bicharacter (`betaC_eq_betaM`). I proved it is symmetric and non-degenerate for every pointed spherical realization with irrational \(d\) (`NearGroupBetaSymm.lean`: `betaM_symm`, `betaM_nondeg`; `betaC_nondeg`).

**Task 1(b), the branch hypothesis (`hbranch`).**
- `ThirdRotationGeneral.lean` sets up the same algebraic data without the trivial-character assumption (`ThirdRot.GenData`). It proves a trace formula covering every character branch (`trace_form`) and the obstruction for \(N \equiv 2 \pmod 3\) (`false_of_two`).
- `ThirdRotationBlocks.lean` builds the canonical character blocks of the strand actions.
- `ThirdRotationAllBranch.lean` proves the unconditional theorem `no_pointed_of_two`: there is no pointed spherical realization with irrational \(d\), \(\kappa = Nk\), \(k > 0\), \(N \equiv 2 \pmod 3\) and \(3 \mid k\). It also proves `no_trivial_branch_of_two'`, the old conditional statement with both hypotheses discharged. `no_pointed_of_two` is the proved case in `budget_core_N_ge_five`.
- **\(N \equiv 1 \pmod 3\) constraints.** These are formalized as constraints, not exclusions:
  - the third indicator \(\nu_3(X)\) is \(0\) when \(3 \mid k\) and \(k\) when \(3 \nmid k\);
  - `pointed_one_blocks_zero`: when \(3 \mid k\), the three phases have equal multiplicities across the blocks;
  - `pointed_one_blocks_full`: when \(3 \nmid k\), every block trace is 1.
- **`second_moment_conductor_doubling`** (`ConductorDoubling.lean`): for \(k \ge 3\), \(M\) is even and \(2d - \kappa \in \mathbb{Q}(\zeta_M^2)\). The last step, from this field inclusion to \(2f \mid M\), is not formalized because it needs the conductor–discriminant theorem for quadratic fields.

**Task 2, non-pointed \(K \simeq \mathrm{Rep}(G)\).** `FiberFunctorFinite.lean` proves the finite and algebraic lemmas:
- `square_support_small_order`;
- nontrivial cyclic groups are not of central type;
- the order-four subgroup facts for \(S_3\), \(Q_8\), \(\mathrm{Dic}_3\), \(D_4\) and \(A_4\);
- invariance and uniqueness of the alternating form on \((\mathbb{Z}/2)^2\) (`v4_alternating_form_invariant`);
- `twist_cocommutative`, the algebraic core of invariant-twist cocommutativity;
- `commutative_degree_mismatch`.

The following are not formalized, so the non-pointed `sorry` remains:
- the classification of fiber functors on \(\mathrm{Rep}(G)\) by central-type pairs;
- building the idempotents \(e_\chi \otimes e_\eta\) inside \(\mathbb{C}[G \times G]\);
- identifying the coend algebra with \(H^*\);
- a hypothesis "\(K\) is tensor equivalent to \(\mathrm{Rep}(G)\)". The current realization interface cannot express it, so the five per-group theorems through `budget_core_of_coend_comm` are not stated.

**Task 3, calibration.** \(\mathbb{Z}/3 + 6\) has \(N = 3\). Every new exclusion assumes \(N \equiv 2 \pmod 3\), the \(N \equiv 1\) results are constraints only, and the fiber-functor lemmas concern only the five groups above. Nothing proved this round excludes \(\mathbb{Z}/3 + 6\).

`BUDGET_STATUS.md` has a new top section with full tables of what is proved and what remains. The Properties table is updated: the new results are marked proved, and `budget_core_N_ge_five` and the budget theorems that depend on it stay in progress. All work is committed and pushed.

# Summary of changes for run 87fb857e-20d4-4ef5-8d40-d653132527d7
`budget_core_N_ge_five` in `Budget.lean` is still open. It remains the only `sorry` in the project. This round added eight new library modules: `FrobeniusCongruence`, `UnitIndicatorGalois`, `OrderThreeTrace`, `ThirdRotationAlgebra`, `ThirdRotationCat`, `ThirdRotationBridge`, `NearGroupGroupOut` and `DegreeConsistency`. All of them build, contain no `sorry` and depend only on `propext`, `Classical.choice` and `Quot.sound`. No existing statement or definition was changed. The full build succeeds, and the new modules build without warnings.

**Task 1(a), the normal form without positivity.** The part of Izumi's normal form that the ν₃ argument uses is now a purely algebraic structure, `ThirdRot.Data` in `ThirdRotationAlgebra.lean`. Its main result, `Data.trace_w`, says that when \(3 \nmid |G|\), \(\mathrm{tr}\,w = (\sum r_i\omega^i)(\sum m_i\omega^i)\) with \(\sum r_i = |G|\), \(|G|\sum m_i = \dim W\), and the norm of \(\sum r_i\omega^i\) equal to 1. The proofs use only explicit inverse matrices and dual bases, never positivity or conjugation. The arithmetic consequences for the three residues of \(N\) mod 3 are also proved.

**Task 1(b), the ν₃ exclusion.** These steps are proved:
- \(\dim \mathrm{Hom}(1, X^3) = \kappa\).
- \(\nu_p(X) \in \{0, k\}\) for primes \(p \nmid N\).
- \(\nu_3(X) = k\) when \(N \equiv 2 \pmod 3\) and \(3 \mid k\).
- `no_thirdRot_data_of_two`: no such data can exist on \(\mathrm{Hom}(1, X^3)\) with the rotation as \(w\).
- `gam12_gam23_comm`: the commutation relation between the two group actions on \(\mathrm{Hom}(1, X^3)\), proved directly in the category.

Combining these gives `no_trivial_branch_of_two`. A spherical realization that is pointed, has irrational \(d\), \(\kappa = Nk\), \(k > 0\), \(N \equiv 2 \pmod 3\) and \(3 \mid k\) is impossible, **but only under two explicit assumptions**:
- (i) the commutation pairing is non-degenerate;
- (ii) the trivial-character branch condition holds.

I could not derive either assumption from the realization. Assumption (i) is genuinely needed, because the structure without it has trivial models. These steps were **not done**:
- exposing the \(N \equiv 1\) constraints for actual realizations;
- combining ν₃ with ν₂ and the centre twists to cover all \(k \ge 3\).

Z/3 + 6 has \(N = 3\), so it falls outside every hypothesis used and survives, as required.

**Task 2, group-output pentagons.** This is in `NearGroupGroupOut.lean`:
- \(F^{\rho\rho\rho}_g\) is a \(\kappa\times\kappa\) matrix with an explicit inverse, and \(F^{\rho h\rho}_g\) is included.
- The group-output pentagon and its variants with one group channel are proved.
- The new structure `NGGroupOutSystem` extends `NGDimSystem`, and `groupOutSystem_nonempty` proves that every realization yields a solution.

Pentagon components with group channels at both ends are not included, because the current interface lacks the pointed associator data they need.

**Task 3, non-pointed instances: not closed.** `degree_conditions_satisfiable` proves that whenever \(\kappa = Nk\), the coend degree conditions always have a solution. So the fusion rules plus these conditions alone cannot exclude Rep(S3), Rep(D4), Rep(Q8), Rep(A4) or Rep(Dic3). Rep(D4), Rep(Q8) and Rep(H8) also share fusion rules. Closing these cases needs more structure, such as commutativity of the coend algebra or a classification of fiber functors. They are therefore not wired into `budget_core_N_ge_five`.

`BUDGET_STATUS.md` has a new top section with item / Lean name / status tables. The Properties table now lists these six results as proved, and `budget_core_N_ge_five` stays in progress. All work is committed and pushed.

# Summary of changes for run e2b892f2-7c27-4fc7-94dd-473d109e5b4d
`budget_core_N_ge_five` in `Budget.lean` is still open. It is the project's only remaining `sorry`. Of your three tasks, the first is done except for the fiber-functor instances and exactness of ω; the other two did not advance.

Everything new builds, contains no `sorry`, and depends only on `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). No existing statement or definition was changed. The four new modules are added as library roots in the lakefile.

**Task 1 (the H\* link).** I did not build the identification with a Hopf algebra \(H^*\) by name. Instead I proved the properties you wanted directly for the coend algebra \(\mathcal A \subseteq \mathrm{End}(X\otimes X)\) from `CoendTrace`. These hold for every rank-one extension `X` with irrational `d`:
- **Semisimplicity and the regular trace** (`FrobeniusSemisimple.lean`, `CoendSemisimple.lean`):
  - An explicit basis and dual basis give \(\dim\mathcal A = N\) (`finrank_coendAlg`).
  - The regular trace is the normalized categorical trace, \(N\cdot\mathrm{tr} = d^2\cdot\chi_{\mathrm{reg}}\) (`regFun_eq`), i.e. \(s = \lambda\).
  - \(\mathcal A\) is semisimple (`coendSub_isSemisimple`).
  - Supporting algebra: a trace-form criterion for semisimplicity and a Wedderburn decomposition into a product of matrix algebras.
- **Degree matching** (`CoendDegrees.lean`, `coend_degree_matching`), with no extra hypotheses:
  - \(\mathcal A \cong \prod_j M_{n_j}(\mathbb C)\).
  - The blocks are in bijection with the simples \(c \ne X\), with \(n_{\sigma(c)} = N_{XX}^c\).
  - There are multiplicities \(b_j\) with \(N b_j = \kappa n_j\) and \(\sum_j n_j b_j = \kappa\). This is the "\(T \cong k\cdot\mathrm{reg}\), degree multisets match" statement.
- **Connection to the budget** (`false_of_coend_degree_mismatch`, `coend_comm_pointed`, and in budget form in `BudgetCoend.lean`):
  - `budget_core_of_coend_degree_mismatch`: a degree mismatch rules out the realization.
  - `budget_core_of_coend_comm`: a commutative coend algebra forces `K` to be pointed, so commutative \(\mathcal A\) with non-pointed `K` is impossible.
- **Not formalized:**
  - **Instances:** the fiber-functor classification for Rep(S3), Rep(D4), Rep(Q8), Rep(A4) and Rep(Dic3) (via central-type subgroups) is missing. For these `K`, the exclusion now comes down exactly to showing their coend algebra is commutative. Once that is shown, `budget_core_of_coend_comm` excludes them.
  - **Exactness of ω:** I did not prove it; this route never uses it.

**Task 2 (group-output pentagons).** Not advanced. These pentagons need new recoupling data (\(F^{\rho\rho\rho}_g\) and related) that the current near-group setup does not have, so `NGDimSystem` is unchanged.

**Task 3 (pointed core, k ≥ 3).** Still open; I found no contradiction. It was already proved earlier that ν₃ is a sum of κ cube roots of unity, but its expression in terms of F and the twist dictionary were not formalized.

`BUDGET_STATUS.md` has a new top section for this round. The Properties table has four new proved entries (coend semisimplicity, degree matching, and the two budget-form exclusions); `budget_core_N_ge_five` stays in progress. All work is committed and pushed.

# Summary of changes for run 826a79c3-b21b-49ff-b875-1360b49b96a4
`budget_core_N_ge_five` in `Budget.lean` is **still open**, and it is still the only `sorry` in the project. On front B, the nonlinear contradiction for the trivial-character branch with \(k \ge 3\) was not found, and no solution of the completed system was exhibited either. This round added seven new modules. All of them build, are in the lakefile roots, contain no `sorry`, and use only `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). No existing statement or definition was changed. The three consultant files are in the project root.

**Front A: non-pointed K**
- **A.1, fiber functor (`AbsorptionFiber.lean`):** for \(\omega(c) = \mathrm{Hom}(X, c \otimes X)\), the tensorator, its naturality, associativity and both unit laws are proved. So are strong monoidality as a linear isomorphism (`absMuEquiv`), faithfulness, and \(\dim \omega(c) = N_{XX}^c\). Exactness and full Hopf reconstruction are not formalized.
- **A.2, trace identity (`CoendTrace.lean`):** the categorical coend identity is proved on the coend algebra inside \(\mathrm{End}(X \otimes X)\): \(\sum_{c \ne X} N_{XX}^c\, \mathrm{tr}_c + d\, \mathrm{tr}_X = d^2 s\) (`coend_character_identity_general`).
  - **Not formalized:** identifying this algebra with \(H^*\) and its regular character, including semisimplicity.
  - **Proved (`NonPointedDegrees.lean`):** the irrationality splitting and the permutation-matrix lemma (if \(Mn = d\) and \(M^T d = n\), then \(M\) is a permutation and the degrees match).
- **A.3, obstruction criterion:** the general criterion is a Lean theorem (`no_trace_identity_of_degree_mismatch`): if the degree multisets differ, the trace identity has no solution for any \(k\). Instances are proved for `Rep(S3)`, `Rep(D4)`/`Rep(Q8)`, `Rep(A4)` and `Rep(Dic3)`. `Rep(D6)`-type degree data passes the criterion, so it is not excluded. These instances are proved at the level of the degree arithmetic only. Applying them to an actual \(K\) still needs the missing \(H^*\) link from A.2 and a classification of that \(K\)'s fiber functors, neither of which is formalized.
- **A.4, pointed Morita reduction (`RankOneReductions.lean`):** only the arithmetic is proved: the budget defect is preserved, and de-equivariantization forces \(N = a m^2\), \(\kappa = b m\). The categorical criterion (\(J_B\) simple ⇒ pointed dual) is not formalized.

**Front B: pointed K**
- **B.1, mixed pentagons (`NearGroupMixed2.lean`):** proved for every spherical realization:
  - the mixed pentagons \((\rho,g,\rho,\rho)\) and \((\rho,\rho,g,\rho)\);
  - the group-channel component of the all-\(\rho\) pentagon.
- **B.1, rigidity (`NearGroupDimension.lean`):** the Frobenius–Schur sign with \(\nu^2 = 1\), the zigzag identities, and \(P_{11} P'_{11} = d^{-2}\) are proved.
- **Completed system:** all of the above is collected in `NGDimSystem`, which adds \(d\), \(d^2 = N + \kappa d\) and the irrationality of \(d\). Every realization is proved to give a solution (`dimSystem_nonempty`).
- **Not done:** the pentagons with group output, which need new \(F^{\rho\rho\rho}_g\) data.
- **B.2, conditional result:** `budget_core_pointed_of_dim` (`BudgetNearGroup2.lean`) proves the pointed budget core *assuming* `NGDimSystem` has no solution for \(k \ge 3\), \(|G| \ge 5\), and \(|G|, k\) not both odd. That assumption is the open problem.
- **k = 1, 2 check:** every realization satisfies `NGDimSystem`, so the \(k = 2\) (\(\mathbb{Z}/3 + 6\)) and \(k = 1\) examples are automatically consistent with it. Since no contradiction was found, this check doesn't test anything yet.

**Exact frontier (now at the top of `BUDGET_STATUS.md`)**
- **Pointed K:** open exactly at the emptiness of `NGDimSystem` (plus the group-output pentagons).
- **Group-theoretical K with \(J_B\) simple:** reduces to the pointed case, but only the arithmetic of that reduction is formal.
- **Degree-mismatch types (`Rep(S3)`, `Rep(D4)`, `Rep(Q8)`, `Rep(A4)`, `Rep(Dic3)`):** excluded only once the \(H^*\) link is formalized.
- **`Rep(D6)`-type, other degree-compatible and non-group-theoretical K:** open, with no reduction.

The Properties table has these results marked proved, and `budget_core_N_ge_five` remains in progress.

# Summary of changes for run fc403eaf-36fb-4282-afe0-ad8efc4b8db5
`budget_core_N_ge_five` in `Budget.lean` is still open and is still the only `sorry` in the project. The main goal of Task 4, "the system with \(\dim E \ge 3\) and irrational \(d\) is empty", is not proved. As literally stated for the original `NGRecouplingSystem`, it is false: I give a counterexample below. As far as I know, whether near-group categories with \(k \ge 3\) exist is an open question in the literature.

All new files build and contain no `sorry`, and `#print axioms` shows only `propext`, `Classical.choice` and `Quot.sound`. No existing statement or definition was changed. The consultant's three files are in the project root. Seven new modules were added to the build: `NearGroupSwap`, `NearGroupRigid`, `HeisenbergAbstract`, `NearGroupHeisenberg`, `NearGroupIntegrated`, `NearGroupMixed`, `BudgetNearGroup`.

**Counterexample to the original system (`NearGroupSwap.lean`).** Take \(L\) to be the flip, \(P = P' = 1\) and \(Q = R = 0\). This satisfies every equation of `NGRecouplingSystem`, for every \(k\) (`nonempty_heisenberg`). So the system needs equations that involve the group channels.

**Task 1 (completing the system).**
- **Rigidity (`NearGroupRigid.lean`):** the unit-channel pairings \(Q_{1;ij}\) and \(R_{uv;1}\) are nondegenerate in every spherical realization (`Qc_one_nondeg`, `Rc_one_nondeg`). The extended system `NGRigidSystem` rules out the swap solution (`swap_not_rigid`).
- **Heisenberg compression (`HeisenbergAbstract.lean`, `NearGroupHeisenberg.lean`):** for irrational \(d\), \(T\) has a basis indexed by \(K \times \mathrm{Fin}\,k\) on which \(U(g)\) acts as the scaled shift. This gives `NGHeisenbergSystem`, with eq. (20) proved as `correction_compressed`.
- **Mixed pentagons (`NearGroupMixed.lean`):** the pentagons \((\rho,\rho,\rho,g)\) and \((g,\rho,\rho,\rho)\) are proved (`mixed_pentagon_rrrg`, `mixed_pentagon_grrr`), and the matrices \(W(g)\) and \(V(g)\) are nondegenerate. They are collected in `NGMixedSystem`.
- Every spherical realization with irrational \(d\) and \(\kappa = Nk\) yields a solution of `NGMixedSystem` (`mixedSystem_nonempty`).
- **Not done:** the pentagons \((\rho,g,\rho,\rho)\) and \((\rho,\rho,g,\rho)\), the pentagons with group outputs, and any rigidity equation relating the entries to \(d\) (such as \(P_{11}P'_{11} = d^{-2}\)).

**Task 2 (spherical Fourier/reflection identities): not done.**

**Task 3 (integrated identities, `NearGroupIntegrated.lean`).**
- For a rational linear system \(A v = b_0 + t\,b_1\) with irrational \(t\): it is contradictory exactly when some rational left null vector \(y\) of \(A\) has \((y\cdot b_0,\ y\cdot b_1) \ne 0\) (`integrated_dichotomy`, `integrated_certificate`).
- The (6,4) branch \((1,5,2,4)\) is formalized: the four diagonal equations force \(1/d = -2\), which contradicts \(d^2 = 24d + 6\) (`z6_branch_false`).
- **The trivial-character branch escapes:** for every \(k \ge 1\) and \(d > 0\) there is an explicit fully symmetric solution of both families of integrated diagonal equations. It is nonnegative when \(d \ge 3k\) (`trivial_branch_solution`). So the uniform scalar identity hoped for in Task 3 cannot exist in integrated linear form; excluding this branch needs nonlinear information.

**Task 4.** Only conditional reductions are proved: `budget_core_pointed_of_heisenberg` and `budget_core_pointed_of_mixed`. Each says that if no system exists with \(k \ge 3\), \(|G| \ge 5\), and \(|G|\) and \(k\) not both odd, then the pointed case of `budget_core_N_ge_five` holds. That hypothesis itself is open.

`BUDGET_STATUS.md` has a new top section for this round. The Properties table has new entries for the counterexample, the realization theorem, the integrated certificate, the (6,4) branch, the trivial-branch solution and the conditional reduction. All work is committed and pushed.

# Summary of changes for run 9b3e396b-c3e9-467b-b118-ec9adffb4f81
`budget_core_N_ge_five` in `Budget.lean` is still open. It is still the only `sorry` in the project. I finished tasks 1–3 and proved some partial identities for task 4. The bound itself is not proved: I did not show that the system has no solution when \(\dim E \ge 3\).

Every new file builds with `lake build`, contains no `sorry`, and uses only the standard axioms `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). No existing statement or definition was changed. `ROUTE_codex2.md` is in the project root. `BUDGET_STATUS.md` has a new top section for this round, and the new modules are added to the lakefile roots.

**Task 1: pointed K is abelian (`BudgetPointed.lean`).**
- `dimS_not_rational_of_kappa_eq`: if \(\kappa = Nk\) then \(d\) is irrational.
- `budget_pointed_comm`: under the hypotheses of `budget_core_N_ge_five`, a pointed integral part \(K\) is abelian. This applies the spherical Izumi theorem.
- `budget_pointed_gram`: the centre data then satisfy \(U^TU = NI + J\).

**Task 2: \(a_Z \le 2\) (`CentreInventory.lean`, `CentreDataEvenInventory.lean`).**
- `centre_simple_a_le_two`: \(a_Z \le 2\), and \(a_Z = 2\) forces \(N\,[FZ:X] = \kappa\), i.e. \(b_Z = k\). The proof is a direct adjunction argument: it builds idempotents \(P_k\) in \(\operatorname{End} I(g)\) from Izumi's characters.
- `centreDataEven_inventory_unconditional`: the `AbelianInventory` conclusion with its hypothesis removed.

**Task 3: the recoupling data, for every spherical realization of a near-group ring (`NearGroupPentagon.lean`, `NearGroupBeta.lean`, `NearGroupSystem.lean`).**
- **Bases:** fusion bases (`NGBasis`) always exist (`stdBasis`), and \(|J| = \kappa\).
- **Block \(F\):** \(F = (P\ Q;\ R\ L)\) and its full inverse, computed with \(\alpha^{-1}\). All eight block identities of \(F^{-1}F = 1\) and \(FF^{-1} = 1\) are proved.
- **`all_rho_pentagon`:** eq. (19) with the group-channel correction written as \(\sum_g Q\,U(g)\,R\).
- **The matrix \(U(g)\):** it is the matrix of \(\gamma_g^{-1}\) on \(T\), and after normalisation it multiplies like the group. \(U(1)\) is scalar with \(\operatorname{tr} U(1) = \kappa/\lambda_1\), and \(\operatorname{tr} U(g) = 0\) for \(g \ne 1\) when \(d\) is irrational.
- **Eq. (16), `charN_mul_betaM`:** \(\chi_k(g)\,\beta(g,k) = 1\), and `charN_mul_right` gives \(\chi_{xk}(g) = \chi_x(g)\chi_k(g)\), so the pairing is a bicharacter. In my normalisation the two mixed entries come out as inverses rather than equal, because the two mixed matrices are read in opposite directions.
- **`NGRecouplingSystem`:** packages these equations as plain complex numbers, and `recouplingSystem_nonempty` proves that every realization gives a solution. The remaining problem is therefore a precise algebraic statement. These are necessary conditions only: the other mixed pentagons are not included, so a solution of the system does not by itself give a category.
- **Not formalized:** the compressed Heisenberg form of (20).

**Task 4: partial identities.**
- `pentagon_contracted` (for realizations and in algebraic form): tracing (19) over \(w = \ell\) removes every group channel except the unit.
- `trace_inv_mul`: \(\operatorname{tr}(F^{-1}F) = |G| + \kappa^2\).
- `trace_U_one`: \(\operatorname{tr} U(1) = \kappa/c\) in the algebraic system.

The Properties table has new entries for the pentagon, the full inverse, eq. (16), the recoupling system, its realization theorem and the contracted pentagon. `budget_core_N_ge_five` and the results that depend on it remain in progress.

# Summary of changes for run fde47086-7abd-428a-b8ae-01fc4e0964a2
`budget_core_N_ge_five` in `Budget.lean` is still unproved and is still the only `sorry` in the project. No uniform contradiction was found for any infinite family, and no new \((N,k)\) pair was closed. The full `lake build` succeeds. The new theorems use only `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). No existing statement or definition was changed. `ROUTE_codex1.md` is in the project root, `BUDGET_STATUS.md` has a new top section with progress and the exact frontier, and the Properties table is current. All work is committed and pushed.

**What was proved, by step of the route:**
1. **Eq. (1), the induction Gram matrix** (`InductionGram.lean`, `RankOneGram.lean`, `CentreDataEvenGram.lean`). For every spherical realization, \(\sum_Z [FZ:c][FZ:e] = [F I(c):e]\). For a rank-one extension this evaluates to \(A^K_{c,e} + d_c d_e\), \(\kappa d_c\) and \(2N+\kappa^2\). The unaggregated multiplicities \([FZ:c]\) are now recorded as a proved property of the centre-data construction (`centreDataEven_exists_gram`); the existing structures are unchanged.
2. **Abelian pointed \(K\)** (`RankOneGram.lean`, `AbelianInventory.lean`):
   - \(U^TU = NI + J\) and \(\sum_Z a_Z \le N(N+1)\) are proved.
   - The uniform inventory (\(g + b_gX\), \(g + (k-b_g)X\), \(g+h+kX\)) is proved, but only **conditionally** on \(a_Z \le 2\) (and \(a_Z = 2 \Rightarrow b_Z = k\)).
   - \(a_Z \le 2\) **cannot be derived from eq. (1) alone**: `Inventory.not_forced` is an explicit \(N=k=3\) configuration that satisfies every identity of (1) and has some \(a_Z = 3\).
   - A categorical proof of \(a_Z \le 2\) is sketched in `BUDGET_STATUS.md` but not formalized.
   - Redoing the moment problem with the exact inventory was exploratory only (not machine-checked). It gives no uniform contradiction: the certificates improve by only about \(1/N\).
3. **Spherical Izumi theorem** (`IzumiCategorical.lean`, `AbstractIzumi.lean`), fully formal:
   - The conjugations \(\gamma_c\) on \(X\otimes X\) compose projectively by the group law, and after normalisation exactly.
   - \(\operatorname{tr}\gamma_c = 0\) for \(c \ne 1\), proved with a partial trace through \(\mathrm{Hom}(\mathbf 1, c) = 0\).
   - This gives the character identity \(\sum_h \chi_h(c) + d\,\operatorname{tr}U(c) = d^2\delta_{c,1}\) (`character_identity`).
   - If \(d\) is irrational: \(K\) is abelian (`pointed_comm_of_irrational`), \(A \cong \mathrm{reg}\) (`sum_chi_eq`), and \(T \cong k\cdot\mathrm{reg}\) (`trace_U_eq`).
   - Eqs. (2)–(3) now hold for every pointed \(K\) without assuming commutativity (`CentreDataEven.gram_pointed`, `sum_a_le_pointed`).
   - So non-abelian pointed \(K\) (e.g. quaternion) cannot occur in a spherical realization with irrational \(d\). In the budget setting \(d\) is always irrational (an informal remark). This result has not yet been connected to `budget_core_N_ge_five`.
4. **\(\dim E \le 2\): open.** I found no antisymmetrizer identity, and nothing was formalized for this step.
5. **Stretched Haagerup–Izumi test, \((361,4)\): undecided.**
   - The construction in the HI manuscript covers only odd-order groups.
   - At the fusion level, \(H = (\mathbb Z/2)^2\) is the only central candidate.
   - The resulting data are consistent with every constraint proved in the project.
   - No construction and no obstruction was found.

**Frontier:** for pointed \(K\), the open case is now abelian \(G\) with \(T \cong k\cdot\mathrm{reg}\). Closing it still needs a formal proof of \(a_Z \le 2\) and a pentagon bound on \(\dim E\). Non-pointed \(K\) still has no reduction to near-groups.

# Summary of changes for run f432851b-e2f8-4481-b998-6f902fe9bb94
`budget_core_N_ge_five` in `Budget.lean` is still unproved and is the only `sorry` left in the project. No new `(N, k)` pairs were closed this round: not `(5,8)`, not `(361,4)`, not any other. The full project builds, and the axioms used are only `propext`, `Classical.choice` and `Quot.sound`. No existing statements or definitions were changed. Everything is committed and pushed.

**New Lean results (all proved, all added as build roots):**
- `IndicatorCongruence.lean`: the indicator congruence. `ν_n − α_n` equals `(1 − ζ_n)` times an algebraic integer, and the ideal `(1 − ζ_{p^(b+1)})` meets ℤ in `pℤ`. The modulus that comes out is `1 − ζ_{p^b}`, not the `1 − ζ_p` you asked for; `BUDGET_STATUS.md` notes this.
- `CentreDataEvenShare.lean`: `centreDataEven_exists_share`, a version of the centre-data input that also carries the twist data of Z(K). This means the order `MK` divides `M`, every prime of `MK` divides `N`, `θ_K^MK = 1`, and every simple with `a ≠ 0` has a twist that also occurs in Z(K) (twist sharing).
- `OddTwoPart.lean`: the forced-modulus statements, the pure-part moment identity `(2d − κ)(ν_j − d) = Σ_{a=0} (θ^j − 1) b²`, and the separation by twist order for odd `N` (`exists_oddN_twoPart`).
- `SqrtUnramified.lean`: `√s ∉ ℚ(ζ_m)` whenever `p ∥ s` and `p ∤ m`, proved via ramification.
- `PurePartGalois.lean`: a Galois-conjugated moment identity, and the `p`-part identity `exists_pPart_identity`, which holds for any `N` when `p ∣ s` and `p ∤ N`.

**Why these levers didn't close anything:** all of them follow from constraints the earlier exact search already imposed. I also added the Dong–Lin–Ng twist Galois symmetry to the exploratory search (`scripts/dln_structure.py`). Even with it, `(5,8)` at `n = 30` still has integer solutions in all 4 branches. These are counterexample candidates, not checked in Lean; the data is in `scripts/frontier_data/dln_5_8_n30*.txt`. A larger run at `n = 150` did not finish and was stopped.

**B and C:** neither was done. For C, building the Hopf-algebra reconstruction (K ≃ Rep(H), `t₂ = Tr(S_H)`) needs machinery that isn't available, so I judged it out of reach; the reason is written up in `BUDGET_STATUS.md` §4.

**D:** the remaining parameter set is in `BUDGET_STATUS.md` §5, with §1–§3 covering the new results, their consequences and the exploratory data. The Properties table is up to date: the three new results are marked proved and `budget-core-n-ge-five` stays in progress.

# Summary of changes for run f6d326b0-bcc3-41aa-985d-e88705c9ab5e
`budget_core` is now proved for \(N = 2, 3, 4\) and every \(k \ge 3\). What remains is the same statement for \(N \ge 5\), which I split off as `budget_core_N_ge_five` in `Budget.lean`. It is still `sorry`, and it is the only one left in the project. The full `lake build` succeeds, and every new theorem uses only `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`). None of the new proofs runs through values of \(k\): each is a finite kernel check that doesn't depend on \(k\), plus polynomial inequalities proved for all \(k\).

**1. Uniform results for pointed \(K\)**
- **The \(t_2\)-moment criterion** (`PointedUniform.lean`, `false_of_tMoment`). This is a new criterion that uses the second moment, so it gets stronger as \(t_2\) grows. If \(t_2 \ge t_0\) and \(4N+(N^2-1)k^2 < H(s)\,f\,(k t_0 - 2)\), there is no even centre data.
- **\(t_2\) is fixed exactly for pointed \(K\).** It equals \(T\), the number of self-dual objects of \(K\) (\(T = \#\{g : g^2 = 1\}\)), and \(N = |K|\). For even \(N\), \(T \ge 2\). The general statement is `no_sphericalRealization_pointed_of_tMoment`; the even-\(N\) form is `…_even_of_tMoment`.
- **N = 4 for every k ≥ 3** (`PointedN4.lean`, `no_sphericalRealization_N4`). The squarefree part \(s\) of \(16(k^2+1)\) is either 2, 5 or 10, or has a prime factor \(\ge 11\). For 2, 5 and 10 there is one certificate each that works for every \(k\). Otherwise \(H(s)^2 \ge 9s\) and the \(t_2\)-moment criterion applies.
- **N = 3 for every k ≥ 3** (`NThreeUniform.lean`). Here \(s\) is 3 (the Pell family, already excluded), 21 (one certificate for every \(k\)), or has a prime factor \(\ge 11\) (first-moment criterion).
- **All objects self-dual** (`PointedSelfDual.lean`). A pointed \(K\) in which every object is self-dual, i.e. \(G = (\mathbb{Z}/2)^m\), is ruled out for every \(N\) and \(k\).
- **(6,4) with \(K = \mathrm{Vec}_{S_3}^\omega\)** is ruled out (`PointedCerts3.lean`), using certificates that only need to be checked at \(t_2 = T\).

**Which pointed (N, k) remain.** Odd \(N\) gains nothing, because \(t_2 = 1\) was already forced. For even \(N\) the criterion holds roughly when \(H(s)\,T > N\sqrt{s}\). So for cyclic or generalized quaternion \(G\) (\(T = 2\)), Pell-type families of \(k\) survive, and there are infinitely many in general. An exploratory scan (not machine-checked) over even \(N \le 16\), \(3 \le k \le 30\) leaves only the 19 cases tabulated in `BUDGET_STATUS.md` §2. For example, (6,4) is open only for \(\mathbb{Z}_6\), and (12,4) is open for all five groups of order 12.

**4. Your proposed extension to non-pointed \(K\) is false.** Take \(G = \mathbb{F}_3^2 \rtimes Q_8\), a group of order 72. \(\mathrm{Rep}(G)\) is a rank-one extension with \(K = \mathrm{Rep}(Q_8)\), \(N = 8\), \(\kappa = 7\). The 2-dimensional \(\rho\) satisfies \(\rho \otimes X \cong 2X\) but is quaternionic, so \(\nu_2(\rho) = -1\). Here \(d_X\) is rational, so this disproves the lemma, not `budget_core`. This comes from character theory and is not formalized.

What appears to be the correct statement (also not formalized): \(\mathrm{Hom}(X, -\otimes X)\) is a fiber functor, so \(K \simeq \mathrm{Rep}(H)\) for a Hopf algebra \(H\). Then \(\nu_2(c)\) is the Hopf indicator, which can be \(-1\) when \(d_c \ge 2\), and \(t_2 = \mathrm{Tr}(S_H)\). For a \(K\) of type \(\mathrm{Rep}(S_3)\) at \(N = 6\) this gives \(t_2 \in \{0, 4\}\). In the exploratory two-moment LP for (6,4), the \(t_2 = 4\) branch has certificates and the \(t_2 = 0\) branch does not; the Lean theorem covers only pointed \(K\).

**2–3. Not done.**
- None of the requested \(G\)-action computations were derived: \(\nu_2(X)\), the twists of the pure-\(X\) simples, or the \(Z(K)\) pairing.
- The modular-data constraints were not added.
- (5,8) and (361,4) are unaffected because \(N\) is odd.
- (12,4) stays open for every pointed \(K\) (exploratory), and non-pointed \(K\) were not treated.

`BUDGET_STATUS.md` has a new top section recording all of this, including the pointed/non-pointed split. The scan scripts are `scripts/pointed_frontier.py`, `scripts/pointed_T_scan.py` and `scripts/uniform_pointed.py`. The Properties table is updated, and all work is committed and pushed.

# Summary of changes for run f9f012c4-6464-44c9-b20f-3be7a395ff7f
`budget_core` in `Budget.lean` still has its `sorry`. I couldn't fill it, and it remains the only `sorry` in the project. The full `lake build` succeeds, and every new result uses only the standard axioms (`propext`, `Classical.choice`, `Quot.sound`). Of the three requested steps, only part of step 1's goal was reached: \((4,7)\) is now excluded by a kernel-checked proof, but not by way of the pairing. I did not formalize the pairing itself, did not add the modular-data constraints in step 2, and found no candidate to write up for step 3.

**New results, all proved:**
- `InvertibleIndicator.lean`: `fsInd_two_eq_one_of_coeff_one`. If a self-dual simple \(c \ne X\) has \(N_{XX}^c = 1\), then its second Frobenius–Schur indicator is \(\nu_2(c) = 1\). The proof shows the associator of \(c\) is trivial because \(c\otimes c\cong 1\) and \(c\otimes X\cong X\).
- `PointedExclusion.lean`: when \(N \le 4\) the integral part \(K\) is pointed, so \(t_2 \ge 1\). This file also gives a version of the certificate criterion that only checks the branches with \(t_2 \ge 1\).
- `PointedCerts.lean`: `no_sphericalRealization_N4_K28` rules out \((N,k)=(4,7)\). The only branches the earlier certificates couldn't close had \(t_2 = 0\), and the \(\nu_2\) result removes those.
- `PointedCerts2.lean` rules out \((4,38)\), \((4,41)\) and \((4,117)\), plus a second, independent proof for \((4,18)\), which an earlier certificate already covered.
- In an exploratory scan (not machine-checked), these five values of \(k\) were the only ones with \(3 \le k \le 120\) where the earlier certificates fail for \(N = 4\). The other values in that range were not turned into Lean proofs.

**Not done:**
- **Step 1, the pairing:** the étale algebra \(B = 1\oplus V\), the equivalence of \(B\)-modules with \(Z_K(C)\), local modules forming \(Z(K)\), and the lifting into pairs are not formalized. They need the right adjoint of the forgetful functor from \(Z(C)\), the commutative algebra structure on \(I(1)\), the projection formula, and module categories over algebras in \(Z(C)\). `RelCentre.lean` still has only the monoidal structure.
- **The pairing doesn't decide the remaining cases anyway.** The exact search with the pairs-only constraint still has integer solutions for \((5,8)\) in all four sign branches (exploratory). For \((6,4)\) with \(K\) pointed on \(\mathbb{Z}_6\) or \(K = \mathrm{Vec}_{S_3}\), the search was already infeasible without it. The \((12,4)\) searches didn't finish.
- **Step 2:** none of the requested modular-data constraints (Gauss sums, induced \(S\)-rows, \((ST)^3 = S^2\), the Galois permutation with signs) were added, and the searches were not re-run with them.
- **Step 3:** the \((5,8)\) solutions satisfy only the moment, integrality and pairing constraints, not a full \(S\)-matrix, so I didn't write any of them up as a modular datum.

`BUDGET_STATUS.md` has a new top section with these results, the search findings, the informal argument that the lifts come only in pairs, and the remaining frontier: \((5,8)\), \((12,4)\), \((361,4)\), further twisted or non-pointed \(K\) for \((6,4)\), and the infinite families from earlier rounds. The Properties table has a new proved entry for the \(N = 4\) exclusions. Everything is committed and pushed.

# Summary of changes for run d397b4de-ecb8-4366-808f-c94fcc639f1c
`budget_core` (`Budget.lean:53`) is still open and is still the only `sorry` in the project. The full `lake build` succeeds. I did not find a uniform proof. The exact integer search I ran (exploratory, not kernel-checked) found integer solutions for (4,7) and (5,8) that satisfy every constraint the project can currently express. So integrality on its own cannot close `budget_core`.

**New Lean file: `IntegralReduction.lean`.** It is added to the library roots, has no `sorry`, and uses only the axioms `propext`, `Classical.choice` and `Quot.sound`. It contains four results about even centre data:
- `bsq_moment`: for every \(j\), \(\sum_Z b_Z^2\theta_Z^j = (2x-\kappa)\nu_j(X) + k(\kappa - x)t_j\).
- `ab_class_mass`: for each twist value, \(\sum_{\theta_Z=\omega} a_Z b_Z = k\sum_{\theta_Y=\omega}(\dim Y)^2\), summing over the simples of \(Z(K)\).
- `w_class_eq`: the completed squares for each twist value.
- `two_dvd_M`: the twist modulus is even.

Together with the existing `a_sq_class_mass`, these turn the problem into an integer programme once the twists and dimensions of \(Z(K)\) are fixed.

**Your step 1 can't be proved here.** The claim that the multiset of \((a_Z, \theta_Z)\) is determined by \(Z(K)\) (the Ostrik pairing) does not follow from what the project's centre data records. Configurations where one simple of type \((2d_Y, k\,d_Y)\) replaces a pair \(Y, Y'\) with the same twist satisfy every proved identity. I wrote this up in `BUDGET_STATUS.md` and did not formalize the pairing.

**Results pair by pair** (exhaustive search inside the positivity box, each candidate rechecked exactly in \(\mathbb{Q}(\zeta_n)\); none of this is kernel-checked):
- **(6,4):** no integer solution at twist modulus \(M = 240\), in all four branches, for Vec_{Z6}^ω (with \(\omega_3 = 0\)) and Vec_{S3}^ω (with \(p_3 = 0\)). \(M = 120\) is ruled out for every \(K\) by the forced-modulus condition. Not covered: larger \(M\), and the twisted classes with \(\omega_3 \ne 0\) or \(p_3 \ne 0\), which need \(n \ge 720\).
- **(4,7):** solutions exist (\(n = 80\)) for Vec_{Z4}^ω with centres #2 and #3 (16th-root twists) and for Vec_{Z2²}^ω with centre #2. There is none for the other centres. If the pairing ansatz is assumed, every \(K\) is infeasible at \(n = 80\).
- **(5,8):** solutions exist (\(n = 30\)) for untwisted Vec_{Z5}. The twisted cases (\(n = 150\)) did not finish.
- **(12,4):** the search did not finish within 25 minutes per branch, so its status is unknown.
- **(361,4):** \(K\) is pointed with \(G \in \{Z_{361}, Z_{19}^2\}\). Last round's configuration still stands, and the twisted cases are beyond the current tools.

**No uniform mechanism.** Three things eliminated cases:
- the forced-modulus (cyclotomic field) condition;
- the indicator congruences \(\nu_{p^b} \equiv \alpha_{p^b} \pmod{1-\zeta_p}\);
- for odd \(k\), the pairing ansatz, which is not a theorem.

For \(\kappa = 4N\) (that is, \(k = 4\)) the ansatz rules nothing out.

**Counterexample candidates.** The full integer data for (4,7) and (5,8) is in `BUDGET_STATUS.md`: types \((a,b)\), twist exponents, pure-\(X\) multiplicities, and \(\dim \mathrm{Hom}(1, V^{\otimes m})\) for \(m = 0,\dots,5\). These are candidates against the constraint system, not counterexamples to `budget_core`. I could not test full S-matrix reconstruction or Verlinde integrality for all simples, because the data fixes only the twists, dimensions and the \(V\)-row. The Schur product property needs pseudo-unitarity, which is not a hypothesis here. Whether a modular category realizes either candidate is an open case.

**Files and tracking.** The search scripts are in `scripts/` (`integral_program.py`, `cyclo.py`, `zk_catalog.py`, `csearch/bnb.c`, and the `run*.py` drivers), with raw results in `scripts/frontier_data/integral_*.jsonl`. The Properties table has new entries for `bsq_moment` and `ab_class_mass` (both proved), and the `budget_core` entry is updated. All work is committed and pushed.

# Summary of changes for run 5b9acc07-1078-47b9-9c1b-857d8ee5d0d5
`budget_core` in `Budget.lean` is still unproved and is still the only `sorry` in the project. `lake build` succeeds. Every new result depends only on `propext`, `Classical.choice` and `Quot.sound` (checked with `#print axioms`), and there is no `native_decide`. Of your seven pairs, **(8,4) and (4,18) are now ruled out by kernel-checked proofs**. **(4,7), (5,8), (6,4), (12,4) and (361,4) survive** every constraint I implemented, but those survival results come from scripts and are not machine-checked. None of the survivors is a counterexample candidate.

**New Lean results (all build, no `sorry`):**
- `FSOrder.lean`, `FSOrderPow.lean`: `fsEnd_iterate_eq_id`. This is Ng–Schauenburg Thm 5.1: the rotation \(E^{(n+1)}\) on \(\mathrm{Hom}(1, V^{\otimes(n+1)})\) has order dividing \(n+1\).
- `FSIndRoots.lean`: `fsInd_eq_sum_roots`. Each indicator \(\nu_{n+1}(X)\) is a sum of \((n+1)\)-th roots of unity, with as many terms as \(\dim\mathrm{Hom}(1, X^{\otimes(n+1)})\). So it is an algebraic integer in \(\mathbb{Q}(\zeta_{n+1})\) and every conjugate is bounded by the hom-count \(\alpha_{n+1}\).
- `CentreDataEvenFS.lean`: the even centre data can be built so that their indicators are the actual Frobenius–Schur indicators.
- `PairCertDataM.lean`, `PairCertificateM.lean`, `PairExclusionM.lean`: a general exclusion theorem, `no_sphericalRealization_of_pairCertM`, that also uses the higher moments \(P_J\). When some odd prime dividing \(s\) does not divide \(J\), \(\sqrt s \notin \mathbb{Q}(\zeta_J)\) forces the normalized trace \(T(P_J) = -k^2/2\). Its finite checks run with `decide +kernel`.
- Pair exclusions: `IndicatorCerts1.lean` has (8,4); `IndicatorCerts2.lean` has (4,18), (8,16), (10,15), (12,7), (12,9), (12,11); `IndicatorCerts3.lean` has (18,4), (19,38), (20,3), (20,13), (20,14).

**What the new constraints add (written up as a new top section of `BUDGET_STATUS.md`):**
- **Hom-count bounds:** positivity of the weights already forces every conjugate of \(\nu_j\) to have absolute value below \(\kappa + 1\). So \(|\sigma(\nu_j)| \le \alpha_j\) gives nothing new for \(j \ge 4\), and for \(j = 3\) the only part a Galois-averaged functional can see is already used. For these averaged inequalities, the indicator information therefore amounts exactly to the trace conditions in the theorem above. What is left unused is integrality: \(\nu_j \in \mathbb{Z}[\zeta_j]\) and the integers \(a_Z, b_Z\).
- **Your relation \(\nu_{gu} = \sigma_u(\nu_g)\) is false in general.** At \(g = 1\), \(\nu_1(X) = 0\), but the proved lemma `nu_unit_X` gives \(\nu_u(X) = k\) whenever \(\sigma_u\) swaps the two roots.
- **T-compatibility** (Dong–Lin–Ng) adds nothing to any rational, Galois-averaged constraint. At 8th and 16th roots of unity it says nothing, because \(u^2 \equiv 1 \pmod 8\) for odd \(u\). I did not formalize it: it needs the congruence property and the Galois action on the centre, which are not in the project.

**Survivors:** `BUDGET_STATUS.md` §4 lists, for each surviving pair, its \(\kappa\), \(s\), \(f\), the remaining branch \((\varepsilon, \nu, t)\) and a feasible twist-mass distribution. The full script output is in `scripts/frontier_data/frontier_witness.txt`. These are rational, averaged twist distributions only. They give no integer \(a_Z, b_Z\), no rank and no \(S\)-matrix, so a centre \(Z(C)\) cannot be reconstructed from them, and the pairs remain open rather than counterexamples. I found no uniform argument for the \(k = 4\) family or the Pell families from these constraints; my analysis suggests any such argument will need integrality.

**Frontier:** the certificate search stopped making progress after about 50 of the 146 open frontier pairs plus (361,4), so I stopped it. It covered all seven named pairs. Tested and not excluded: (4,7), (5,8), (6,4), (12,4), (361,4) and the other pairs listed in §6 of `BUDGET_STATUS.md`. The remaining frontier pairs were not tested this round.

The Properties table now includes the Thm 5.1 result, the indicator-roots result, the new exclusion theorem and the (8,4) and (4,18) exclusions, all marked proved. `budget_core`, `budget_spherical` and `budget_theorem` stay in progress. All work is committed and pushed.

# Summary of changes for run 2e4e20a0-f872-4a34-ace7-6efe286ec676
I finished steps 1 and 2. Step 3 is formalized, but it did not produce a contradiction for the remaining pairs, and part of its premise turned out to be false. The full `lake build` succeeds. The only `sorry` left is `budget_core` in `Budget.lean`, which is still open. Every new result uses only the standard axioms (`propext`, `Classical.choice`, `Quot.sound`). The frontier is recorded in `BUDGET_STATUS.md`.

**1. The five Gaps.lean exclusions are now kernel-checked.** `EvenCertN4K12`, `N4K16`, `N5K20`, `N6K18` and `N7K28` are rewritten as instances of the new general certificate theorem, with small facts checked by `decide +kernel`. The old `native_decide` certificates are deleted. The statements in `Gaps.lean` are unchanged; I only edited a status comment there. `no_centreDataEven_N4_K12`, `N4_K16`, `N5_K20`, `N6_K18`, `N7_K28` and everything downstream now depend only on the standard axioms. `native_decide` no longer appears in any proof; it is only mentioned in docstrings.

**2. General per-pair certificate theorem and LP certificates.**
- `PairCertificate.lean` gives the closed-form Galois-averaged coordinates, one per divisor class of the conductor.
- `PairExclusion.lean` proves the theorem you described: `isEmpty_centreDataEven_of_pairCert`. Given \((N,k,s,f)\) and rational dual vectors, if a finite list of decidable checks holds, there is no `CentreDataEven`. It also has a bound-form variant and a spherical-realization corollary.
- Using the exact LP, I generated certificates that close **55 frontier pairs**, all kernel-checked, in `FrontierCerts1.lean`–`FrontierCerts9.lean`. They cover every LP-infeasible pair with \(N,k\le 40\), and additionally those with \(41\le N\le 60, k\le 40\) and with \(N\le 40, 41\le k\le 60\).
- The generator scripts are `scripts/pair_certificate.py`, `scripts/gen_pair_lean.py` and `scripts/frontier_certs.py`; the frontier data is in `scripts/frontier_data/`.

**Pell family \(N=3\): excluded.** `PellExclusion.lean` proves `isEmpty_centreDataEven_N3_pell`: no even centre data when \(N=3\), \(f^2=3k^2+4\) and \(k\ge 5\). The proof is one uniform pair of functionals, and there is a spherical form as well. This includes \((3,8)\). The earlier claim that \((3,8)\) was LP-feasible was wrong: it relied on the case \(t=0\), which odd \(N\) rules out (odd \(N\) forces \(t=1\)).

**3. Unit moments (research note 1), in `UnitMoments.lean`.**
- **Proved:** for every \(u\) coprime to the twist modulus, \(t_u=1\) (`t_unit`), \(P_u=\sigma_u(P_1)\) (`P_unit`), and \(\nu_u(X)\in\{0,k\}\) according to whether \(\sigma_u\) fixes or exchanges the roots (`nu_unit_X`).
- **Also proved:** the moment identities \(\sum a^2\theta^m = 2N t_m\) and \(\sum ab\,\theta^m=\kappa t_m\) (`a_moments`), the mass of \(a^2\) in each twist class (`a_sq_class_mass`), and twist sharing derived from the axioms (`twist_mem_of_a_ne_zero`).
- **Finding:** because the weights are rational, the unit moments are just Galois conjugates of \(P_1\), so they add no new LP constraints.
- **The Ramanujan-sum inversion step is false as stated.** Knowing \(P_u\) on the units alone does not determine the orbit sums of the weights; that needs non-unit moments too. For example, \(1+\zeta_3+\zeta_3^2=0\).
- **No contradiction found yet.** In an exploratory LP that was not formally checked, I combined these constraints with twist sharing and \(b\le ka\). It stayed feasible for \((4,7)\), \((5,8)\), \((4,18)\) and \((361,4)\), and also for \((6,4)\), \((8,4)\) and \((12,4)\). These pairs remain open and are listed in `BUDGET_STATUS.md`.

The Properties table is updated: the five exclusions, the certificate theorem, the \(N=3\) Pell exclusion, the unit-moment result and the per-twist \(a^2\) masses are marked proved, and `budget_core` stays in progress. All work is committed and pushed.

# Summary of changes for run b8bc64b8-3e23-4975-bd66-75571530b77f
`budget_core` in `Budget.lean` is still unproved and is the only `sorry` in the project. This round adds three proved results:
- a uniform second-moment exclusion criterion;
- a proof that closes `budget_core` completely when \(N = 2\);
- an exclusion of `ℤ/3 + 18`.

The full `lake build` succeeds. The new theorems use only `propext`, `Classical.choice` and `Quot.sound`. No existing definitions or statements were changed.

**New Lean results**
- **Joint Gauss bound** (`JointGaussBound.lean`, `JointGaussProfile.lean`): `exists_sqrt_jointBound` works for every squarefree \(s > 1\). It bounds the first-moment and second-moment terms together over all roots of unity, with an explicit constant `jointCost s`.
- **Two-moment criterion** (`SecondMomentExclusion.lean`): `isEmpty_centreDataEven_of_twoMoment` and `no_sphericalRealization_of_twoMoment`. If \(\kappa^2 + 4N = f^2 s\) and \(\mathrm{jointCost}(s)\,(4N^3 + (N^2-1)\kappa^2) < H(s)\,\kappa f N + 2\kappa^2\), there are no even centre data. It uses the indicator constraint \(\nu_2(X) = \pm 1\). This is the requested second-moment criterion analogous to `FirstMomentExclusion`.
- **The case \(N = 2\)** (`NTwoExclusion.lean`): `isEmpty_centreDataEven_N_two` proves `budget_core` whenever `rankOneN X = 2`, for every \(k \ge 3\). This covers `ℤ/2 + 8`.
- **`ℤ/3 + 18`** (\(r = 6\)): excluded by `no_sphericalRealization_N3_K18`.

**What the papers prove** (the sources are in `papers/`, outside the lakefile; full details in the new top section of `BUDGET_STATUS.md`)
- For near-groups with \(k \ge 3\), none of the four papers proves an existence or nonexistence theorem, and none constructs an example.
- Izumi's polynomial equations (p1)–(p10) and his classifications (exactly two `ℤ/3 + 6`; no `ℤ/4 + 8`; no `ℤ/2×ℤ/2 + 8`) apply only to C\* categories.
- Izumi cites two exclusions. Ostrik's (pivotal) rules out every `ℤ/2` near-group with \(m \ge 3\). Larson's (pseudo-unitary) rules out every `ℤ/3` near-group with \(m \ge 7\).
- Evans–Gannon compute the modular data of the double only for \(k \le 1\).
- The Grossman–Izumi and Haagerup–Izumi families involve only \(k \le 2\).

**Status of each family**

| Family | Lean | Literature |
|---|---|---|
| `ℤ/2 + 8` | excluded | excluded (Ostrik) |
| `ℤ/3 + 18` (\(r = 6\)) | excluded | excluded (Larson, pseudo-unitary) |
| `ℤ/3 + 24`, `+90`, `+336` (\(r = 8, 30, 112\)) | open: pass both moment criteria | excluded (Larson, pseudo-unitary) |
| `ℤ/4 + 28` | open | not covered |
| `(361, 4)` | open | not covered |

For \(N = 3\) and \(k \le 200\), the only \(k\) passing both criteria are 8, 30 and 112. All three come from one Pell family, \(f^2 - 3k^2 = 4\).

**Consistency check on known categories:** the two moment criteria do not require \(k \ge 3\), so they must not rule out any category that exists. Among \(k \in \{1, 2\}\) and \(N < 200\), they exclude only \((1, 2)\) and \((2, 2)\), and neither exists. Every Grossman–Izumi, Evans–Gannon and Haagerup–Izumi family with \(k \le 2\) is left untouched, including `ℤ/3 + 6`. This check, and an exact linear-programming test of the first two moments (`scripts/moment_lp.py`), were run as scripts, not in Lean.

**Not done, and why**
- **Moments beyond the second:** the proved constraints do not determine them, since they depend on unknown higher indicators \(\nu_j(X)\). There is nothing fixed to bound against, so I did not formalize a criterion for them.
- **Pell families:** I did not prove a criterion. The linear-programming test finds the first two moments satisfiable for \((3,8)\), \((4,7)\), \((5,8)\) and \((4,18)\). Earlier rounds showed \((361,4)\) passes every proved constraint, including twist sharing, the relative-centre arithmetic and V-row integrality.
- **Associativity constraints (task 3):** not formalized. Izumi derives his equations only for C\* categories, inside a reconstruction based on operator algebras, and getting them from this project's realizations would mean formalizing that whole reconstruction.
- **Counterexample (task 4):** no paper gives a construction for \(k \ge 3\), so there was nothing to build.

**Remaining frontier:** \(N \ge 3\), \(k \ge 3\), \(N\) and \(k\) not both odd, and both moment criteria fail. The smallest such pairs are \((3,8)\), \((4,3)\), \((4,4)\), \((4,7)\), \((5,4)\), \((5,8)\), \((6,4)\), \((7,6)\) and \((8,3)\).

The Properties table now lists the three new theorems as proved. `budget_core` stays in progress.

# Summary of changes for run dd71ed5a-e1a9-411f-89b5-313e6dd05d3b
Neither route succeeded. `budget_core` in `Budget.lean` is still the project's only `sorry`. I found no proof that \(k \le 2\) and no category that would be a counterexample. I did prove a new general result that settles `budget_core` for most parameter pairs, without `native_decide`. The full `lake build` succeeds, and every new theorem depends only on `propext`, `Classical.choice` and `Quot.sound`.

**New result: a general first-moment exclusion** (`FirstMomentExclusion.lean`)
- **Statement.** Write \(\kappa^2+4N = f^2 s\) with \(s>1\) squarefree, and let \(H(s)=\prod_{p\mid s} H_p\), where \(H_2=2\) and \(H_p=p-1\) for odd \(p\). If \(4N^3+(N^2-1)\kappa^2 < H(s)\,\kappa f N\) (for \(\kappa = Nk\): \(4N+(N^2-1)k^2 < H(s)kf\)), there are no even centre data (`isEmpty_centreDataEven_of_firstMoment`). Hence there is no spherical realization with irrational \(d_X\) (`no_sphericalRealization_of_firstMoment`), so `budget_core` holds for every such pair.
- **Key ingredient** (`exists_sqrt_gaussBound`, in `RootTraceMult.lean`, `GaussPrime.lean` and `SqrtGaussBound.lean`). There is an \(h\) with \(h^2=s\), built from quadratic Gauss sums, such that \(|T(yh)| \le s/H(s)\) for every root of unity \(y\), where \(T\) is the normalized trace. The proof works prime by prime and uses the fact that \(T\) is multiplicative across coprime roots of unity. It enumerates nothing, and it needs no restriction on twist orders.
- **New Lean instances** (`FirstMomentInstances.lean`): \((N,\kappa)=(2,6)\) and \((3,12)\) are excluded. \((3,12)\) is \(\mathbb Z/3+12\), the multiplicity a stretched Haagerup–Izumi category with \(r=4\) would give.

**Coverage.** These counts come from an exploratory script (`scripts/first_moment_frontier.py`), not from Lean. The criterion excludes 926 of the 1121 `budget_core` pairs with \(N,k\le 40\), and 6597 of the 7301 pairs with \(N,k\le 100\). The pairs it misses are those where \(s\) is small compared with \(N\); they follow Pell-type sequences. \((361,4)\), with \(s=5\), is one of them.

**Route P.** The new theorem covers any integral \(K\), so the pointed case gets no special treatment. The remaining pairs would need input from the associativity of the category (Izumi's equations). The project's interfaces do not expose the structure constants needed for this, and extracting them would be a separate large formalization. I don't know an argument for \(k\le 2\) even with them.

**Route C.** For the stretched Haagerup–Izumi multiplicities \(\mathbb Z/3+3r\):
- odd \(r\) was already excluded (both \(N\) and \(\kappa\) odd);
- \(r=4\) is now excluded in Lean;
- for \(r\le 400\), the script finds only \(r=6, 8, 30, 112\) surviving the first-moment test.

I had no access to the cited papers in this session, so the Grossman–Izumi potential modular data were **not** checked against the proved constraints. No explicit F-symbols for a near-group with \(r\ge 3\) are known to me, so nothing could be constructed in Lean.

`BUDGET_STATUS.md` has a new top section with the precise remaining cases (for example \(\mathbb Z/2+8\), \(\mathbb Z/3+18\), \(\mathbb Z/4+28\), \((361,4)\)). The Properties table has five new proved results, one new definition, and an updated note on `budget_core`. Everything is committed and pushed.

# Summary of changes for run 93be460c-d2ff-442b-9b9d-d76077dacb16
`budget_core` is still open and is still the only `sorry` in the project. The full `lake build` succeeds, and every new result uses only the axioms `propext`, `Classical.choice` and `Quot.sound`. The short version: the relative-centre arithmetic you asked for is now proved, but it does not rule out \((361,4)\), and item 1 (building \(Z_K(C)\) properly) is only started. Details are in `BUDGET_STATUS.md` (new section at the top).

**\((16,8)\) is now proved without `native_decide`.** The statement is unchanged; the proof in `EvenCertN16K128.lean` and the new `GaussTrace257.lean` is a short symbolic argument, as you suggested, with no enumeration of roots of unity.
- By the Cauchy theorem, every twist order uses only the primes 2 and 257. For every such root of unity \(y\), the two trace coordinates of \(y\) and \(y g\) (with \(g\) the Gauss sum of 257) are computed in closed form.
- Two explicit dual functionals cover the cases \(\nu-4t>-4\) and \(\nu-4t<-4\). Since \(\nu=\pm1\), \(\nu-4t\ne-4\), so one of them always gives a contradiction.
- The few Legendre-symbol facts needed are checked by `decide +kernel`. The old 528,392-root certificate is gone.

**Items 2–4: arithmetic of the relative centre** (`RelativeCentreArith.lean`). These are proved for any spherical fusion category with the shape \(Z_K(C)\) should have (`QuadExt.Shape`: every simple is either integral or pure-\(X\), with \(\sum a_i^2=N^2\) and \(\sum b_i^2=N\)). They become statements about \(Z_K(C)\) itself only once \(Z_K(C)\) is built in Lean, which hasn't been done.
- **Pure ⊗ pure:** the integral part of \(Y_i\otimes Y_j\) has dimension \(N b_ib_j\), and the pure part has weight \(\kappa b_ib_j\).
- **Codegree arithmetic:** the Galois-conjugate dimension is a character, and Ostrik's theorem for it gives \(k\) as a nonnegative integer combination of the pure weights \(b_i\). If all pure weights equal \(n\), then \(n\mid k\); this generalizes your "19 ∣ 4" note.
- **Frobenius–Perron orbit argument (pointed \(Z(K)\)):** every pure simple satisfies \(b_j\sum_i b_i=N\), so all pure weights equal some \(b\) with \(b^2\mid N\).
- **For \((361,4)\):** this forces \(b=1\), i.e. exactly 361 pure simples, each with underlying object \(X\).

**Which \((N,k)\) survive:** \(b=1\) is always allowed, so this arithmetic excludes no pair \((N,k)\) with \(k\ge3\), \(N\ge2\). In particular \((361,4)\) survives. An explicit model fusion ring for the \(b=1\) case passes every codegree test exactly when \(k\) is even (\(k=4\) is even).
- This ring analysis is not machine-checked. The script `scripts/relcentre_uniform_ring.py` checks small cases numerically: \((4,2)\), \((4,4)\) and \((9,2)\) pass, and \((4,3)\) fails as predicted.
- \((361,4)\) itself rests on a hand computation; the script was not run at that size.

**Correction to the previous round's notes (informal).** The "pairing theorem" is false as stated. Ostrik's theorem in \(C\) gives centre simples with \((a,b)=(2,k)\) when \(K\) is pointed, which that note rules out. So last round's surviving \((361,4)\) configuration needs some simples with \((a,b)=(2,4)\). Swapping four \((1,2)\) simples for one \((2,4)\) simple keeps every moment and counting identity, so the configuration still survives.

**Item 1 is only started.** `RelCentre.lean` defines \(Z_K(C)\) directly, as half-braidings with the objects of \(K\), and proves:
- it is a monoidal category;
- it has a monoidal, faithful forgetful functor to \(C\);
- there is a monoidal restriction functor from \(Z(C)\) to \(Z_K(C)\).

Not formalized: the étale algebra \(B=1\oplus V\), the equivalence \(Z(C)_B\simeq Z_K(C)\), and the fusion and spherical structure of \(Z_K(C)\). Building \(Z(C)\) earlier took about forty files, and the analysis above shows that finishing \(Z_K(C)\) would not close `budget_core`.

The Properties table is updated.

# Summary of changes for run 2beb3045-290b-4d95-b7d2-384d121ecf8f
`budget_core` is still open and remains the project's only `sorry`. Of the two test cases, \((16,8)\) is now ruled out in Lean, but \((361,4)\) passes every one of constraints 1–4 that can be evaluated. So those constraints alone can't prove `budget_core`, and I found no category realizing \((361,4)\), so there is no counterexample to MB either. The full `lake build` succeeds; the new results use only `propext`, `Classical.choice` and `Quot.sound`, except the \((16,8)\) exclusion, which also uses `native_decide`.

**New Lean results**
- **\((16,8)\) is excluded** (`no_sphericalRealization_N16_K128` in `BudgetTestCases.lean`; certificate in `EvenCertN16K128.lean`). No spherical realization has irrational \(d_X\), \(N=16\) and \(\kappa=128\). The last round's analysis only looked at the first moment. For this pair the first-moment bound is an exact equality (needed mass \(8192 = W\)), which forces all the square mass onto twists of order 257. The second moment then forces \(\nu_2(X)\in 4\mathbb Z\), contradicting \(\nu_2(X)=\pm1\). The exact certificate check uses `native_decide`, like the five exclusions in `Gaps.lean`.
- **Verlinde integrality of the \(V\)-row** (`vRow_norm_dvd` in `VRowIntegrality.lean`, constraint 2). For every simple \(Z\) of \(Z(C)\), \(a^2+Nkab-Nb^2\) divides \((4+k^2N)a^2\). It comes from Galois symmetry: the simple \(\pi\mathbb 1\) has \(S\)-row \(\pm(1+kx)\tau(\dim Z)\), and \(S_{Z,\pi\mathbb 1}/\dim Z\) is an algebraic integer. The condition says nothing about pure-\(X\) simples.
- **For \((361,4)\)** (`vRow_test_361_4`): any simple with \(a_Z=1\) has \(b_Z\in\{0,2,4\}\).
- **Counting identities** (`InductionCounting.lean`, constraint 1): \(\sum b_Z\dim Z = Dx\) and \(\sum a_Z\dim Z = DN\), hence \(\sum ab=\kappa N\), \(\sum b^2=2N+\kappa^2\), \(\sum a^2=2N^2\). Pure-\(X\) simples have \([FZ:\mathbb 1]=0\). These are the index-zero moment equations, so they add no new constraint.

**The surviving \((361,4)\) data** (in `BUDGET_STATUS.md`). This check is an exploratory script, `scripts/budget_361_4_aggregate.py` (exact arithmetic in \(\mathbb Q(\sqrt5)\)), not a Lean proof. The data take \(K=\mathrm{Vec}_{\mathbb Z/361}\) and specify, for every simple, its weights \((a,b)\) and twist. They pass:
- the counting identities and the total mass;
- the square moments for every index \(j\), with \(\nu_j(X)\) algebraic integers, \(\nu_0=x\), \(\nu_1=0\), \(\nu_2=1\), and \(|\nu_j|\le\dim\mathrm{Hom}(\mathbb 1,X^{\otimes j})\) for both conjugates;
- the integrality of every \(V\)-row eigenvalue, and nonnegative integer values of \(\dim\mathrm{Hom}(\mathbb 1,V^{\otimes m})\) for \(m\le 8\);
- invariance under \(\theta\mapsto\theta^{u^2}\), assuming the Dong–Lin–Ng result (not formalized), with twist orders using only the Cauchy primes 2, 5, 17, 19.

What can't be checked is Verlinde integrality for products involving pure-\(X\) simples, because that needs their \(S\)-rows. The rank is at least 260,642, so an exhaustive search over full modular data is out of reach. These numbers are not claimed to be the modular data of a real category.

**The pattern** (informal): constraints 1–4 kill \((N,k)\) when the first moment is tight, i.e. when \(\sqrt s\) is large compared with \(N\). When \(s\ll N^2\), the pure-\(X\) part can supply the \(\sqrt s\) term using twists of order 5 and 10 and absorb the rest at primitive 8th roots of unity. A proof would need something beyond items 1–4: \(S\)-rows of pure-\(X\) simples, associativity in \(C\), or the structure of the relative centre \(Z_K(C)\). `BUDGET_STATUS.md` also records further informal notes:
- the \(a>0\) simples come in pairs, one pair over each simple of \(Z(K)\);
- characters of pure-\(X\) simples vanish on induced objects;
- if the pure-\(X\) part of \(Z_K(C)\) has a single simple, the DS lemma forces \(19\mid 4\), which would rule out \((361,4)\).

New files are added to the lakefile roots. The Properties table has four new proved entries and an updated note on `budget_core`, and everything is committed and pushed.

# Summary of changes for run a42dc353-1f1b-4454-a847-a5ee8f861cc4
`budget_core` in `Budget.lean` is still unproved and keeps the project's only `sorry`. I found neither a proof nor a counterexample. I formalized notes 2 and 3 and the all-moments form of item 3, and all of these new files build. The new theorems depend only on the standard axioms `propext`, `Classical.choice` and `Quot.sound`.

**What was proved**
- **Note 2: Galois action on the simples of Z(C)** (`GaloisCharacters.lean`, `GaloisAlgebraic.lean`, `GaloisCentre.lean`). Galois automorphisms permute the simples of the modular centre, via the normalized S-matrix columns. For the automorphism exchanging \(x \leftrightarrow \kappa - x\), there is a permutation of the simples that sends \((a_Z, b_Z) \mapsto (a_Z, k a_Z - b_Z)\) when \(a_Z > 0\) and fixes \((0, b)\). As a consequence, \(b_Z \le k a_Z\) whenever \(a_Z > 0\) (`exists_galois_ab_perm`, `bZ_le_k_mul_aZ`).
- **Note 3: twist sharing** (`TwistSharing.lean`). Every simple of Z(C) with \(a_Z > 0\) has the same twist as some simple of Z(K). The orders of those twists only involve primes dividing N (`twist_mem_integralPart_twists`). I proved this directly, by restricting half-braidings to K. The fuller statement that B-modules in Z(C) form \(Z_K(C)\) and the local modules form Z(K) is **not** formalized.
- **Item 3: all moments** (`AllMoments.lean`, new this round). For every M-th root of unity \(\omega\), \(M \sum_{\theta_Z = \omega} (b_Z - k a_Z/2)^2 = \sum_{m<M} \omega^{-m} P_m\) (`twist_class_mass`). Here \(P_m\) is the right-hand side of the square-moment equation at index m, so these identities are equivalent to the equations for every m. A twist value carried by no simple other than 𝟙 and V therefore forces the transformed data to vanish (`twist_class_mass_eq_zero`).

**Why this doesn't settle the problem** (informal reasoning; the feasibility checks were exploratory computations, not checked in Lean)
- The per-twist equations already imply twist sharing, so note 3 adds no new constraint.
- Simples with \(a_Z = 0\) (pure X) can carry any twist and absorb the leftover mass. Notes 1–3 don't restrict them.
- Families checked:
  - **(361, 4):** still feasible under all the moment constraints, so no contradiction found.
  - **(4, 4):** already excluded by `no_centreDataEven_N4_K16`.
  - **(16, 8):** an equality case of the j = 1 bound. Notes 2–3 don't change it, because the slack sits on pure-X simples.
- **Associativity (item 4):** when K is pointed this is a near-group question. As far as I know, k ≥ 3 is open there, and the only known example with k ≥ 2 is the ℤ/3 near-group with κ = 6 (k = 2). I didn't find a candidate category, so there is no counterexample either.

`BUDGET_STATUS.md` now lists these results, the analysis, and inputs that might still help: the fusion rules of \(Z_K(C)\), higher Frobenius–Schur indicators, and pentagon constraints. The Properties table has `twist-class-mass` added and marked proved; `budget-core`, `budget-spherical` and `budget-theorem` remain in progress. `AllMoments` was added to the lakefile roots, and everything is committed and pushed.

# Summary of changes for run 707485cf-df66-417b-b225-51c78d166102
I couldn't prove `budget_theorem`: `#print axioms AutoTQFT.budget_theorem` still shows `sorryAx`. Everything now goes through one remaining case, `budget_core` in `Budget.lean`, which is the only `sorry` in the project. That case is the open problem itself; I did not find a proof or a counterexample. The full `lake build` succeeds, and every newly proved result uses only `propext`, `Classical.choice` and `Quot.sound`. No existing statement or definition was changed, and the budget chain uses no `native_decide`.

**What is now proved**
- **`budget_spherical_odd`**: follows from `budget_of_centreData_odd` and `centreData_exists`.
- **Sphericity is removed** (your direction (2)): `FusionRealization.sphericalCategorifiable_of_rankOne` in `SphericalOfRankOne.lean` and `SphericalLift.lean`. If `R` is categorifiable and `X` spans a rank-one extension with irrational `d_X` and `κ > 0`, then `R` itself has a spherical realization. In the pivotalization, the arithmetic behind `ds_lemma_4_3` is sharp (`Q = N`, `N̂ = N`, `λ = ±κ`). So each label has one lift with dimension `d_c` (or an irrational root of `t² = N + κt` for `X`). These chosen lifts are closed under fusion and form a subring isomorphic to `R`, and the subcategory they span is spherical.
- **`budget_theorem` follows from `budget_spherical`**: a violator has a rank-one maximizer with irrational `d_X` and `κ ≥ 2N+1`, so the result above applies to the same ring.
- **`budget_spherical` follows from `budget_core`**: `k ≤ 2` is not a violator, odd `N` with odd `k` uses `kappa_eq_N`, and `N = 1` is the next item.
- **`N = 1` (rank-two rings `X² = 1 + κX`) gives `k ≤ 2`**: `k_le_two_of_rankOneN_eq_one` in `RankTwoExclusion.lean`. The Galois automorphism exchanging the two roots turns the first moment into another moment bounded by the mass `W = 2`, and the two bounds multiply to `k² ≤ 4`.

**What remains**: `budget_core` — no spherical realization of a rank-one extension with irrational `d_X` has even centre data with `k ≥ 3`, `N ≥ 2`, and `N`, `k` not both odd. Filling this one theorem makes `budget_theorem` depend only on the three standard axioms.

The five exclusions in `Gaps.lean` are not used in the budget chain and still rely on `native_decide`. Replacing those checks with `decide` isn't practical: they loop over up to 659,344 roots of unity. A kernel-checked version would first need a closed formula for how a root of unity averages over the Galois group fixing \(\mathbb{Q}(\sqrt s)\).

`BUDGET_STATUS.md` records the exact remaining statement and some informal research notes, none of them formalized or checked: indicator values at Galois units, a Galois symmetry of the centre's simples that would force `b ≤ k·a` when `a > 0`, and a likely étale algebra `𝟙 ⊕ V` whose local modules are the centre of `K`. Exploratory scripts (also not verified) suggest the first-moment Galois bound rules out most small `(N, k)` but leaves an infinite family, for example `(361, 4)`. If so, arguments using only the first two moments cannot settle the remaining case uniformly.

The new files are added to the lakefile roots. Everything is committed and pushed, and the Properties table is up to date.

# Summary of changes for run 1dd3119b-e87c-4eb2-bcda-890cd18913a6
`ds_lemma_4_3` is proved, so the project no longer has any `sorry`. The full `lake build` succeeds, and `#print axioms AutoTQFT.ds_lemma_4_3` shows only `propext`, `Classical.choice` and `Quot.sound`. Every theorem in `Gaps.lean` is now sorry-free. The five `no_centreDataEven_*` theorems still rely on the `native_decide` checks in the `EvenCert*.lean` files, which were already in the initial commit; this session did not use `native_decide`, and `ds_lemma_4_3` does not depend on those checks. No existing statement or definition was changed, and no axioms, `admit`, `opaque` or `implemented_by` were added.

**How it was closed (Route A, the pivotalization).** The proof chain is `ds_lemma_4_3` → `DSGeneral.FusionRealization.rankOneN_dvd_kappa` → `FusionRealization.nonempty_pivData` (in `PivExists.lean`). That last theorem says every fusion realization of \(R\) has a spherical realization of a fusion ring on `ι × Bool` lying over \(R\). This session completed it with two new files:
- **`FusionFromCat.lean`**: takes any fusion category with labelled simples, unit and dual labels, where every object is isomorphic to its double dual. It shows the Hom dimensions \(N_{ab}^c = \dim \mathrm{Hom}(S_c, S_a \otimes S_b)\) satisfy every `FusionRingData` axiom (unit, duality, associativity, both Frobenius identities). The category is then a `FusionRealization` of that ring.
- **`PivFusion.lean`**: shows the pivotalization `E.PivCat` (objects \((V, g)\) with \(g\) an involution, built earlier in `PivCat.lean` / `PivRigid.lean`) is a spherical fusion category:
  - Monomorphisms split in \(C\), and also in the pivotalization, by averaging a retraction over \(g\).
  - Its simples are exactly \((S_i, \pm 1)\), and every object is a finite biproduct of them.
  - Hom spaces are finite-dimensional, and `piv` gives \(X \cong X^{**}\).
  - Splitting \(\mathrm{Hom}(S_k, V)\) into the \(\pm 1\) eigenspaces of \(g\) gives \(N'(a,b,(k,0)) + N'(a,b,(k,1)) = N(a_1,b_1,k)\).
  - Unit and dual labels lie over those of \(R\).
  - The two lifts of each label have opposite dimensions.

The argument does not need the tensor isomorphism \(\mathrm{id} \cong (-)^{****}\). Instead, each object \(X\) gets a natural balanced isomorphism \(X \cong X^{**}\) (`PivNatural.lean`, from an earlier session), and every balanced isomorphism comes from an involution.

`lakefile.toml` now lists `FusionFromCat` and `PivFusion` as roots. All work is committed and pushed. The Properties table marks `ds_lemma_4_3` as proved and has a new entry for the pivotalization theorem.

# Summary of changes for run dc92b5bc-039c-4b78-acd5-093150de8e90
I proved `centreDataEven_exists`. `ds_lemma_4_3` is still a `sorry`: it is the only one left in the project. I proved it only for spherical realizations, while the statement assumes just a categorification (a `FusionRealization`, with no pivotal structure).

`lake build` succeeds. The only `sorry` warning is `ds_lemma_4_3`. `centreDataEven_exists` uses only the axioms `propext`, `Classical.choice` and `Quot.sound`. My new files contain no `sorry`, axioms, `native_decide` or `implemented_by`. No existing statement or definition was changed. In `Gaps.lean` I added one import, the proof body of `centreDataEven_exists`, and an updated status paragraph in the module doc comment. The new modules are listed in `lakefile.toml`.

**How `centreDataEven_exists` is proved.** The proof is `E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)`, in `CentreDataEvenBuild.lean`. It reuses the `CentreData` construction field by field, with the modulus \(M\) also multiplied by the twist order of the centre of \(K\). The extra fields:
- **`k`, `hk`, `multV`, `zV`:** the simple summand \(V\) of \(I(\mathbb 1)\) whose dimension character is the conjugate \(\kappa-d\) (`exists_conj_summand`). It has unit multiplicity one and \(N\dim V = N+\kappa d\). Because \(d\) is irrational, this forces \(F(V)=\mathbb 1+kX\) with \(\kappa=Nk\) (`conj_summand_spec`).
- **`hθ₁`, `hθV`:** every simple with nonzero unit multiplicity has twist 1 (`twist_eq_one_of_unit_mult`, from the Ng–Schauenburg formula at the unit).
- **`hzV`:** \(V\) is not the unit (`conj_summand_ne_unit`).
- **`z₁`, `mult₁`:** the unit of the centre, with \(F(\mathbb 1)=\mathbb 1\).
- **`ν0`:** holds by definition.
- **`ZK`, `θK`, `hθK`, `dimK`, `hK`:** in `IntegralPartCentre.lean`, using the inherited spherical structure on \(K=\{c\ne X\}\):
  - by the Cauchy theorem, every prime dividing the twist order of \(Z(K)\) divides \(N\);
  - summing the Ng–Schauenburg formula inside \(K\) with weights \(d_c\) gives \(N t_j=\sum_Y (\dim Y)^2\theta_Y^j\).
  
  For this I proved in `SubIndicator.lean` that the Frobenius–Schur indicators computed in the subcategory equal the ambient ones (`SubSph.subSph_fsInd`).

**Status of `ds_lemma_4_3`.** The spherical version is proved and registered as `SphericalRealization.ds_lemma_4_3_spherical`: \(N\mid\kappa\) for any spherical realization with irrational FP dimension of \(X\). The stated version supplies only a `FusionRealization`. To close it you would need either:
- a spherical structure on an arbitrary fusion category realizing \(R\), or
- the centre and induction theory without a pivotal structure.

Both depend on Etingof–Nikshych–Ostrik results (pseudo-unitarity, the pivotalization, the tensor isomorphism \(\mathrm{id}\cong(-)^{****}\)). Neither the project nor Mathlib has these. I found no direct argument that avoids them, and the ring-level version is false, so the statement cannot be proved from fusion rules alone. I have no reason to think the statement is false, so I did not try to prove its negation.

**Other changes.**
- I removed some deprecated tactic and lemma names from `OstrikAlgebra.lean` and `OstrikSummand.lean`.
- `GAPS_STATUS.md` now starts with an up-to-date status section.
- The Properties table is updated: `centreDataEven_exists` proved, the spherical DS lemma added as proved, and `ds_lemma_4_3` still in progress.

All work is committed. A "continue" would start from building the missing pivotal-structure theory.

# Summary of changes for run 96c14c3e-1d84-4145-b439-dcd39baada48
`centreData_exists` in `Gaps.lean` is now proved, with no `sorry`. The full `lake build` succeeds. `#print axioms AutoTQFT.centreData_exists` shows only `propext`, `Classical.choice` and `Quot.sound`; none of the new proofs use `native_decide`.

**Edits to existing files**
- **`Gaps.lean`:** gains one import (`CentreDataExists`), and the proof body becomes `E.centreData_nonempty h`.
- **`NSTrace.lean`, outside the requested scope:** this is the one existing file I touched that you didn't list, so it's worth checking. `NSTrace.lean` and `DimNeZero.lean` both defined `AutoTQFT.biproductHomLinearEquiv`. Because of that, the centre layers and `CentreData` could not be imported into the same file, which made the assembly impossible. I deleted the duplicate in `NSTrace.lean`, which now imports `DimNeZero` and uses the more general copy there. No statement or other definition changed, and everything that used the old copy still builds.
- **`lakefile.toml`:** all new files are added to `roots`.

**How `CentreData E X` is built**
- **Basic fields** (`CentreDataBuild.lean`): `Z` is the list of simples of the centre, `θ` their twist scalars, `mult z i = finrank Hom(S i, F Z)` and `ν = fsInd`. `ns` comes from `ns_trace`, and the four `ν` value fields from the `fsInd` lemmas.
- **`c`, `s`:** the squarefree decomposition \(\kappa^2+4N = c^2 s\).
- **`M`, `ζ`:** \(M = (\prod \text{twist orders})\cdot s\cdot t\), with \(t = 4\) if \(N(\kappa^2+4N)\) is even and \(t = 1\) otherwise, and \(\zeta = e^{2\pi i/M}\).
- **`hM_cauchy`** comes from a Cauchy theorem I proved (`CauchyAlgebra.lean`, `CauchyReduction.lean`, `CauchyCentre.lean`). The statement: if the global dimension \(D\) is invertible modulo a prime \(p\) in the algebraic integers, the twist orders are prime to \(p\). The proof works from the lantern relations of the twists, using the centre's monodromy scalars as an invertible character table of algebraic integers. For a rank-one extension, \(D = 2N+\kappa d\) and \(D\cdot(2N+\kappa(\kappa-d)) = N(\kappa^2+4N)\), so every prime dividing a twist order divides \(N(\kappa^2+4N)\).
- **`mem_θ`, `mem_d`, `mem_ν`:** every twist is a power of \(\zeta\). Quadratic Gauss sums put \(\sqrt{s}\) in \(\mathbb{Q}(\zeta)\) when \(s \equiv 1 \pmod 4\) or \(4s \mid M\) (`SqrtCyclotomic.lean`). Then \(d = (\kappa \pm c\sqrt{s})/2\) lies in \(\mathbb{Q}(\zeta)\), and so does \(\nu\), by solving the NS formula for it.
- **`no_nontrivial_selfdual`** is Ng–Schauenburg Cor. 8.2 (`NSCor82.lean`):
  - The integral part \(K = \{c \neq X\}\) gets its own spherical realization, with the same dimensions, by lifting the pivotal structure through the inclusion (`SubSpherical.lean`).
  - Since \(\dim K = N\) is odd, the Cauchy theorem at \(p = 2\) makes the twists of \(K\)'s centre have odd order \(m\).
  - Squaring \(\zeta_m\) is a Galois conjugation (`CyclotomicSquare.lean`). So \(N\nu_1(c) = 0\) forces \(N\nu_2(c) = 0\), which is impossible for a self-dual \(c\), where \(\nu_2 = \pm 1\).

The two earlier sorries in `Gaps.lean`, `ds_lemma_4_3` and `centreDataEven_exists`, are still open; this task didn't cover them. The Properties table marks `centreData_exists` as proved and adds the Cauchy theorem and NS Cor. 8.2 as proved results.

# Summary of changes for run aa525aea-9ca8-4abd-82fc-dffca942ded8
All remaining sorries in `CentreLayer2b.lean` and `CentreLayer2.lean` are now filled. The full project build succeeds, and no statements or definitions were changed.

**What was proved**
- `ns_formula` (in `CentreLayer2.lean`), together with `ns_trace` and `twist_root_of_unity` (in `CentreLayer2b.lean`): these were proved earlier in this run.
- `centre_modular` (Müger's theorem): for a complete, irredundant list of simple objects of the Drinfeld centre, the S-matrix is invertible. This was the last open sorry. In `CentreLayer2b.lean` the only edits are one new import (`CentreModular`) and the proof body.

**How `centre_modular` was proved.** The proof uses three new files, each added to `lakefile.toml`:
- `CentreSMatrix.lean` sets up the partial trace in the centre and the monodromy scalar. It shows that S-entries are symmetric and additive and behave well under tensor products.
- `CentreProj.lean` computes the S-entry against an induced object as \(s(Z, I V) = D \cdot \mathrm{Tr}\, f_V\). An averaging projection then gives \(\sum_i d_i\, s(Z, I S_i) = D^2 \cdot \dim \mathrm{Hom}(Z, \mathbb 1)\).
- `CentreModular.lean` uses this to prove \(S \cdot S' = D^2 \cdot 1\), where \(S'_{km} = s(Z_k, {}^\vee Z_m)\) (with \({}^\vee Z_m\) the left dual of \(Z_m\)). Since \(D^2 \neq 0\), \(S\) is invertible.

**Checks.** `lake build` completes. `#print axioms` for `centre_modular`, `ns_formula`, `ns_trace` and `twist_root_of_unity` shows only `propext`, `Classical.choice` and `Quot.sound`. No axioms, `admit`, `opaque`, `implemented_by`, `native_decide` or extra hypotheses were added. `LAYER2_STATUS.md` and the Properties table have been updated.

**Still open.** The only sorries left in the project are the three in `Gaps.lean` (`ds_lemma_4_3`, `centreData_exists`, `centreDataEven_exists`), which this request did not cover.

# Summary of changes for run 2705f903-440d-4f30-8522-8d7e7a8f305d


## Suggested follow-up

I reached this run’s time limit. Send “continue” to pick up where I left off.

# Summary of changes for run 7082049c-1937-4dd9-bdb1-9e9d3d0b15d8
I filled six of the seven sorries in `CentreLayer2.lean`. The seventh, `ns_formula`, is still `sorry`. A full `lake build` succeeds. The six proofs depend only on `propext`, `Classical.choice` and `Quot.sound`. I added no `axiom`, `admit`, `opaque`, `implemented_by`, `native_decide` or extra hypotheses. No statement or definition was changed: the only edits to `CentreLayer2.lean` are three new imports and the proof bodies.

**Proved**
- **`fsEndLinear`**: the rotation is additive and ℂ-linear in its argument; this is proved inside the definition.
- **`fsInd_one`, `fsInd_two_not_selfDual`**: the relevant Hom space has dimension zero, by a count using `E.mult` and `R.pairing`, so the trace is 0.
- **`fsInd_two_selfDual`**: rotating `η_V ≫ V ◁ ψ` gives `η_V ≫ V ◁ (ψᘁ ≫ (piv V)⁻¹)`. So `E^{(2)}` applied twice is the identity, by naturality of `piv` and `piv Vᘁ = ((piv V)⁻¹)ᘁ`. A one-dimensional space with an operator that squares to the identity has trace ±1.
- **`fsInd_unit`**: by the unit axiom of the pivotal structure, the rotation fixes any vector `𝟙 ⟶ V`. Induction on `n` gives a nonzero fixed vector in a one-dimensional space, so the trace is 1. The case `n = 0` is `dimS_unit`.
- **`twistMor_scalar`**: the main step is that the pivotal structure lifts to the centre. The half-braiding of `Xᘁ` at `Vᘁ` is the conjugated mate of `β_V`. Using this twice, plus naturality and the tensor axiom of `piv`, `piv X` is a morphism of the centre from `Z` to its double dual. So `twistMor Z` is the underlying map of an endomorphism of `Z` in the centre, and Schur's lemma applies.

**Not proved: `ns_formula`.** It needs two results that are not in Mathlib or the project:
- the Ng–Schauenburg trace formula relating the indicators to the twist on induced objects;
- finite order of the twists (Vafa's theorem), whose known proofs need modularity of the centre (Müger), the Verlinde formula and the S/T-matrix relations.

Either one is a large formalization on its own, so I left `ns_formula` with its `sorry`.

**Twist convention.** I did not add an `ns_formula_inv` variant. I checked by hand which convention is right, in `Vec_{ℤ/3}^ω` with the standard cocycle, translating Mathlib's conventions and the file's definitions of `fsRot`, `fsEnd` and `twistMor`. For the spherical structure, `ν₃(g) = θ³ = e^{2πi/3}`. So `dim C · ν₃ = 3θ³` holds with `θ` and fails with `θ⁻¹`. This is a hand calculation with a numerical script, not a Lean proof: it supports the stated convention but does not verify it.

**New files** (all added to `roots` in `lakefile.toml`, together with `CentreLayer2`):
- `FSLinAlg.lean`: traces on spaces of dimension 0 and 1.
- `FSRotation.lean`: identities for the rotation.
- `CentrePivotal.lean`: lifting the pivotal structure to the centre, and the twist as a morphism of the centre.
- `LAYER2_STATUS.md`: what was proved and how, the convention check, and what `ns_formula` still needs.

# Summary of changes for run 57dea869-73b0-4376-ae05-bbd072a94eb4
I filled all three remaining sorries in `CentreLayer1.lean`: `induction_left_adjoint`, `centre_semisimple` and `centre_finite_simples`. A full `lake build` succeeds. The three proofs depend only on `propext`, `Classical.choice` and `Quot.sound`; none uses `native_decide`, and I added no axioms, `admit`, `opaque` or `implemented_by`. No theorem statement or definition was changed. In `CentreLayer1.lean` the only edits are two new imports and the three proof bodies. The only sorries left in the project are the three in `Gaps.lean` from the earlier task (`ds_lemma_4_3`, `centreData_exists`, `centreDataEven_exists`), which were outside this request.

**How each one is proved**
- **`induction_left_adjoint`** (`CentreAdjoint.lean`): the map from `Hom(I V, Z)` to `Hom(V, F Z)` given by `g ↦ u ≫ g` is a bijection. Injectivity comes from the existing `CentreLeftAdj.lean`; I added that file to the build. Surjectivity was known only when `Z` is itself induced, by a dimension count. For general `Z`, I lift through `I(F Z)` and show the lift factors through the unit `Z ⟶ I(F Z)`. The adjunction is then built from this bijection.
- **Every object of the centre is a retract of an induced object** (`CentreRetract.lean`): this is where the global dimension is needed. Take the unit `Z ⟶ I(F Z)` of `F ⊣ I` followed by the counit `I(F Z) ⟶ Z` of `I ⊣ F`. I proved this composite equals \(\left(\sum_i \dim(S_i)^2\right)\cdot \mathrm{id}_Z\), which is invertible by `globalDim_ne_zero`. Each term reduces to a trace of `Sᵢ`. The left and right dimensions that appear are equal because the structure is spherical.
- **`centre_semisimple`** (`CentreSemisimple.lean`, `SemisimpleOfSplit.lean`):
  - Monomorphisms split in `C`, because the pairings of Hom spaces with each simple `Sⱼ` are nondegenerate.
  - So induced objects are injective in the centre, and with the retract result every monomorphism in the centre splits.
  - A general lemma then gives the decomposition, by induction on the dimension of `End(Z)`: in an abelian ℂ-linear category with finite-dimensional Hom spaces where every monomorphism splits, every object is a finite biproduct of simple objects.
- **`centre_finite_simples`**: every simple object of the centre has a nonzero map into some `I(Sᵢ)`, so it is isomorphic to one of the finitely many simple summands of the `I(Sᵢ)`. Taking one representative per isomorphism class gives the required list.

**New files** (added to `roots` in `lakefile.toml`): `CentreAdjoint.lean`, `CentreRetract.lean`, `SemisimpleOfSplit.lean`, `CentreSemisimple.lean`. The existing `CentreLeftAdj.lean` was also added to `roots`; I did not edit it.

# Summary of changes for run 31409916-2a78-4758-9736-a17892399e44


## Suggested follow-up

I reached this run’s time limit. Send “continue” to pick up where I left off.

# Summary of changes for run 8b097fb1-4755-46d5-a4d7-e9b88e45b57e
I did not fill in any of the three remaining sorries in `Gaps.lean`: `ds_lemma_4_3`, `centreData_exists` and `centreDataEven_exists` are still `sorry`. No Lean file was changed. All other modules, including the five proved even-parity exclusions, are untouched and still sorry-free. Since nothing new was built, there are no build results to report from this session.

**I found no reason to think any of the three is false as formalized.**
- `FusionRealization` and `SphericalStructure` match the real notions of a fusion category and a spherical structure.
- `IsRankOneExtension` describes the intended rings.
- Every field of `CentreData` and `CentreDataEven` holds for the data of an actual spherical fusion category, by the cited results (Ng–Schauenburg, the Bruillard–Ng–Rowell–Wang Cauchy theorem, Ostrik, Dong–Schopieray).

So there is no counterexample to prove instead.

**Choosing convenient values for the centre data doesn't get around the problem.** Both structures only ask for *some* data satisfying their identities, not the real Drinfeld centre. But the project already proves `CentreData.kappa_eq_N`: any such data forces \(\kappa = N\) whenever \(N\) and \(\kappa\) are both odd. Likewise, any `CentreDataEven` data implies the five exclusions. Building the data would therefore prove those results for every spherical fusion category. By `NOTES_section4_4.md` they are new results, and their only known proofs go through the Ng–Schauenburg indicator formula and the Cauchy theorem.

**What a complete proof needs.** None of the following is in Mathlib, and as far as I know none has been formalized in any proof assistant:
- the Drinfeld centre of a spherical fusion category is semisimple and rigid;
- Müger's theorem that the centre is modular, with the Verlinde formula and the \(SL(2,\mathbb Z)\) action;
- Vafa's theorem that the twists are roots of unity;
- Ng–Schauenburg's Frobenius–Schur indicator theory (Thm 4.1, Thm 5.5, Cor 8.2);
- the Galois symmetry of modular data and the Cauchy theorem;
- Ostrik's formal-codegree theorems, on which Dong–Schopieray Lemma 4.3 rests. The ring-level analogue of \(N \mid \kappa\) is false for near-group rings, so the categorical input can't be avoided.

Together this is a research-scale formalization, well beyond what I can finish here, so I stopped rather than build lower layers that would not close any of the three.

`GAPS_STATUS.md` (new, committed) has the field-by-field check, the argument that convenient values don't help, and the full list of what is missing. Two ways forward would need your decision: carry these results as named hypotheses (the project's existing design), or target a narrower statement.

# Summary of changes for run d9a0c873-1a47-4fbd-a45c-7ac6415b1efe
I proved all five even-parity exclusions (target 3). The other three sorries, `ds_lemma_4_3`, `centreData_exists` and `centreDataEven_exists`, are still in place. A full `lake build` succeeds, and those three are the only sorries left in the project. No theorem statements and no definitions in the existing modules were changed.

**Proved (no sorry):** `no_centreDataEven_N4_K12`, `N4_K16`, `N5_K20`, `N6_K18` and `N7_K28`. Each one depends only on the standard axioms plus the axioms that `native_decide` generates.

**How the exclusions are proved** (all in new files):
- **The functionals.** Instead of averaging over `Gal(L/ℚ(√s))`, I use the normalized trace `T` of a large cyclotomic field `ℚ(ζ_{M·2Gr})` that contains the centre's field `ℚ(ζ)`. The two coordinates are `T(ξ)` and `T(ξ g)/s`, where `g` is an explicit square root of `s`. It is built from quadratic Gauss sums, via Mathlib's `gaussSum_sq`, times `i` or `√2 = η₈ + η₈⁷` where needed. These rational linear maps go into `weak_duality`.
- **Finitely many roots to check.** The Cauchy field `hM_cauchy` says every prime dividing `M` divides `N(κ²+4N)`. From this, any root of unity whose order does not divide `2Gr` has both coordinates zero, because the relevant orders are not squarefree so `μ = 0` (`ntr_mul_root_eq_zero`). The bound `f ≤ 1` therefore only has to be checked on the `2Gr`-th roots of unity. `checkJ` does this exactly in integers, using `T(ω^n) = μ(o)/φ(o)`.
- **The branches.** `exists_branch` only gives `|t₂| ≤ N`, which is not enough: for example `t₂ = 1` with `(N, κ) = (4, 12)` gives only 73, which is below `W = 151/2`. So I proved `exists_t_two`: `t₂ = 1` when `N` is odd (from `no_nontrivial_selfdual`), and `t₂` is even when `N` is even (duality pairs up the simples). `branchOK` then checks every branch (sign of `2d − κ` against `g`, `ν = ±1`, admissible `t`).
- **Certificates.** These are the ones in the notes, adapted to my coordinates: `E⁻` for (4,12), (6,18) and (7,28); `A`, `B` and `±Z` for (4,16); `A` and `B` for (5,20). Before writing the Lean, I checked them for every branch in a Python script; that script is not part of the deliverable.

**New files:**
- `EvenCertificate.lean`: the executable checks, normalized traces, the vanishing lemma and the Gauss sums.
- `EvenExclusion.lean`: `exists_t_two` and the generic `CentreDataEven.false_of_certificate`.
- `EvenCertN4K12.lean`, `EvenCertN4K16.lean`, `EvenCertN5K20.lean`, `EvenCertN6K18.lean`, `EvenCertN7K28.lean`: the case data and the finite checks.

**Other edits:** `Gaps.lean` now imports the case files, its five proofs call them, and its docstring has a status note. I added the new modules to the `roots` list in `lakefile.toml` so they build. The largest check, (7,28) over 659,344 roots, takes about 4 minutes to compile.

**Not proved:**
- `ds_lemma_4_3` needs categorical input. `N ∣ κ` is false for fusion rings in general, for example the near-group rings already in the project.
- `centreData_exists` and `centreDataEven_exists` need the Drinfeld centre, Frobenius–Schur indicators, the Cauchy theorem and Ostrik's theorem, none of which are in Mathlib.
- Showing any of these three false would require building a fusion category in Lean. I found no counterexample, and I see no reason to think the statements are false as formalized.