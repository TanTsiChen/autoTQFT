#!/bin/zsh
# Round-7 documentation update (run when no push gate is running).
set -e
W="$HOME/autoTQFT-data/work/checkouts/tqft-mult-search-dev"
L="$HOME/autoTQFT-data/work/multiplicity-budget/lean435"
cp "$L/BasedRingIso.lean" "$L/SphericalBridge.lean" "$L/Pivotal.lean" "$L/RankOneAbsorption.lean" "$L/lakefile.toml" "$W/prototype/lean_budget/"
cd "$W"
python - <<'EOF'
import pathlib
P=pathlib.Path('scripts/source_lifecycle_inventory.csv'); lines=P.read_text().splitlines()
for n in ['prototype/lean_budget/BasedRingIso.lean,claim-scoped','prototype/lean_budget/SphericalBridge.lean,claim-scoped']:
    if n not in lines: lines.append(n)
P.write_text('\n'.join([lines[0]]+sorted(set(lines[1:])))+'\n'); print("inventory ok")

R=pathlib.Path('docs/reports/multiplicity-budget-conjecture-2026-09-28.md'); t=R.read_text()
def rep(old,new):
    global t
    assert t.count(old)==1, old[:80]
    t=t.replace(old,new)
rep("and `FusionSubring.lean`, `SubringRealization.lean` (fusion subrings and closure of categorifiability under them) in the repository.",
    "`FusionSubring.lean`, `SubringRealization.lean` (fusion subrings and closure of categorifiability under them), `BasedRingIso.lean` (transport along based-ring isomorphisms) and `SphericalBridge.lean` (Corollary 4.5 for a spherical realization from the explicit centre interface `CentreData`) in the repository.")
rep("with all sixteen modules: `lake build` gives \"Build completed successfully (8983 jobs)\"",
    "with all eighteen modules: `lake build` gives \"Build completed successfully (8985 jobs)\"")
rep("`AxiomsAll4.lean`, which issues `#print axioms` for 191 declarations (189 report the three standard axioms, two definitions report `propext` only):",
    "`AxiomsAll6.lean`, which issues `#print axioms` for 233 declarations (231 report the three standard axioms, two definitions report `propext` only):")
rep("the `DimNeZero.lean`, `RankOneAbsorption.lean` and `RankOneSpherical.lean` declarations, and the 40 `SubringRealization.lean` declarations). Summary:",
    "the `DimNeZero.lean`, `RankOneAbsorption.lean` and `RankOneSpherical.lean` declarations, the 40 `SubringRealization.lean` declarations, the 8 `BasedRingIso.lean` declarations, the 33 `SphericalBridge.lean` declarations and `IsRankOneExtension.isSubring_compl`). Summary:")
rep("| `[propext, Classical.choice, Quot.sound]` | all 191 audited declarations (`AxiomsAll4.lean`; two definitions need only `propext`;",
    "| `[propext, Classical.choice, Quot.sound]` | all 233 audited declarations (`AxiomsAll6.lean`; two definitions need only `propext`;")
rep("Not yet proved: transport along a based-ring isomorphism to a separately presented ring (a based-ring isomorphism is a basis bijection under which the coefficients agree; `reindex` covers the bijection, the coefficient-agreement transport is the remaining API).",
    "Also proved: transport along a based-ring isomorphism to a separately presented ring (`FusionRingData.IsIso`, `Categorifiable.iff_of_isIso`, `BasedRingIso.lean`). The witness API of §11.5 item 8 is therefore complete.")
rep("Still open: transport along a based-ring isomorphism to a separately presented ring (coefficient agreement under the basis bijection).",
    "Transport along a based-ring isomorphism to a separately presented ring is proved as well (`FusionRingData.IsIso` = basis bijection with agreeing coefficients, unit and duality; `IsIso.reindex_eq`, `Categorifiable.iff_of_isIso`, `BasedRingIso.lean`). Nothing in this item remains open.")
rep("| `FusionRealization.Supp`, `supp_iff_decomp`, `supp_of_mono`, `supp_of_epi`, `supp_of_isLimit`, `supp_tensor`, `supp_rightDual`, `supp_leftDual`, `suppAbelian`, `suppRigidCategory`, `FusionRealization.sub`, `Categorifiable.sub` (`SubringRealization.lean`) | the objects supported on a fusion subring form an abelian rigid monoidal full subcategory realizing the subring; **categorifiability is closed under fusion subrings** | proved |",
    "| `FusionRealization.Supp`, `supp_iff_decomp`, `supp_of_mono`, `supp_of_epi`, `supp_of_isLimit`, `supp_tensor`, `supp_rightDual`, `supp_leftDual`, `suppAbelian`, `suppRigidCategory`, `FusionRealization.sub`, `Categorifiable.sub` (`SubringRealization.lean`) | the objects supported on a fusion subring form an abelian rigid monoidal full subcategory realizing the subring; **categorifiability is closed under fusion subrings** | proved |\n"
    "| `FusionRingData.IsIso`, `ext_of_data`, `IsIso.refl/symm/trans`, `IsIso.reindex_eq`, `Categorifiable.of_isIso`, `Categorifiable.iff_of_isIso` (`BasedRingIso.lean`) | based-ring isomorphisms (basis bijection with agreeing coefficients, unit, duality) and **transport of categorifiability along them** | proved |\n"
    "| `CentreData` (`SphericalBridge.lean`) | the Drinfeld-centre interface for a spherical realization of a rank-one extension, in $\\mathbb C$: centre labels, twists of order dividing an odd $M$ with $s\\mid M$, forgetful multiplicities, indicators, the Ng–Schauenburg formula with $\\dim Z=\\dim F(Z)$ and $\\dim\\mathcal C=\\sum\\dim(S_k)^2$, $\\nu_j(\\mathbf 1)=1$, $\\nu_1(V)=0$ for $V\\ne\\mathbf 1$, $\\nu_2\\in\\{\\pm1\\}$ on self-dual and $0$ on non-self-dual simples, NS Cor. 8.2(ii), BNRW Cauchy divisibility, cyclotomic membership of twists, $\\dim X$ and indicators; each field's docstring names its source | definition |\n"
    "| `CentreData.cyclotomic`, `toCyclotomicData`, `CentreData.kappa_eq_N`, `CentreData.k_eq_one` | $\\mathbb Q(\\zeta)\\subset\\mathbb C$ is a cyclotomic extension; the centre data of a spherical realization of $R(K,\\kappa)$ give a `NearIntegralCyclotomicData` (all ring-side fields derived: $d_c=N_{XX}^c$, $N$, $\\kappa$, $d=\\dim X$, $d^2=N+\\kappa d$); **Corollary 4.5 and Theorem 4.4 for spherical fusion realizations, conditional only on `CentreData`** | proved |")
rep("Item 14 supplies the non-vanishing and the absorption identities; remaining for the bridge: the Drinfeld centre's simples and twists, and the indicator formula.",
    "Item 14 supplies the non-vanishing and the absorption identities, and item 15 assembles the bridge; what remains categorical is exactly the content of `CentreData`.")
rep("What the interface still assumes and Mathlib cannot yet supply: the Drinfeld centre's finite list of simples with their twists, the forgetful multiplicities, and the Ng–Schauenburg indicator formula.",
    "What the interface still assumes and Mathlib cannot yet supply: the Drinfeld centre's finite list of simples with their twists, the forgetful multiplicities, and the Ng–Schauenburg indicator formula; item 15 isolates exactly these as `CentreData`.\n"
    "15. **Done (2026-09-29): the spherical bridge** (`SphericalBridge.lean`; delegated to gpt-6-astra and re-verified). `CentreData E X`, for a spherical realization `E` of a ring with distinguished `X`, collects in $\\mathbb C$ the inputs about $Z(\\mathcal C)$ that Mathlib cannot yet construct: the finite set of centre labels, twists of order dividing an odd common multiple $M$ of the twist order and $s$ (with a primitive root $\\zeta\\in\\mathbb C$), the forgetful multiplicities, the indicators with the Ng–Schauenburg formula ($\\dim Z=\\dim F(Z)$, $\\dim\\mathcal C=\\sum_k\\dim(S_k)^2$), $\\nu_j(\\mathbf 1)=1$, $\\nu_1(V)=0$ for $V\\neq\\mathbf 1$, $\\nu_2=\\pm1$ on self-dual and $0$ on non-self-dual simples, NS Cor. 8.2(ii) for the odd-dimensional integral part, the BNRW Cauchy divisibility, and membership of twists, $\\dim X$ and indicators in $\\mathbb Q(\\zeta)$. `CentreData.toCyclotomicData` builds a `NearIntegralCyclotomicData` over $\\mathbb Q(\\zeta)\\subset\\mathbb C$ (proved to be a cyclotomic extension from the primitive root), with every ring-side field derived from the realization by items 13–14 ($d_c=N_{XX}^c$, $N=\\sum d_c^2$, $\\kappa=N_{XX}^X$, $d=\\dim X$, $d^2=N+\\kappa d$, the unit coefficient, the sum splittings). Hence `CentreData.kappa_eq_N`: **for every spherical realization of a rank-one extension with odd $N$ and $\\kappa$, and every `CentreData`, $\\kappa=N$** (Corollary 4.5), and `CentreData.k_eq_one` (Theorem 4.4). The Lean statement of the exclusion therefore starts from a spherical fusion category and assumes only the listed centre facts; the mathematical content that remains unformalized is the construction of `CentreData` from the realization (the theory of $Z(\\mathcal C)$, its ribbon structure and the indicator formula).")
rep("| Lean: Corollary 4.5 and Theorem 4.4 assembled from the named categorical inputs",
    "| Lean: Corollary 4.5 and Theorem 4.4 **for a spherical fusion realization**, conditional only on the explicit Drinfeld-centre interface `CentreData` (twists of finite order, the Ng–Schauenburg formula, indicator values, NS Cor. 8.2(ii), Cauchy divisibility, cyclotomic membership); all ring-side inputs derived from the realization | proved (`CentreData.kappa_eq_N`, `CentreData.k_eq_one`, §11.5 item 15) | §11.5 |\n| Lean: Corollary 4.5 and Theorem 4.4 assembled from the named categorical inputs")
rep("is `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one` in `NearIntegralIndicator.lean` (§11.5, item 10): every input is a field of `NearIntegralIndicatorData` and nothing else is assumed.",
    "is `NearIntegralIndicatorData.kappa_eq_N` and `nearGroup_k_eq_one` in `NearIntegralIndicator.lean` (§11.5, item 10): every input is a field of `NearIntegralIndicatorData` and nothing else is assumed. Since 2026-09-29 (late) the statement also exists **for a spherical fusion realization**: `CentreData.kappa_eq_N` and `CentreData.k_eq_one` (`SphericalBridge.lean`, §11.5 item 15) start from a `SphericalRealization` of a rank-one extension, derive the ring-side quantities from the category (dimension character, non-vanishing, absorption), and assume only the Drinfeld-centre inputs collected in `CentreData`.")

rep("dimensions of the labelled simples are nonzero (ENO Thm 2.3 in the semisimple pivotal setting: the coevaluation and the pivotal evaluation are nonzero elements of the one-dimensional spaces",
    "dimensions of the labelled simples are nonzero (the elementary argument preceding ENO Thm 2.3, in the semisimple pivotal setting: the coevaluation and the pivotal evaluation are nonzero elements of the one-dimensional spaces")
rep("`dimS_ne_zero`: in a spherical realization every labelled simple has nonzero dimension (the elementary form of ENO Thm 2.3:",
    "`dimS_ne_zero`: in a spherical realization every labelled simple has nonzero dimension (the elementary argument that precedes ENO Thm 2.3, which itself concerns squared norms and the global dimension:")
rep("`IsRankOneExtension R X` records a rank-one extension by two conditions ($X\\ne\\mathbf 1$; $N_{cX}^e=0$ for $c,e\\ne X$), from which self-duality of $X$ and the absorption coefficients follow.",
    "`IsRankOneExtension R X` records a rank-one extension by two conditions ($X\\ne\\mathbf 1$; $N_{cX}^e=0$ for $c,e\\ne X$), from which self-duality of $X$, the absorption coefficients and the fact that $K=B\\setminus\\{X\\}$ is a fusion subring (`isSubring_compl`, added after the 2026-09-29 review) follow; positivity of the $d_c$ is not packaged as a lemma (it follows from the FP dimension).")
rep("| `FusionRingData.IsRankOneExtension`, `rankOneKappa`, `rankOneN`, `IsRankOneExtension.self_dual`, `absorb_left`, `absorb_right` (`RankOneAbsorption.lean`) |",
    "| `FusionRingData.IsRankOneExtension`, `rankOneKappa`, `rankOneN`, `IsRankOneExtension.self_dual`, `absorb_left`, `absorb_right`, `isSubring_compl` (`RankOneAbsorption.lean`) |")
rep("`PivotalStructure` is a natural isomorphism $X\\cong X^{**}$ with explicit unit and tensor comparisons (built from Mathlib's `rightDualTensorIso`, `rightDualIso` and adjoint mates; the chosen right-dual instance is given local priority so one dual family is used throughout),",
    "`PivotalStructure` is a natural isomorphism $X\\cong X^{**}$ with explicit unit and tensor comparisons (built from Mathlib's `rightDualTensorIso`, `rightDualIso` and adjoint mates; the rigid structure's right-dual instance is given raised priority, globally since the 2026-09-29 review found that importing files would otherwise elaborate $(\\mathbf 1)^*$ with Mathlib's unit instance and mismatch `piv`), and the traces are the two pivotal traces of Ng–Schauenburg §2 in Mathlib's `ExactPairing` conventions;")
R.write_text(t); print("report ok")

P=pathlib.Path('docs/reports/tqft-multiplicity-campaign-2026-09-27.md'); t=P.read_text()
anchor="  modules; 191 audited declarations (189 on the three standard axioms, two\n  definitions on propext alone).\n\n"
assert t.count(anchor)==1
t=t.replace(anchor, anchor+'''- **Seventh round (same day).** `BasedRingIso.lean`: based-ring
  isomorphisms and transport of categorifiability along them, completing the
  witness API. `SphericalBridge.lean`: `CentreData`, the explicit interface of
  Drinfeld-centre inputs (twists, forgetful multiplicities, indicators with
  the Ng-Schauenburg formula, indicator normalizations, NS Cor. 8.2(ii),
  Cauchy divisibility, cyclotomic membership) for a spherical realization of
  a rank-one extension; from it, with all ring-side quantities derived from
  the realization, `CentreData.kappa_eq_N` proves Corollary 4.5 and
  `CentreData.k_eq_one` Theorem 4.4 for spherical fusion realizations. The
  unformalized remainder is the construction of `CentreData` from the
  realization, i.e. the theory of the centre. A gpt-6-astra review of the
  day's modules (cut short by an upstream rate limit, findings salvaged from
  its log) confirmed the trace conventions against Ng-Schauenburg §2 and the
  non-vanishing proof, and led to three fixes: the ENO citation now points to
  the elementary argument preceding Theorem 2.3, the complement of X is
  packaged as a fusion subring, and the pivotal file's dual-instance priority
  is global so importing files elaborate the unit's dual consistently.
  Eighteen modules; 233 audited declarations (231 on the three standard
  axioms, two definitions on propext alone).

''')
P.write_text(t); print("campaign ok")
EOF
cp docs/reports/multiplicity-budget-conjecture-2026-09-28.md "$HOME/autoTQFT-data/work/multiplicity-budget/report-draft.md"
python scripts/task_ledger.py note T-TQFT-MULT-SEARCH-20260927 "Main workflow (formal Lean track, round 7): BasedRingIso.lean (IsIso, reindex_eq, Categorifiable.iff_of_isIso: witness API complete) and SphericalBridge.lean (CentreData interface in C for a spherical realization of a rank-one extension; toCyclotomicData derives all ring-side fields; CentreData.kappa_eq_N = Corollary 4.5 and CentreData.k_eq_one = Theorem 4.4 for spherical fusion realizations, conditional only on the centre inputs). Delegated to gpt-6-astra, re-verified. Review (partial, rate-limited) findings applied: ENO citation, isSubring_compl, global dual-instance priority. Eighteen modules; 233 audited declarations (231 standard axioms, 2 propext only)." | tail -1 | cut -c1-60
source .autotqft/env.local 2>/dev/null || true
"${AUTOTQFT_PYTHON:-python}" -B scripts/source_lifecycle_inventory.py --check | tail -1
git status --short
