# Independent check of the A619 counterexample (own code; reads only the published parameters).
import itertools, sympy
Rb={(0,1):[3,5,7,11,13],(1,0):[17,19,23,29,31],(1,1):[37,41,43,47,53]}
U=[(0,1),(1,0),(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(2,1),(4,1),(6,1)]
qs=[59,61,67,71,73,79,83,89,97,101,103,107]
Q=1
for x in qs: Q*=x
q=48*Q+1
assert sympy.isprime(q) and all(sympy.isprime(x) for x in qs)
# primes of |G| = 2, R primes, q_k, q ; Z(G)=1 so rho = all of them
rho=1+15+12+1
# element types: a in (Z/8)^2, c pattern: which C_{q_k} components nonzero (only matters on coords fixed by a)
best=0
for a in itertools.product(range(8),repeat=2):
    movedR=[p for l,ps in Rb.items() if (l[0]*a[0]+l[1]*a[1])%2 for p in ps]
    fixA=[k for k,u in enumerate(U) if (u[0]*a[0]+u[1]*a[1])%8==0]
    for cmask in range(1<<len(fixA)):
        fixed=[k for i,k in enumerate(fixA) if not cmask>>i&1]   # c_k=0 keeps N_k fixed
        anyNmoved=len(fixed)<12
        # generic b in B_h, full support on fixed coords: C_H(b) = A-part kernel ∩ ... ; index primes:
        # q_k for each fixed N_k (C_{q_k} acts on it), 2 if some fixed coord has A-kernel != A
        fixedRcoords=[l for l in Rb if (l[0]*a[0]+l[1]*a[1])%2==0]
        two = bool(fixedRcoords) or any(U[k]!=(0,0) for k in fixed)  # every u_k nonzero mod 8 -> kernel proper
        s=len(movedR)+len(fixed)+(1 if anyNmoved else 0)+(1 if two else 0)
        best=max(best,s)
print("rho",rho,"sigma_upper(class/generic)",best,"2sigma",2*best,"violates",rho>2*best)
