# Equal-ladder operator bounds and a rigorously structured finite-field question

This derivation is for the present honeycomb Hamiltonian, not the canonical-weight history. Numerical premises (finite coefficient minima and separations) must be checked in original output; evaluated endpoints are binary64, not interval enclosures.

Write K=sum_ij T_ij B_i† B_j, T with zero diagonal, N=sum n_i, Dtot=sum D_i, and lambda=min eig(T). Because B†B=n-D,

    K+U Dtot-lambda N = B†(T-lambda I)B+(U-lambda)Dtot.

For U>=lambda and V>=0 this implies E_N(h)>= (lambda+h)N. At U=V=0 the exact vacuum threshold is h_v=-lambda, attained by physical N1. Unlike the canonical-weight operator the high-charge threshold is reflected, not doubled. With C reversing n=0,1,2 and A=C followed by complex conjugation, A K A^-1=K. On a periodic degree-three nearest-neighbor graph,

    f_(2M-N)=f_N+(U+6V)(M-N),
    A H(h,U,V) A^-1=H(-h-U-6V,U,V)+M(2h+U+6V).

For V=0 this holds for open graphs too. Thus the spin-balanced field on a periodic graph is h=-U/2-3V. Scalar constants are retained. The checked matrix identity is in validation.json. For U=V=0, E_N(h)>=lambda min(N,2M-N)+hN, useful to exclude distant sectors but not to assume convexity.

## Original 3x3, U=V=0: exact onset organization

At the seed hoppings, the least coefficient modes are on disjoint sublattices: A at positive-translation k=(2,1), B at (1,2), each with equal magnitude 1/3 on its nine sites. The A-B Bloch coupling vanishes there. Their common eigenvalue is

    lambda=3 t2 cos(phi)-3 sqrt(3) t2 sin(phi).

Let delta be the positive coefficient separation to the next mode. At h=-lambda the positive identity above requires Dtot=0 and only those two lowering modes. On the D=0 support an embedding into canonical Fock coordinates is a proof device only: K's positive quadratic term has the same zero-action condition, and hard-core occupancy permits at most one particle in each disjoint-sublattice mode. Two particles in one uniformly supported mode would have nonzero coincident amplitude. Different sublattice populations cannot cancel it. Therefore the global zero group has charge multiplicities (N0,N1,N2)=(1,2,1). It is NOT a neutral fourfold degeneracy. The unique N2 state is one particle in each mode; its energy f2=2lambda and Dtot=0. No state/band/local-level projection is used in any physical solve. The reflected saturation boundary has (N34,N35,N36)=(1,2,1).

## A sufficient finite N2 plateau, including ALL distant charges

This is stronger than existence of an unspecified neighborhood. Let l=9, b_A,b_B the two normalized collective lowering modes, and assume -lambda>=delta>0. The operator inequality T-lambda I >= delta(I-P) gives

    Q=K-lambda N >= delta[N-b_A†b_A-b_B†b_B]+(-lambda-delta)Dtot
                      >= delta[N-b_A†b_A-b_B†b_B].

Gauge rotations remove each mode's site phases. Within either sublattice, b†b=S+_total S-_total/(2l). The maximum collective spin is l, so at sublattice charge n_s,

    b_s†b_s <= n_s(2l-n_s+1)/(2l).

Hence in total charge n,

    Q >= delta q(n),
    q(n)=[floor(n/2)(floor(n/2)-1)+ceil(n/2)(ceil(n/2)-1)]/(2l).

This is valid on the full C3 tensor product, all n=0,...,36. For n>=3, q(n)>=(n-2)/l. At h=-lambda-epsilon with 0<epsilon<delta/l,

    E_n(h)-E_2(h) >= (n-2)(delta/l-epsilon)>0  (n>=3).

N0 and N1 lie respectively 2epsilon and epsilon above N2. Thus this entire open interval selects N2 globally, without extrapolating from adjacent charges or a thin torus. The bound also supplies a minimum charge-changing separation min(epsilon,delta/l-epsilon). At its midpoint this is epsilon, attained by N1. Neutral separation still requires the complete N2 spectrum; it is not inferred from this charge bound. This fixed-two-particle plateau is not a finite-density thermodynamic phase. Whether the supplied h=2.3 lies in a broader N2 or another plateau is a different numerical question.

## Compatible operator statement from the square history

For V=0, the same first identity proves f2>=2lambda if U>=lambda. If U<lambda, choose an N2 symmetric physical amplitude matrix A_ij=v_i v_j for a minimum coefficient mode v, with the diagonal A_ii denoting actual local n_i=2 amplitude. Equal lowering makes the positive term vanish and Dtot strictly positive, so f2<2lambda. This rederives the history's criterion independently for this graph. Binding alone does not exclude larger clusters or establish a pair plateau. Only this operator argument transfers; no square spectrum or state does.
