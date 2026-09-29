import sys
p = sys.argv[1]
s = open(p).read()
start = s.index("A pseudo-unitary counterexample therefore needs odd $m\\ge3$ and $|s|=1$.")
end = s.index("\n\n", start)
add = ("\n\n*The remaining sector is not empty* (session 36). $\\mathrm{Rep}(\\mathbb F_q\\rtimes\\mathbb F_q^\\times)$ for odd $q$ has $m=q-2$, $s=1$ and $d_X=q-1=m+1$, so odd $m$ with $|s|=1$ contains categories attaining BG with equality. "
"Session 36 also gave a proposer-level argument, not re-derived here, that $m=3$ and $\\theta_X=1$ force $d_X\\ge4$.\n\n"
"*Galois form* (session 36; checked in-house). The positivity hypothesis can be weakened. For any ribbon fusion category and any field automorphism $\\sigma$, applying $\\sigma$ to the trace identity gives\n"
"$$d_X(d_X-m)\\ \\ge\\ |\\sigma(q_X)|\\,\\bigl|\\sigma(\\theta_X)-s\\,\\sigma(\\rho)\\bigr| .$$\n"
"Here $q_X$ is the categorical dimension. The proof uses two facts: conjugated dimensions are characters of the fusion ring, so $|\\sigma(q_Z)|\\le d_Z$, and conjugated twists are roots of unity. So if some conjugate of $q_X$ has modulus $d_X$, the conclusion of Proposition 5.3 holds for that $X$, even if the category is not pseudo-unitary.")
s = s[:end] + add + s[end:]
open(p, 'w').write(s)
print('ok')
