"""Explicit Casolo--Dolfi groups and exact support computations (no group enumeration).

The group is B semidirect H with B a product of prime-order scalar modules.
For these groups the SET of double dimensions equals the SET of class sizes;
see A619_DECISION.tex for the little-group proof. Multiplicities are not asserted
to coincide. All large-prime choices have independently verifiable Pocklington
certificates. Run with the instrMCPdev Python environment.
"""
from collections import Counter
from itertools import product
from math import gcd, prod
from pathlib import Path
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
sys.set_int_max_str_digits(0)


def prime_by_trial(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def covectors(rank, exponent):
    """Primitive Z/(2**exponent) covectors modulo odd units, first odd entry 1."""
    modulus = 2**exponent
    out = set()
    for u in product(range(modulus), repeat=rank):
        first = next((x for x in u if x % 2), None)
        if first is not None:
            inv = pow(first, -1, modulus)
            out.add(tuple(x * inv % modulus for x in u))
    return sorted(out)


def dot(u, a, modulus):
    return sum(x * y for x, y in zip(u, a)) % modulus


def certified_prime(q_primes, exponent):
    """q = 1 + t F, F = 2**exponent * product(q_primes) > sqrt(q).

    isprime is used only as a fast candidate filter. The returned Pocklington
    witnesses, checked without isprime by verify_decision.py, certify primality.
    """
    factors = {2: exponent, **{r: 1 for r in q_primes}}
    F = prod(r**e for r, e in factors.items())
    t = 1
    while True:
        q = 1 + t * F
        if sp.isprime(q):
            witnesses = {}
            for r in factors:
                a = 2
                while not (pow(a, q - 1, q) == 1 and
                           gcd(pow(a, (q - 1) // r, q) - 1, q) == 1):
                    a += 1
                witnesses[r] = a
            assert F * F > q
            base = 2
            while True:
                g = pow(base, t, q)
                if pow(g, F, q) == 1 and all(pow(g, F // r, q) != 1 for r in factors):
                    break
                base += 1
            return dict(q=q, t=t, F=F, factors=factors, witnesses=witnesses,
                        scalar_generator=g, scalar_generator_order=F)
        t += 1


def build(rank, exponent, beta, name):
    modulus = 2**exponent
    u_list = covectors(rank, exponent)
    l_list = covectors(rank, 1)
    gamma, alpha = len(u_list), len(l_list)
    prime_count = alpha * beta + gamma
    primes = [int(sp.prime(i)) for i in range(2, prime_count + 2)]
    assert all(prime_by_trial(p) for p in primes)
    R = [primes[i * beta:(i + 1) * beta] for i in range(alpha)]
    Q = primes[alpha * beta:]
    cert = certified_prime(Q, exponent)
    q = cert['q']
    assert q not in primes
    table = []
    for a in product(range(modulus), repeat=rank):
        moved_r = [r for ell, block in zip(l_list, R) if dot(ell, a, 2) for r in block]
        fixed_n = [k for k, u in enumerate(u_list) if dot(u, a, modulus) == 0]
        # With c=1 all these N_k are fixed. Turning on c_k can only delete
        # fixed coordinates; the q prime is gained at most once.
        sigma = len(moved_r) + min(len(fixed_n) + 2, gamma + 1)
        # A rank >= 2 guarantees a fixed R coordinate, hence 2 is attainable.
        assert len(moved_r) < alpha * beta
        table.append(dict(a=list(a), moved_r_primes=moved_r, fixed_n_indices=fixed_n,
                          maximum_support_for_a=sigma))
    sigma = max(row['maximum_support_for_a'] for row in table)
    rho = [2, *primes, q]
    order_factors = {2: exponent * rank, **{r: 1 for r in primes}, q: gamma}
    order = prod(r**e for r, e in order_factors.items())
    rec = dict(name=name, rank=rank, exponent=exponent, beta=beta,
               alpha=alpha, gamma=gamma, A_modulus=modulus, R_covectors=l_list,
               R_prime_blocks=R, N_covectors=u_list, C_primes=Q,
               q_certificate=cert, group_order_factorization=order_factors,
               group_order_decimal_digits=len(str(order)),
               rho=rho, rho_count=len(rho), sigma_class=sigma, sigma_double=sigma,
               ratio=str(sp.Rational(len(rho), sigma)), violates_two=len(rho) > 2 * sigma,
               element_type_table=table)
    if (rank, exponent, beta) == (2, 3, 5):
        # b has a nonzero entry in every coordinate of B, so C_G(b)=B.
        # Its class size |H| is a dimension with 13 distinct prime divisors.
        rec['maximizing_class_witness'] = dict(description='b has all B coordinates equal to 1; h=1',
            dimension=modulus**rank * prod(Q), support=[2, *Q])
    else:
        a = (1,) + (0,) * (rank - 1)
        row = next(row for row in table if row['a'] == list(a))
        fixed = row['fixed_n_indices']
        # Fixed N covectors include a basis of the last rank-1 coordinates;
        # the common kernel in A is exactly the first coordinate axis.
        rec['maximizing_class_witness'] = dict(description='a=e_1, c=1, all fixed B coordinates nonzero',
            dimension_factorization={2: exponent*(rank-1), q: gamma-len(fixed),
                                     **{r: 1 for r in row['moved_r_primes']},
                                     **{Q[k]: 1 for k in fixed}},
            support=[2, q, *row['moved_r_primes'], *(Q[k] for k in fixed)])
    assert len(set(rec['maximizing_class_witness']['support'])) == sigma
    path = ROOT / 'results' / (name + '.json')
    path.write_text(json.dumps(rec, indent=2) + '\n')
    return rec


def family_formula(n):
    p = 2
    v = lambda k: (p**(n*k) - p**((n-1)*k)) // (p**(n-1) * (p-1))
    gamma, delta = v(n), v(n-1)
    alpha = 2**n - 1
    assert (gamma-delta) % 2**(n-1) == 0
    beta = (gamma-delta) // 2**(n-1)
    return dict(n=n, alpha=alpha, beta=beta, gamma=gamma, delta=delta,
                rho=alpha*beta+gamma+2, sigma_double=gamma+2,
                ratio=str(sp.Rational(alpha*beta+gamma+2, gamma+2)))


if __name__ == '__main__':
    for args in [(2, 3, 5, 'counterexample'), (3, 3, 25, 'cd_literal_n3')]:
        result = build(*args)
        print(result['name'], 'q =', result['q_certificate']['q'],
              'rho =', result['rho_count'], 'sigma =', result['sigma_double'],
              'ratio =', result['ratio'], flush=True)
    (ROOT / 'results' / 'cd_asymptotic.json').write_text(json.dumps([family_formula(n) for n in range(3, 11)], indent=2) + '\n')
