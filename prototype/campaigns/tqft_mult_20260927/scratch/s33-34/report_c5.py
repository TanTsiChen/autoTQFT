import sys
p = sys.argv[1]
s = open(p).read()
a = "The tqft-mult-30 ledger (`budget-near-obstructions`) reaches the same list of remaining groups for $|G|\\le8$:"
b = ("*A proposed pseudo-unitary exclusion of $R(C_5,15)$* (campaign sessions 33 and 35; not accepted). "
"Session 33 argued that no pseudo-unitary fusion category has the ring $R(C_5,15)$. Here $d=(15+7\\sqrt5)/2$ and $\\operatorname{Norm}(D)=1225=5^2\\cdot7^2$. The argument has four steps:\n\n"
"1. Induction to the centre, Galois symmetry and integrality force five central invertibles.\n"
"2. A symmetric (hence Tannakian) central $C_5$ would descend to a simple of dimension $d/5$, of norm $-1/5$.\n"
"3. Otherwise the nondegenerate $C_5$ factors off, leaving 20 twists. The first two Frobenius–Schur indicator identities force the rational moments $(R_1,R_2)\\in\\{(-15,13),(-15,-1),(6,-22),(6,-8)\\}$.\n"
"4. By the spherical Cauchy theorem the twist orders involve only the primes 5 and 7. Such roots of unity have normalized trace $\\mu(e)/\\varphi(e)\\ge-1/4$, so each moment is $\\ge-5$, a contradiction.\n\n"
"Session 35 audited the argument adversarially. The same chain, run on categorified controls ($R(C_3,6)$, $R(C_5,5)$, $R(C_4,4)$, $R(C_3,3)$, $R(C_2,2)$ and Tambara–Yamagami), excludes none of them. Every step was re-derived with exact arithmetic, and no failing step was found. "
"The primary-text hypotheses of the cited categorical theorems (induced unit, Galois action on $T$, indicators, descent, spherical Cauchy) have **not** been verified. So $R(C_5,15)$ stays **open** in the table above. If the argument is confirmed, it would be the first exclusion of a $k=3$ near-group for a prime $p\\equiv1\\bmod4$, in the pseudo-unitary case. Evidence: session 33, `method-experiments/obstruction-adversarial-replay/v0001/experiments/0003`; session 35, `method-experiments/c5-adversarial-audit/v0001/experiments/0001`.\n\n"
+ a)
assert s.count(a) == 1
s = s.replace(a, b)
a2 = "| 5 | $C_5$ | **open** for every $k\\ge3$: $R(C_5,15)$, $\\sigma=(105\\sqrt5-243)/2$; … | $5\\equiv1\\bmod4$, so Schopieray Prop 4.4–4.5 do not apply |"
b2 = "| 5 | $C_5$ | **open** for every $k\\ge3$: $R(C_5,15)$, $\\sigma=(105\\sqrt5-243)/2$; … | $5\\equiv1\\bmod4$, so Schopieray Prop 4.4–4.5 do not apply. A proposed pseudo-unitary exclusion of $R(C_5,15)$ is under review (below). |"
assert s.count(a2) == 1
s = s.replace(a2, b2)
open(p, 'w').write(s)
print('ok')
