"""Exact certificates for round 9 B. Run only after the saved novelty audit.

Finite-field and cyclotomic computations check data of cited categories;
they do not construct VOAs, Hamiltonian thermodynamic limits, or F-symbols.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd, isqrt, lcm
from pathlib import Path
import datetime as dt
import hashlib
import json

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
X = sp.Symbol("x")

def save(name, data):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")

def conv(a, b):
    assert len(a) == len(b)
    n = len(a)
    return [sum(a[j] * b[(i-j) % n] for j in range(n)) for i in range(n)]

def cpow(a, k):
    ans = [1] + [0] * (len(a)-1)
    for _ in range(k):
        ans = conv(ans, a)
    return ans

def cycle_decomposition(mults):
    """Reconstruct full eigenvalue multiplicities, not just selected traces."""
    N = len(mults)
    residual = list(mults)
    cycles = {}
    for m in reversed(sp.divisors(N)):
        primitive = [N*j//m for j in range(m) if gcd(j, m) == 1]
        # gcd(0,1)=1 handles the eigenvalue 1.
        values = {residual[j] for j in primitive}
        if len(values) != 1:
            return None
        k = values.pop()
        if k < 0:
            return None
        cycles[m] = k
        for j in range(m):
            residual[N*j//m] -= k
    assert not any(residual)
    reconstruction = [0] * N
    for m, k in cycles.items():
        for j in range(m):
            reconstruction[N*j//m] += k
    assert reconstruction == list(mults)
    return cycles

def cyclo_sum(mults, power):
    N = len(mults)
    counts = Counter()
    for e, k in enumerate(mults):
        counts[(e*power) % N] += k
    p = sp.Poly.from_dict({(e,): k for e, k in counts.items() if k}, X, domain=sp.ZZ)
    return p.rem(sp.Poly(sp.cyclotomic_poly(N, X), X, domain=sp.ZZ)).as_expr()

def spin_certificates():
    # Four actual unitary Ising categories: theta_sigma=zeta16^m.
    P, W = [1]+[0]*15, [1]+[0]*15
    for m in (1, 3, 5, 7):
        p, w = [0]*16, [0]*16
        p[0] = p[8] = p[m] = 1
        w[0] = w[8] = 1
        w[m] = 2
        P, W = conv(P, p), conv(W, w)
    assert sum(P) == 81 and sum(W) == 256
    toric8 = [0]*16
    for a, b in product(range(8), repeat=2):
        toric8[(2*a*b) % 16] += 1
    masked = conv(P, cpow(toric8, 5))
    masked_w = conv(W, cpow(toric8, 5))
    cycles = cycle_decomposition(masked)
    assert cycles is not None
    assert cyclo_sum(masked_w, 8) == 0
    assert cycle_decomposition(conv(P, cpow(toric8, 4))) is None
    semion_double = [2, 1, 0, 1]
    assert cycle_decomposition(semion_double) is None
    assert cyclo_sum(semion_double, 2) == 0
    save("spin_certificates.json", {
        "B902": {
            "category": "I_1 x I_3 x I_5 x I_7 x D(C8)^5",
            "center_justification": "Ising Witt classes form Z/16, with [I_m]=m[I_1]; sum m=16. See DMNO Section 6.4.",
            "rank": sum(masked), "global_dimension": sum(masked_w),
            "twist_denominator": 16, "spin_multiplicities": masked,
            "dimension_squared_multiplicities": masked_w,
            "permutation_cycles": cycles,
            "unweighted_traces": {str(n): str(cyclo_sum(masked, n)) for n in (1, 2, 4, 8, 16)},
            "tau8": 0, "minimum_C8_mask_power_in_this_family": 5,
            "physical_conclusion": "Violates the necessary stoquastic Gauss-sum positivity condition in Seo et al.; no assertion about general SSE sign-freeness."
        },
        "B903": {"double_semion_twists": ["1", "1", "i", "-i"], "tau2": 0, "permutation_spectrum": False},
        "P_unmasked": {"rank": sum(P), "traces": {str(n): str(cyclo_sum(P, n)) for n in (1, 2, 4, 8, 16)}},
    })

def cyclic_twists():
    records = []
    for n in range(1, 13):
        for k in range(n):
            # Standard normalized C_n cocycle exponent, in Z/n.
            def omega(a, b, c):
                return k*a*((b+c)//n) % n
            for a, b, c, d in product(range(n), repeat=4):
                assert (omega(b,c,d) - omega((a+b)%n,c,d)
                        + omega(a,(b+c)%n,d) - omega(a,b,(c+d)%n)
                        + omega(a,b,c)) % n == 0
            phases = [(k*a*a + n*a*b) % (n*n) for a, b in product(range(n), repeat=2)]
            N = lcm(*(n*n//gcd(e,n*n) for e in phases))
            ms = [0]*N
            for e in phases:
                ms[e*N//(n*n)] += 1
            for power in range(1, N+1):
                if gcd(power, N) == 1:
                    assert cyclo_sum(ms, power) == n
            cycles = cycle_decomposition(ms)
            records.append({"n": n, "cocycle_k": k, "rank": n*n,
                            "twist_order": N, "coprime_Gauss_sums": n,
                            "permutation_spectrum": cycles is not None})
    save("cyclic_twisted_doubles.json", records)

def binary_twists():
    """All 128 H^3(C2^3,U1) representatives; projective character dimensions."""
    els = list(product(range(2), repeat=3))
    records = []
    for coeff in product(range(2), repeat=7):
        def omega(a, b, c):
            return (sum(coeff[i]*a[i]*b[i]*c[i] for i in range(3))
                    + coeff[3]*a[1]*b[0]*c[0]
                    + coeff[4]*a[2]*b[0]*c[0]
                    + coeff[5]*a[2]*b[1]*c[1]
                    + coeff[6]*a[0]*b[1]*c[2]) % 2
        def add(a,b): return tuple(x^y for x,y in zip(a,b))
        for a,b,c,d in product(els, repeat=4):
            assert (omega(b,c,d)+omega(add(a,b),c,d)+omega(a,add(b,c),d)
                    +omega(a,b,add(c,d))+omega(a,b,c)) % 2 == 0
        ms, ws, dims = [8,0,0,0], [8,0,0,0], Counter({1:8})
        for g in els[1:]:
            def alpha(a,b): return (omega(g,a,b)+omega(a,b,g)+omega(a,g,b)) % 2
            radical = [a for a in els if all(alpha(a,b)==alpha(b,a) for b in els)]
            number = len(radical)
            d = isqrt(8//number)
            assert number*d*d == 8 and number % 2 == 0 and g in radical
            exponents = (0,2) if omega(g,g,g)==0 else (1,3)
            for e in exponents:
                ms[e] += number//2
                ws[e] += number*d*d//2
            dims[d] += number
        assert sum(ws) == 64
        assert cyclo_sum(ws,1)==8 and cyclo_sum(ws,3)==8
        records.append({"cocycle_bits": coeff, "rank": sum(ms), "dimensions": dict(dims),
                        "twists": ms, "weighted_twists": ws,
                        "tau2": int(cyclo_sum(ws,2)),
                        "permutation_spectrum": cycle_decomposition(ms) is not None})
    save("binary_twisted_doubles.json", records)

def boundary_certificate():
    p = 3
    vectors = list(product(range(p), repeat=4))
    def q(v): return (v[0]*v[1]+v[2]*v[3]) % p
    def swap(v): return (v[1],v[0],v[3],v[2])
    planes = set()
    lagrangians = set()
    for u, v in product(vectors[1:], repeat=2):
        span = frozenset(tuple((a*x+b*y)%p for x,y in zip(u,v))
                         for a,b in product(range(p), repeat=2))
        if len(span) != p*p: continue
        planes.add(span)
        if all(q(w)==0 for w in span): lagrangians.add(span)
    invariant = [L for L in lagrangians if frozenset(map(swap,L)) == L]
    assert len(planes)==130 and len(lagrangians)==8 and not invariant
    # The +/- eigenspaces each carry +/- (x^2+y^2); both are anisotropic over F3.
    zeros = [v for v in product(range(3), repeat=2) if sum(x*x for x in v)%3==0]
    assert zeros == [(0,0)]
    # At four copies, the obstruction at the invariant-object level disappears.
    u, v = (1,1,1,0), (1,2,0,1)
    basis = [tuple(y for x in z for y in (x,(s*x)%3)) for z in (u,v) for s in (1,-1)]
    span4 = {tuple(sum(a*w[j] for a,w in zip(cs,basis))%3 for j in range(8))
             for cs in product(range(3), repeat=4)}
    assert len(span4)==81
    assert all(sum(w[2*j]*w[2*j+1] for j in range(4))%3==0 for w in span4)
    assert {tuple(w[j^1] for j in range(8)) for w in span4} == span4
    save("symmetric_boundary.json", {
        "B911": "D(C3), C2 electric-magnetic swap; two identical layers with diagonal action",
        "anomaly_free_input": "Z(TY(C3,chi,tau)) is the C2 gauging; both unitary TY signs exist.",
        "all_two_dimensional_subspaces": len(planes), "lagrangians": len(lagrangians),
        "invariant_lagrangians": len(invariant),
        "lagrangian_subspaces": [sorted(map(list,L)) for L in sorted(lagrangians,key=lambda a:sorted(a))],
        "four_copy_invariant_isotropic_basis": basis,
        "four_copy_claim_limit": "Only the invariant Lagrangian subgroup is verified, not a full SET boundary including its residual SPT data.",
        "all_p_family": "For odd primes p=3 mod 4, x^2+y^2 is anisotropic, giving the same two-copy failure."
    })

def voa_certificates():
    # E8 roots in doubled coordinates, with exact integer scalar products.
    roots = set()
    for i in range(8):
        for j in range(i+1,8):
            for a,b in product((-2,2), repeat=2):
                v=[0]*8;v[i]=a;v[j]=b;roots.add(tuple(v))
    for v in product((-1,1), repeat=8):
        if sum(x<0 for x in v)%2==0: roots.add(v)
    assert len(roots)==240
    betas=[(2,-2,0,0,0,0,0,0),(4,0,0,0,0,0,0,0)]
    fixed=[]
    for beta in betas:
        r=sum(sum(x*y for x,y in zip(beta,v))%8==0 for v in roots)
        fixed.append({"beta_doubled":beta,"fixed_roots":r,"fixed_weight_one_dim":8+r,
                      "trace_on_E8_weight_one":2*(8+r)-248})
    assert [x['trace_on_E8_weight_one'] for x in fixed]==[24,-8]
    # The 2A fixed lattice has double-semion form; 2B has toric-code form.
    # Categorical input: a trivial-anomaly C2^n orbifold restricts trivially to each C2.
    lower=[{"n":n,"putative_c8_fixed_weight_one_dim":str(Fraction(256,2**n)-8),
            "c8_excluded":n>5} for n in range(1,21)]
    words=[]
    for a in product(range(2),repeat=5):
        words.append(tuple((a[0]+sum(a[j+1]*x[j] for j in range(4)))%2
                           for x in product(range(2),repeat=4)))
    weights=Counter(map(sum,words))
    assert weights=={0:1,8:30,16:1}
    save("voa_bounds.json", {
        "B904": {"category":"D(C2^5)","c_min":8,"discriminant_group_length":10,
                 "minimum_possible_lattice_rank":16,
                 "reason":"Lattice rank >= length(A)=10 and signature =0 mod 8; the cited c=8 orbifold exists."},
        "E8_involutions":fixed,"c8_exclusion":lower,
        "B905": {"n_1_to_10_exact":[{"n":n,"c_min":8*((n+4)//5)} for n in range(1,11)],
                 "all_n_upper_bound":"8 ceil(n/5), by tensoring the E8 orbifold seed and isotropic simple-current extensions",
                 "smallest_unsettled_in_this_audit":{"n":11,"lower_bound":16,"upper_bound":24},
                 "RM_1_4_weight_enumerator":dict(weights),
                 "warning":"The Reed-Muller/code calculation does not prove a bound for all unframed VOAs."},
        "B906":{"counterexample":"D(C2^6)","c_min":16,"proposed_upper_bound":8}
    })

def controls():
    # Fibonacci: normalized dimension and twists supplied by its UMTC.
    phi=(1+sp.sqrt(5))/2
    z=sp.exp(4*sp.pi*sp.I/5)
    # Store exact algebraic trace via cos(4pi/5), no numeric comparison.
    doubled_fib_trace=(3-sp.sqrt(5))/2
    assert not doubled_fib_trace.is_rational
    # Nonchiral pointed rank-5 theory with xi_1=1, xi_2=-1.
    p5=[0]*5
    for a in range(5): p5[a*a%5]+=1
    t1,t2=cyclo_sum(p5,1),cyclo_sum(p5,2)
    assert sp.rem(sp.Poly(t1*t1-5,X),sp.Poly(sp.cyclotomic_poly(5,X),X)).is_zero
    assert sp.expand(t1+t2)==0
    # Small-level WZW data: exact symbolic trigonometric expressions.
    wzw=[]
    for k in range(1,17):
        dims=[sp.sin(sp.pi*(a+1)/(k+2))/sp.sin(sp.pi/(k+2)) for a in range(k+1)]
        wzw.append({"level":k,"rank":k+1,"central_charge":str(Fraction(3*k,k+2)),
                    "dimensions_exact":[str(d) for d in dims],
                    "twist_exponents":[str(Fraction(a*(a+2),4*(k+2))) for a in range(k+1)],
                    "status":"Cited WZW category data; chiral obstruction is background, no new Hamiltonian existence test."})
    save("chiral_controls.json", {
        "Vec_and_E8":{"same_UMTC":True,"absolute_charges":[0,8],"c_min_Vec":0,
                       "warning":"E8 cannot be detected by normalized UMTC twists."},
        "semion":{"c_min":1,"reverse_c_min":7,"dimensions":[1,1],"twists":["1","i"]},
        "Fibonacci":{"c_min":"14/5","reverse_c_min":"26/5","dimension_tau":str(phi),
                     "doubled_torus_trace":str(doubled_fib_trace),
                     "stoquastic_control":"Irrational trace fails permutation-spectrum test under its stated assumptions."},
        "Ising":{"c_min":"1/2","dimensions":["1","sqrt(2)","1"],
                 "doubled_trace_at_power_2":"5+2sqrt(2)"},
        "pointed_C5":{"K_matrix":[[2,1],[1,-2]],"signature":0,"twists_q":"a^2/5",
                      "tau1":"sqrt(5)","tau2":"-sqrt(5)",
                      "B901_status":"No arbitrary commuting-projector realization or no-go is claimed."},
        "SU2_k":wzw
    })

if __name__ == "__main__":
    assert "Literature checkpoint" in (ROOT/"CARDS.md").read_text()
    start=dt.datetime.now(dt.timezone.utc).isoformat()
    for fn in (spin_certificates,cyclic_twists,binary_twists,boundary_certificate,voa_certificates,controls):
        fn()
        print(fn.__name__,"PASS",flush=True)
    save("exact_test_run.json",{"started_utc":start,"finished_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
                               "script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                               "status":"PASS","sympy_version":sp.__version__})
