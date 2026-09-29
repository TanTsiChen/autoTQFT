import sys
p = sys.argv[1]
s = open(p).read()
anchor = "The tqft-mult-30 ledger (`budget-near-obstructions`) reaches the same list of remaining groups for $|G|\\le8$:"
add = ("*A proposed family exclusion for odd $k$* (campaign session 37; conditional on the same unverified premises). "
"For a near-group $R(C_p,kp)$ one has $\\operatorname{Norm}(D)=p^2(pk^2+4)$. The session proposed the following:\n\n"
"> Let $p$ be an odd prime and $k$ odd. If a pseudo-unitary fusion category with ring $R(C_p,kp)$ has all $p$ invertibles lifting to its Drinfeld centre, then $k=1$.\n\n"
"The argument runs as follows. When $p$ and $k$ are odd, $\\operatorname{Norm}(D)$ is odd. By the Cauchy theorem the twist exponent of the centre is then odd, so squaring is a Galois automorphism. That relates the second Frobenius–Schur moment of $\\rho$ to the first, and comparing the radical parts gives $\\nu_2(\\rho)=k$. But $\\nu_2(\\rho)=\\pm1$ because $\\rho$ is self-dual. "
"A restriction/adjunction lemma and a finite type computation force the lifting hypothesis for every odd prime $p\\le47$ and odd $k\\in\\{3,\\dots,11\\}$. The chain excludes none of the 30 prime controls at $k=1,2$. For $k=2$ the odd-exponent step is unavailable, as it must be, since $R(C_3,6)$ exists. "
"The same session gave a conditional exclusion of $R(C_4,12)$: $\\operatorname{Norm}(D)=640$, and the forced moments need at least 64 roots of unity while only 62 are available. It also pruned $R(C_6,18)$ to 42 central-fermion inventories. "
"None of this changes the table: every case stays **open** until the premises are verified. Those premises are the induced-unit decomposition, the Galois action on $T$ for the anomaly-free centre, the spherical Cauchy theorem and the Ng–Schauenburg indicator formula. The main workflow checked the Cauchy theorem as stated in the abstract of arXiv:1310.7050. Evidence: session 37, `method-experiments/odd-prime-galois-closure/v0001/experiments/0001`.\n\n")
assert s.count(anchor) == 1
s = s.replace(anchor, add + anchor)
open(p, 'w').write(s)
print('ok')
