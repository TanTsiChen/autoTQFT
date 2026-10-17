**No flagship qualifies:** 19 cards, with 16 refutations, two corollaries, and one unresolved question.

- **A601 REFUTED:** Ising gives \(r/D=3/4>5/8\).
- **A602 REFUTED:** \(TY(C_3^2)\) gives \(5/9\), outside the classical commuting-probability gaps.
- **A603 TRIVIAL:** The sharp integral-modular \(11/32\) bound follows from standard identities.
- **A604 REFUTED:** \(\mathrm{SO}(8)_2\) attains equality but has no Lagrangian algebra.
- **A605 REFUTED:** \(\mathrm{Rep}(S_3)\) defeats the proposed Ito–Michler subcategory conclusion.
- **A606 REFUTED:** \(\mathrm{Rep}(A_4)\) defeats adjoint nilpotence from Thompson divisibility.
- **A607 REFUTED:** \(\mathrm{Vec}_{A_5}\) has prime-power dimensions but is not solvable.
- **A608 REFUTED:** Dihedral groups have faithful degree two and unbounded pointed index.
- **A609 REFUTED:** \(\mathrm{Rep}(D_{10})\) defeats the proposed categorical Fitting radical.
- **A610 REFUTED:** \(\mathrm{Rep}(A_5)\) has \(|\rho|=3,\sigma=1\).
- **A611 REFUTED:** \(D(S_3)\boxtimes D(C_{11}\rtimes C_5)\) has \(|\rho|=4,\sigma=2\).
- **A612 REFUTED:** Twisted \(\mathrm{Vec}_{C_3}\) has an irrational regular indicator.
- **A613 REFUTED:** A twisted order-55 double has \(\nu_5(R)=705-220\sqrt5\).
- **A614 REFUTED:** Frobenius equality in \(\mathrm{Rep}(S_3)\) yields no dimension-three fusion subcategory.
- **A615 REFUTED:** Morita-equivalent categories have different prime-to-\(p\) counts.
- **A616 TRIVIAL, CONDITIONAL:** Double McKay counting follows from ordinary McKay in centralizers.
- **A617 REFUTED:** \(D(S_3)\) has exponent six but no order-six twist.
- **A618 REFUTED:** \(D(A_5)\)’s twist and degree prime graphs have different component counts.
- **A619 UNRESOLVED:** Integral modular categories might satisfy \(|\rho|\le2\sigma\).

The strongest proved corollary is
\[
\frac{\operatorname{rank}(C)}{\operatorname{FPdim}(C)}\le\frac{11}{32}
\]
for nonpointed integral modular \(C\), with equality exactly when \(\operatorname{FPdim}(C_{\rm ad})=8\) and every noninvertible simple has dimension two. It does not meet the flagship bar.

For A619, \(\rho\) collects primes dividing simple dimensions and \(\sigma\) is the largest number occurring in one dimension. Equality occurs in \(D(S_3)\), \(\mathrm{SU}(3)_3\), and explicit infinite families. The likeliest kill is a nonabelian twisted double with dispersed prime supports outside the tested families.

Evidence includes **306 group presentations, 517 condensation children, 194 walls, 4,278 mixed-product tests, and 115 rings**, plus symbolic high-power and independent fiber-product checks. Exact verification passed in `instrMCPdev`; inputs are unchanged. Complete SmallGroups and sporadic-double coverage remains missing, and literature retrieval failed. **No SURVIVES or novelty claim is made.**

Deliverables: [CARDS.md](CARDS.md), [FLAGSHIP.tex](FLAGSHIP.tex), and [reproduction instructions](README.md), with scripts and exact results saved alongside them.