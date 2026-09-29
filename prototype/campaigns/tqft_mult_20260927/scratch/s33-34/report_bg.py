import sys
p = sys.argv[1]
s = open(p).read()
reps = [
# summary bullet
("It holds for weakly integral categories and for equal-dimension braided categories, with equality on every braided near-group with $m\\ge2$. The ring-level implication",
 "It holds for weakly integral categories and for equal-dimension braided categories, with equality on every braided near-group with $m\\ge2$. For pseudo-unitary braided categories it holds whenever $m$ is even (Proposition 5.3, a braid-trace bound; checked in-house, not refereed). The ring-level implication"),
# status table
("| No BG failure: 136 self-channels (session 31)",
 "| BG for pseudo-unitary braided categories when $m$ is even, or more generally when the self-channel braid signature has $\\lvert s\\rvert\\ne1$ | proved on paper (session 34; proof checked in-house, not refereed) | P5.3 |\n| BG for generated rank $\\le6$ and $m\\le5$ | 27 candidate rings, all excluded as braided using cited theorems; proposer-level calculation | §5.3 |\n| No BG failure: 136 self-channels (session 31)"),
# §5.2 new item and open content
("The open content of BG is therefore **braided categories that are not weakly integral and not generalized near-groups; for ribbon categories, of rank at least 4**.",
 """5. **Pseudo-unitary braided categories with even $m$** (campaign session 34, run `tqft-mult-34-20260928-224720`; the proof below was checked in the main workflow but has not been refereed).

> **Proposition 5.3 (braid-trace bound).** Let $\\mathcal C$ be a braided fusion category with a ribbon structure whose categorical dimensions equal the FP dimensions, for example the canonical ribbon structure of a pseudo-unitary braided category. Let $X\\ne\\mathbf 1$ be self-dual with $m=N_{XX}^X\\ge2$. On $\\mathrm{Hom}(X,X\\otimes X)$ the braiding $c_{X,X}$ has eigenvalues $\\pm\\rho$ with $\\rho^2=\\theta_X^{-1}$, of multiplicities $m_\\pm$. Put $s=m_+-m_-$. Then
> $$d_X\;\\ge\;m+\\bigl|\\,|s|-1\\,\\bigr| .$$

*Proof.* On each channel $\\mathrm{Hom}(Z,X\\otimes X)$ balancing gives $c_{X,X}^2=\\theta_Z\\theta_X^{-2}$, so $c_{X,X}$ is diagonalizable there with eigenvalues $\\pm\\theta_Z^{1/2}\\theta_X^{-1}$. These have modulus $1$, because the twists of a ribbon fusion category are roots of unity. Take the categorical trace of $c_{X,X}$ over $X\\otimes X$ channel by channel:
$$\\theta_X\\,d_X=\\operatorname{tr}(c_{X,X})=\\sum_Z d_Z\\operatorname{Tr}\\bigl(c_{X,X}|_{\\mathrm{Hom}(Z,X\\otimes X)}\\bigr)=s\\rho\\,d_X+E,\\qquad |E|\\le\\sum_{Z\\ne X}N_{XX}^Z d_Z=d_X(d_X-m).$$
The bound on $E$ uses $d_Z>0$. Dividing by $d_X$ gives $d_X-m\\ge|\\theta_X-s\\rho|\\ge\\bigl||s|-1\\bigr|$. $\\square$

*Consequences* (same hypotheses):
- if $m$ is even then $s$ is even, so BG holds;
- a scalar self-channel braid ($m_-=0$ or $m_+=0$) gives $d_X\\ge2m-1$;
- $|s|\\ge3$ gives $d_X\\ge m+2$, which is the side question of §5.3 in that sector;
- for $|s|=1$, $|\\theta_X-s\\rho|=|w\\mp1|$ with $w^2=\\theta_X^3$, so BG also holds when $\\theta_X^3=-1$ or $\\theta_X^3$ is a primitive cube root of unity.

A pseudo-unitary counterexample therefore needs odd $m\\ge3$ and $|s|=1$. The bound is attained by $\\mathrm{Rep}(A_4)$: $m=2$, $s=0$ (one copy of $X$ in $\\mathrm{Sym}^2X$, one in $\\Lambda^2X$), $d_X=3$. The positivity hypothesis is essential to the proof. The session's Fibonacci/Galois control shows that the trace identity with categorical dimensions does not survive substituting FP dimensions. Non-pseudo-unitary braided categories, and braided categories without a pivotal structure, are not covered. By the proof of T5.1, which uses only the maximizer, MB follows for pseudo-unitary braided categories whose maximal multiplicity $M$ is even. This is weaker than T3.20(a) but does not use Dong–Schopieray.

The open content of BG is therefore **braided categories that are not weakly integral and not generalized near-groups; for ribbon categories, of rank at least 4; for pseudo-unitary braided categories, odd $m\\ge3$ with $|s|=1$**."""),
# §5.3 census paragraph
("No failure was found. These are research checks, not a census.",
 "No failure was found. These are research checks, not a census.\n\n*Small-rank census (session 34).* For generated rank $\\le6$ and $m=2,\\dots,5$, two independently organized exact integer enumerations agree on 78 necessary generator graphs. Completing them gives 27 marked commutative based-ring cases in the failure region $h+R_X<m+1$. All 27 are excluded as braided, using cited theorems: 16 near-groups by Thornton; seven by a non-abelian FP splitting field (five $D_4$, two $S_5$); and four by a central $C_2$ de-equivariantization to a near-group that Thornton forbids. Formal-codegree tests give overlapping exclusions. One rank-6 ring has $m=3$ and $h+R_X=(5+\\sqrt5)/2$; its FP field is not cyclotomic. These are proposer-level calculations, not owner-certified proofs, and nothing is claimed for $m\\ge6$ or generated rank $\\ge7$. Evidence: session 34, `method-experiments/braided-gap-final-proof-audit/v0001/experiments/0001`."),
# §5.5 novelty
("The searches were not exhaustive. Specialists should be consulted before any priority claim.",
 "The searches were not exhaustive. Specialists should be consulted before any priority claim. Proposition 5.3 was not searched for separately. It is an elementary use of the braid-eigenvalue method of Ostrik's Lemma 2.3 and may be known to specialists."),
# §5.6 strategy
("Extending it to bound $h+R_X$ from below is the natural route. It covers pivotal braided categories, for example pseudo-unitary ones and their Galois conjugates.",
 "Proposition 5.3 carries this out for the trace of $c_{X,X}$ with positive dimensions. What remains in the pseudo-unitary case is odd $m$ with $|s|=1$; mixed-channel hexagons, pivotal rotation (indicator) constraints and Galois symmetry are the next tools. Galois conjugates, where some dimensions are negative, need a separate argument."),
]
for a, b in reps:
    n = s.count(a)
    if n != 1:
        sys.exit('count %d for: %s' % (n, a[:80]))
    s = s.replace(a, b)
open(p, 'w').write(s)
print('applied', len(reps))
