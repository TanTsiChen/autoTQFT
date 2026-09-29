#!/bin/zsh
# Round-8 documentation update (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/SphericalBudget.lean" "$L/SquareMoment.lean" "$L/GaloisExchange.lean" "$L/RankOneAbsorption.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
for n in ['prototype/lean_budget/SphericalBudget.lean,claim-scoped','prototype/lean_budget/SquareMoment.lean,claim-scoped','prototype/lean_budget/GaloisExchange.lean,claim-scoped']:
    if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("`BasedRingIso.lean` (transport along based-ring isomorphisms) and `SphericalBridge.lean` (Corollary 4.5 for a spherical realization from the explicit centre interface `CentreData`) in the repository.",
    "`BasedRingIso.lean` (transport along based-ring isomorphisms), `SphericalBridge.lean` (Corollary 4.5 for a spherical realization from the explicit centre interface `CentreData`) `SphericalBudget.lean` (the ring-level classification of violators joined to the bridge: MB for spherical realizations with odd parameters, conditional on `CentreData`) `SquareMoment.lean` (the algebraic core of the even-parity square-moment reduction) and `GaloisExchange.lean` (a Galois automorphism exchanging the two roots of the dimension quadratic, with its exponent on a primitive root) in the repository.")
rep("with all eighteen modules: `lake build` gives \"Build completed successfully (8985 jobs)\"",
    "with all twenty-one modules: `lake build` gives \"Build completed successfully (8988 jobs)\"")
rep("`AxiomsAll6.lean`, which issues `#print axioms` for 233 declarations (231 report the three standard axioms, two definitions report `propext` only):",
    "`AxiomsAll10.lean`, which issues `#print axioms` for 258 declarations (255 report the three standard axioms, the two `DimNeZero.lean` non-vanishing lemmas report `propext` only, the definition `squareMomentWeight` reports `propext, Quot.sound`):")
rep("the 33 `SphericalBridge.lean` declarations and `IsRankOneExtension.isSubring_compl`). Summary:",
    "the 33 `SphericalBridge.lean` declarations, `IsRankOneExtension.isSubring_compl` and `one_le_coeff`, the seven `SphericalBudget.lean` theorems, the 13 `SquareMoment.lean` declarations and the four `GaloisExchange.lean` theorems). Summary:")
rep("| all 233 audited declarations (`AxiomsAll6.lean`;", "| all 258 audited declarations (`AxiomsAll10.lean`; three declarations need fewer axioms;")
# CentreData: oddness of M is derived, not assumed
rep("centre labels, twists of order dividing an odd $M$ with $s\\mid M$, forgetful multiplicities,",
    "centre labels, twists of order dividing an $M$ with $s\\mid M$ whose prime divisors divide $N(\\kappa^2+4N)$ (so $M$ is odd once $N$ and $\\kappa$ are; oddness is derived, not assumed), forgetful multiplicities,")
rep("twists of order dividing an odd common multiple $M$ of the twist order and $s$ (with a primitive root $\\zeta\\in\\mathbb C$),",
    "twists of order dividing a common multiple $M$ of the twist order and $s$ whose prime divisors divide $N(\\kappa^2+4N)$ (the BNRW Cauchy consequence; $M$ is therefore odd when $N$ and $\\kappa$ are, which is derived rather than assumed; with a primitive root $\\zeta\\in\\mathbb C$),")
# absorption row and item 14: one_le_coeff
rep("`IsRankOneExtension.self_dual`, `absorb_left`, `absorb_right`, `isSubring_compl` (`RankOneAbsorption.lean`) |",
    "`IsRankOneExtension.self_dual`, `absorb_left`, `absorb_right`, `isSubring_compl`, `one_le_coeff` (`RankOneAbsorption.lean`) |")
rep("the fact that $K=B\\setminus\\{X\\}$ is a fusion subring (`isSubring_compl`, added after the 2026-09-29 review) follow; positivity of the $d_c$ is not packaged as a lemma (it follows from the FP dimension).",
    "the fact that $K=B\\setminus\\{X\\}$ is a fusion subring (`isSubring_compl`) and positivity $d_c\\ge1$ of the absorption coefficients (`one_le_coeff`, from associativity of $(cX)X=c(XX)$ at the coefficient of $c$) follow; the last two were added after the 2026-09-29 review.")
# new §11.3 rows after the CentreData.cyclotomic row
rep("**Corollary 4.5 and Theorem 4.4 for spherical fusion realizations, conditional only on `CentreData`** | proved |",
    "**Corollary 4.5 and Theorem 4.4 for spherical fusion realizations, conditional only on `CentreData`** | proved |\n"
    "| `FPDim.violation_isRankOneExtension` (`SphericalBudget.lean`) | Theorem 3.9 repackaged: a violator has a maximizer $X$ with `IsRankOneExtension` and $2N+1\\le\\kappa$ (from the threshold $M\\ge3\\,\\mathrm{FPdim}K-\\operatorname{rank}K+1$ and $\\operatorname{rank}K\\le\\mathrm{FPdim}K$) | proved |\n"
    "| `SphericalRealization.no_centreData_of_violation`, `budget_of_centreData_odd` (`SphericalBudget.lean`) | **the odd-parity budget for spherical realizations**: a spherical realization of a violator whose maximizer has odd $N,\\kappa$ admits no `CentreData` (Corollary 4.5 would force $\\kappa=N<2N+1\\le\\kappa$); hence MB holds for every spherical realization whose rank-one maximizers have odd parameters and centre data | proved |\n"
    "| `FPDim.d_eq_coeff`, `sum_sq_erase_eq_rankOneN`, `rankOne_budget_iff`, `rankOne_not_budget_iff` (`SphericalBudget.lean`) | for a rank-one extension the FP dimensions of $K$ are the absorption coefficients ($d_c\\,d_X=N_{XX}^c\\,d_X$), and **Theorem 3.9 in the rank-one vocabulary, both directions**: MB holds iff $\\kappa\\le3N-\\operatorname{rank}K$ (equivalently, a violation iff $3N-\\operatorname{rank}K+1\\le\\kappa$) | proved |\n"
    "| `squareMomentA/B/C`, `squareMomentWeight`, `squareMoment_map_A/B`, `squareMoment_expand`, `squareMoment_B`, `squareMoment_A`, `squareMoment_P`, `squareMoment_W`, `squareMoment_P_rest`, `squareMoment_W_rest` (`SquareMoment.lean`) | **algebraic core of the even-parity reduction** (§4.4, *square moments*), in any field of characteristic zero with an automorphism $\\sigma$ exchanging the roots $d,d'$ and acting on twists by $\\theta\\mapsto\\theta^u$: from the indicator equations $A_i+dB_i=D\\,t_i$, $B_i+dC_i=D\\,\\nu_i$ and the equivariance $\\sigma(t_j)=t_{uj}$, $B_{uj}=\\kappa t_{uj}$ and $A_{uj}=2Nt_{uj}$; with $w_Z=(b_Z-ka_Z/2)^2$, $\\sum_Zw_Z\\theta_Z^{uj}=(d-d')(\\nu_{uj}-kt_{uj}/2)$ and, from the index-zero values $(A_0,B_0,C_0)=(2N^2,N\\kappa,2N+\\kappa^2)$, $\\sum_Zw_Z=2N+N^2k^2/2$; removing the two twist-one summands $\\mathbf 1,V$ gives $P_j$ and $W=2N+(N^2-1)k^2/2$ exactly as in §4.4 | proved (delegated to gpt-6-astra, re-verified) |\n"
    "| `exists_aut_ne_of_not_mem_bot`, `aut_root_eq_other_root`, `exists_aut_exchange_roots`, `exists_aut_exchange_roots_cyclotomic` (`GaloisExchange.lean`) | in a finite Galois extension of $\\mathbb Q$ a non-rational element is moved by some automorphism (fixed field of the full group is $\\mathbb Q$); an automorphism moving a root $d$ of $d^2=N+\\kappa d$ sends it to $\\kappa-d$; hence for irrational $d$ there is $\\sigma$ exchanging the two roots, and in $\\mathbb Q(\\zeta_M)$ it acts on $\\zeta$ by $\\zeta\\mapsto\\zeta^u$ with $(u,M)=1$: the automorphism $\\sigma_u$ that the even-parity reduction needs, now constructed rather than assumed | proved (delegated to gpt-6-astra, re-verified) |")
# item 15 tail -> item 16
rep("the mathematical content that remains unformalized is the construction of `CentreData` from the realization (the theory of $Z(\\mathcal C)$, its ribbon structure and the indicator formula). Carry external theorems as **named hypotheses**",
    "the mathematical content that remains unformalized is the construction of `CentreData` from the realization (the theory of $Z(\\mathcal C)$, its ribbon structure and the indicator formula). Item 16 joins this to the ring-level classification. Carry external theorems as **named hypotheses**")
rep("Then derive T3.19 and T3.20 as conditional theorems.",
    "Then derive T3.19 and T3.20 as conditional theorems.\n"
    "16. **Done (2026-09-29): the budget for spherical realizations with odd parameters** (`SphericalBudget.lean`, main workflow). `FPDim.violation_isRankOneExtension` repackages Theorem 3.9 (`violation_structure`): a violator has a maximizer $X$ with `R.IsRankOneExtension X`, $N_{XX}^X=M$ and $2N+1\\le\\kappa$, where $N=\\mathrm{FPdim}K$ and $\\kappa=M$ (the threshold $M\\ge3N-\\operatorname{rank}K+1$ together with $\\operatorname{rank}K\\le N$). `no_centreData_of_violation`: for a spherical realization $E$ of a violator, that $X$ has $N<\\kappa$, and if $N$ and $\\kappa$ are odd then `CentreData E X` is empty, because Corollary 4.5 (`CentreData.kappa_eq_N`) would give $\\kappa=N$. `budget_of_centreData_odd`: if every rank-one maximizer of $R$ has odd $N,\\kappa$ and centre data for $E$, then $R$ satisfies MB. This is the Lean form of the odd/odd half of Theorem 4.4's consequence for MB (§4.4), stated for spherical fusion realizations and conditional on the Drinfeld-centre inputs; the even-parity exclusions (square-moment certificates) and the construction of `CentreData` remain outside Lean. The converse is `FPDim.rankOne_budget_iff`: for a rank-one extension, MB holds iff $\\kappa\\le3N-\\operatorname{rank}K$, with the integrality and coefficient hypotheses of `rankOneExtension_budget_iff` discharged by absorption (`d_eq_coeff`); so Theorem 3.9 is available in both directions in the vocabulary of the bridge.")
# status row
rep("| Lean: Corollary 4.5 and Theorem 4.4 **for a spherical fusion realization**, conditional only on the explicit Drinfeld-centre interface `CentreData`",
    "| Lean: **MB for spherical realizations with odd parameters**, conditional on `CentreData`: a spherical realization of a violator with odd $N,\\kappa$ admits no centre data; Theorem 3.9 repackaged as `IsRankOneExtension` with $2N+1\\le\\kappa$ | proved (`SphericalBudget.lean`: `violation_isRankOneExtension`, `no_centreData_of_violation`, `budget_of_centreData_odd`, §11.5 item 16) | §11.5 |\n| Lean: Corollary 4.5 and Theorem 4.4 **for a spherical fusion realization**, conditional only on the explicit Drinfeld-centre interface `CentreData`")

# --- review4 (gpt-6-astra, 2026-09-29 evening) wording corrections ---
rep("| Lean: the number-theoretic step of Theorem 4.4 ($\\sigma_2$ negates $\\sqrt s$ for squarefree $s\\equiv5\\pmod 8$, $s\\mid M$) | proved (`cyclotomic_two_neg`) | §11.3 |",
    "| Lean: the number-theoretic step of Theorem 4.4 ($\\sigma_2$ negates $\\sqrt s$ for squarefree $s\\equiv5\\pmod 8$ with $s\\mid M$, $M$ odd, given a primitive $M$-th root $\\zeta$ and an automorphism with $\\sigma(\\zeta)=\\zeta^2$) | proved (`cyclotomic_two_neg`) | §11.3 |")
rep("conditional only on the explicit Drinfeld-centre interface `CentreData` (twists of finite order, the Ng–Schauenburg formula, indicator values, NS Cor. 8.2(ii), Cauchy divisibility, cyclotomic membership); all ring-side inputs derived from the realization |",
    "for a rank-one extension with odd $N,\\kappa$ (assumed), conditional on the explicit Drinfeld-centre interface `CentreData` (twists of finite order, the Ng–Schauenburg formula, indicator values, NS Cor. 8.2(ii), Cauchy divisibility, cyclotomic membership, the squarefree decomposition and modulus), whose existence is not formalized; the ring-side coefficients and $d^2=N+\\kappa d$ derived from the realization |")
rep("and the literal Cauchy statement (every prime dividing $M$ divides $N(\\kappa^2+4N)$) in place of",
    "and the numerical norm-divisibility consequence of the BNRW Cauchy theorem (every prime dividing $M$ divides $N(\\kappa^2+4N)$) in place of")
rep("replaces `Odd M`, `σ`, `hσ` by $E=\\mathbb Q(\\zeta_M)$ and the literal Cauchy statement and derives the rest",
    "replaces `Odd M`, `σ`, `hσ` by $E=\\mathbb Q(\\zeta_M)$ and the numerical consequence of the Cauchy theorem (the prime divisors of $M$ divide $N(\\kappa^2+4N)$) and derives the rest")
rep("the Ng–Schauenburg formula with $\\dim Z=\\mathrm{FPdim}\\,F(Z)$;",
    "the Ng–Schauenburg formula with $\\dim Z=\\dim F(Z)$ in the chosen spherical dimensions (read with $\\mathrm{FPdim}$ in the pseudo-unitary case);")
rep("(Ng–Schauenburg Thm 4.1 and Cor. 8.2(ii), the BNRW Cauchy theorem, pseudo-unitarity $\\dim=\\mathrm{FPdim}$, and the Galois theory of $\\mathbb Q(\\zeta_M)$ for $\\sigma_2$)",
    "(Ng–Schauenburg Thm 4.1 and Cor. 8.2(ii), the BNRW Cauchy theorem, the chosen spherical dimensions with $\\dim Z=\\dim F(Z)$, which is pseudo-unitarity $\\dim=\\mathrm{FPdim}$ only in the canonical specialization, and the Galois theory of $\\mathbb Q(\\zeta_M)$ for $\\sigma_2$)")
rep("What the interface still assumes and Mathlib cannot yet supply: the Drinfeld centre's finite list of simples with their twists, the forgetful multiplicities, and the Ng–Schauenburg indicator formula; item 15 isolates exactly these as `CentreData`.",
    "What the interface still assumes and Mathlib cannot yet supply: the Drinfeld centre's finite list of simples with their twists, the forgetful multiplicities, the Ng–Schauenburg indicator formula, the indicator normalizations and second-indicator values, the NS Cor. 8.2(ii) restriction on $K$, the Cauchy divisibility, cyclotomic membership, and the auxiliary squarefree and modulus choices; item 15 collects these as `CentreData`.")
rep("The Lean statement of the exclusion therefore starts from a spherical fusion category and assumes only the listed centre facts;",
    "The Lean statement takes an actual `SphericalRealization` parameter, assumes the rank-one and parity hypotheses, and takes the listed centre facts as supplied data whose existence is not formalized (the 2026-09-29 gpt-6-astra review classified each field as a literature statement, a consequence, or an auxiliary convention, the index-zero indicators being the auxiliary extension $\\nu_0=\\dim$); for such data $\\kappa=N$ is forced;")
rep("**Corollary 4.5 and Theorem 4.4 for spherical fusion realizations, conditional only on `CentreData`** | proved |",
    "**Corollary 4.5 and Theorem 4.4 for spherical fusion realizations of a rank-one extension with odd $N,\\kappa$, conditional on supplied `CentreData`** | proved |")
rep("every input is a field of `NearIntegralIndicatorData` and nothing else is assumed.",
    "every input is a field of `NearIntegralIndicatorData` (the fields include the parity and numerical setup) and, for `nearGroup_k_eq_one`, the relation $\\kappa=Nk$.")
rep("start from a `SphericalRealization` of a rank-one extension, derive the ring-side quantities from the category (dimension character, non-vanishing, absorption), and assume only the Drinfeld-centre inputs collected in `CentreData`.",
    "start from a `SphericalRealization`, assume the rank-one and parity hypotheses, derive the ring-side quantities from the category (dimension character, non-vanishing, absorption), and take the Drinfeld-centre inputs collected in `CentreData` as supplied data whose existence is not formalized.")
rep("from the interface (Corollary 4.5, Theorem 4.4); no theorem here starts from a spherical category | proved |",
    "from the interface (Corollary 4.5, Theorem 4.4); no theorem in `NearIntegralIndicator.lean` starts from a spherical category (the spherical form is `CentreData.kappa_eq_N`) | proved |")
rep("Status: (b)'s first lemma is in Lean; (b)'s quadratic coordinate, (c) and (d) are proved on paper with explicit constants (§4.4, *Tail bound and exact certificates*) and checked by exact rational arithmetic in Python, not in Lean.",
    "Status: the reduction identities of §4.4 ($B_j=\\kappa t_j$, $A_j=2Nt_j$, $P_j$, $W$; steps (i)–(iv) of the categorical reduction in algebraic form, with the equivariance, the induced unit $V$ and the index-zero moments as hypotheses) are in Lean (`SquareMoment.lean`, 2026-09-29); (b)'s first lemma is in Lean; (b)'s quadratic coordinate, (c) and (d) are proved on paper with explicit constants (§4.4, *Tail bound and exact certificates*) and checked by exact rational arithmetic in Python, not in Lean. The automorphism exchanging the roots is constructed in `GaloisExchange.lean` (`exists_aut_exchange_roots_cyclotomic`: for irrational $d$ in $\\mathbb Q(\\zeta_M)$, some $\\sigma$ has $\\sigma(d)=\\kappa-d$ and $\\sigma(\\zeta)=\\zeta^u$, $(u,M)=1$). Not yet in Lean: the moment-problem duality lemma (a), the passage from `CentreData`-type inputs to the remaining hypotheses of `SquareMoment.lean` (the equivariance field and the induced unit), and the coordinates and tail bound.")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  Eighteen modules; 233 audited declarations (231 on the three standard\n  axioms, two definitions on propext alone).\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Eighth round (same day).** `SphericalBudget.lean` joins the two halves
  of the Lean track. `violation_isRankOneExtension` repackages the
  Lean-checked Theorem 3.9: a violator has a maximizer X that is a rank-one
  extension with 2N + 1 <= kappa. `no_centreData_of_violation` and
  `budget_of_centreData_odd`: a spherical realization of a violator with odd
  N and kappa admits no centre data, since Corollary 4.5 would force
  kappa = N; hence MB holds for every spherical realization whose rank-one
  maximizers have odd parameters and centre data. `one_le_coeff` packages
  positivity of the absorption coefficients from associativity, and
  `rankOne_budget_iff` gives Theorem 3.9 in both directions in the rank-one
  vocabulary (MB iff kappa <= 3N - rank K). `SquareMoment.lean` (delegated
  to gpt-6-astra, re-verified) proves the algebraic core of the even-parity
  square-moment reduction: B_j = kappa t_j, A_j = 2N t_j from Galois
  equivariance, the completed-square moment P_j and the total mass W with the
  two twist-one summands removed. `GaloisExchange.lean` (same route)
  constructs the automorphism of a cyclotomic field exchanging the two roots
  of the dimension quadratic, with its exponent on the primitive root.
  Twenty-one modules; 258 audited declarations (255 on the three standard
  axioms, three on fewer). Even-parity exclusions and the construction
  of the centre data remain outside Lean. A second, narrowed gpt-6-astra
  review (completed) found no Lean issue in SubringRealization, BasedRingIso,
  the remaining CentreData fields or the new module, classified every
  CentreData field against Ng-Schauenburg, and listed report sentences that
  overstated "conditional only on CentreData"; the wording now states the
  rank-one and parity hypotheses separately and that the existence of the
  centre data is not formalized.

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 8): SphericalBudget.lean joins violation_structure (Theorem 3.9) to the spherical bridge: violation_isRankOneExtension (maximizer X is IsRankOneExtension with 2N+1 <= kappa), no_centreData_of_violation (spherical realization of a violator with odd N, kappa admits no CentreData), budget_of_centreData_odd (MB for spherical realizations with odd parameters, conditional on centre data). one_le_coeff (d_c >= 1 from associativity); rankOne_budget_iff (Theorem 3.9 both directions in the rank-one vocabulary). Second gpt-6-astra review (read-only, complete): no Lean issues; report wording corrected (rank-one and parity hypotheses stated separately, CentreData existence not formalized, oddness of M derived, Cauchy statement as numerical consequence, dim Z = dim F(Z), cyclotomic_two_neg hypotheses listed). SquareMoment.lean (gpt-6-astra, re-verified): algebraic core of the even-parity reduction (B_j = kappa t_j, A_j = 2N t_j, P_j, W). GaloisExchange.lean (gpt-6-astra, re-verified): automorphism exchanging the roots of d^2 = N + kappa d in Q(zeta_M), with sigma(zeta) = zeta^u, (u,M)=1. Twenty-one modules; 258 audited declarations (255 standard axioms, 3 on fewer)." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
