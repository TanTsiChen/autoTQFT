"""Integral cusp denominator bound and a finite positivity relaxation.

For c=8k, eta^c times the vacuum character is an integral form of weight
4k on Gamma_0(2). Its integral triangular basis is C^(2k-2j) D^j,
C=2E2(2tau)-E2(tau), D=(E4(tau)-E4(2tau))/240. At cusp zero these
have constants 2^(-2k-6j). Hence 2^(-n) has denominator dividing 2^c.
The finite LP below is deliberately weaker than VOA existence.
"""
from fractions import Fraction as Q
import json
from math import comb
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

ROOT = Path(__file__).resolve().parents[1]
M = 48  # t=q^(1/2), through conformal weight 24


def mul(a, b):
    out = [0] * (M+1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b[:M+1-i]):
                if y:
                    out[i+j] += x*y
    return out


def power(a, exponent):
    out = [1] + [0]*M
    while exponent:
        if exponent & 1:
            out = mul(out, a)
        exponent >>= 1
        if exponent:
            a = mul(a, a)
    return out


def sigma(n, exponent):
    return sum(d**exponent for d in range(1, n+1) if n % d == 0)


def forms(k):
    c = [1]+[24*sigma(i,1)-(48*sigma(i//2,1) if i%2==0 else 0) for i in range(1,M+1)]
    d = [0]+[sigma(i,3)-(sigma(i//2,3) if i%2==0 else 0) for i in range(1,M+1)]
    v = [1]+[-16*sigma(i,3)+(256*sigma(i//2,3) if i%2==0 else 0) for i in range(1,M+1)]
    def even(a):
        return [a[i//2] if i%2==0 else 0 for i in range(M+1)]
    eta_inverse = [1]+[0]*M
    for j in range(1, M//2+1):
        factor = [0]*(M+1)
        for r in range(M//(2*j)+1):
            factor[2*j*r] = comb(8*k+r-1,r)
        eta_inverse = mul(eta_inverse, factor)
    vacuum = []
    transformed = []
    for j in range(k+1):
        ordinary = mul(power(c,2*k-2*j),power(d,j))
        assert ordinary[:j] == [0]*j and ordinary[j] == 1
        vacuum.append(mul(even(ordinary),eta_inverse))
        transformed.append([Q(x,2**(2*k+6*j)) for x in mul(mul(power(c,2*k-2*j),power(v,j)),eta_inverse)])
    return vacuum, transformed


def probe(k, n):
    vacuum, transformed = forms(k)
    # a0=1, and ak determined by the exact cusp equation.
    coeff = [[Q(1)] + [Q(0)]*(k-1)]
    coeff += [[Q(0)]+[Q(int(i==j)) for i in range(1,k)] for j in range(1,k)]
    coeff += [[Q(2**(8*k),2**n)-Q(64**k)]+[-Q(64**(k-j)) for j in range(1,k)]]
    f = [[sum(coeff[j][v]*vacuum[j][i] for j in range(k+1)) for v in range(k)] for i in range(M+1)]
    s = [[sum(coeff[j][v]*transformed[j][i] for j in range(k+1)) for v in range(k)] for i in range(M+1)]
    # Total characters in the nonzero singular/nonsingular orbits.
    b = [[2**n*s[i][v]-f[i][v] if i%2==0 else Q(0) for v in range(k)] for i in range(M+1)]
    d = [[2**n*s[i][v] if i%2 else Q(0) for v in range(k)] for i in range(M+1)]
    constraints = [row for block in (f,b,d) for row in block if any(row)]
    matrix, rhs = [], []
    for row in constraints:
        scale = max(abs(float(z)) for z in row)
        matrix.append([-float(z)/scale for z in row[1:]])
        rhs.append(float(row[0])/scale)
    # Use the analytic all-order construction whenever possible. This also
    # avoids ill-conditioned LP reconstruction at large central charge.
    def polynomial_product(a,b):
        out = [Q(0)]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b):
                out[i+j] += x*y
        return out
    blocks = k//2
    remaining_rank = n - (5 if k%2 else 0)
    analytic_a = None
    block_ranks = []
    if remaining_rank >= 10*blocks and blocks:
        analytic_a = [Q(1),Q(-56)] if k%2 else [Q(1)]
        for i in range(blocks):
            rank = remaining_rank//(blocks-i)
            remaining_rank -= rank
            block_ranks.append(rank)
            analytic_a = polynomial_product(analytic_a,[Q(1),Q(-112),Q(3072)+Q(2**16,2**rank)])
    result = None if analytic_a is not None else linprog([0.]*(k-1), A_ub=matrix, b_ub=rhs,
                     bounds=[(None,None)]*(k-1), method="highs")
    record = dict(c=8*k,n=n,truncation_conformal_weight=M//2,
                  numerical_feasible=bool(result.success) if result is not None else None,
                  numerical_message=result.message if result is not None else "Analytic tensor certificate; LP not needed",
                  cusp_denominator_bound_satisfied=n<=8*k)
    if analytic_a is not None or result.success:
        point = analytic_a[1:-1] if analytic_a is not None else [Q(float(x)).limit_denominator(10**8) for x in result.x]
        values = [row[0]+sum(x*y for x,y in zip(row[1:],point)) for row in constraints]
        record.update(rational_point=[str(x) for x in point],
                      rational_exact_feasible=all(x>=0 for x in values),
                      minimum_exact_coefficient=str(min(values)))
        actual_a = [row[0]+sum(x*y for x,y in zip(row[1:],point)) for row in coeff]
        record["integral_vacuum_basis_coefficients"] = all(x.denominator==1 for x in actual_a)
        record["basis_coefficients"] = [str(x) for x in actual_a]
        if analytic_a is not None:
            assert actual_a==analytic_a and all(x>=0 for x in values)
            record["all_order_aggregate_positivity_certificate"] = "Tensor products of F_n at c=16 and optionally the c=8 seed; proof in report"
            record["c16_block_ranks"] = block_ranks
            record["all_order_aggregate_integrality"] = all(10<=r<=16 for r in block_ranks)
    return record


def main():
    # Independent q-series verification of U^2 = X(2tau)+64P.
    vacuum, _ = forms(2)
    seed_square=[vacuum[0][i]-112*vacuum[1][i]+3136*vacuum[2][i] for i in range(M+1)]
    x2=[1]+[0]*M
    for j in range(1,M//4+1):
        factor=[0]*(M+1)
        for r in range(M//(4*j)+1):
            factor[4*j*r]=comb(8+r-1,r)
        x2=mul(x2,factor)
    e4_2=[int(i==0) if i%4 else (1 if i==0 else 240*sigma(i//4,3)) for i in range(M+1)]
    x2=mul(x2,e4_2)
    assert seed_square==[x2[i]+64*vacuum[2][i] for i in range(M+1)]
    probes = []
    for k,n in [(2,10),(2,11),(2,16),(2,24),(3,16),(3,24),(4,20),(4,21),(4,24),(4,32),(4,48),(8,41),(8,64),(8,80)]:
        rec = probe(k,n)
        probes.append(rec)
        print(json.dumps(rec),flush=True)
    denominator = []
    for k in range(1,17):
        constants = [Q(1,2**(2*k+6*j)) for j in range(k+1)]
        assert max(x.denominator for x in constants)==2**(8*k)
        denominator.append(dict(c=8*k, basis_cusp_constants=[str(x) for x in constants],
                                integral_bound_n=8*k))
    # c=8 gives dim V1 = a1+56, and the cusp numerator is a1+64.
    low_charge = dict(c=8, dim_V1="a1+56", cusp_numerator="a1+64",
                      positivity_minimum_cusp_numerator=8, resulting_n_upper=5)
    (ROOT/"results"/"modular_constraints.json").write_text(json.dumps(dict(
        theorem="n <= c, provided the fixed-point VOA has positive nonvacuum modules",
        asymptotic_upper_slope=1, denominator_checks=denominator, low_charge=low_charge,
        aggregate_relaxation_sharpness="c=16,n=16 fake aggregate characters and their tensor powers satisfy all-order positivity and integrality; NOT VOAs",
        independently_checked_identity="U^2 = X(2tau)+64*eta(2tau)^32/eta(tau)^32, through weight 24; identity proof by the modular basis",
        probes=probes, omitted=["all higher Fourier coefficients", "individual module characters",
                               "fusion and OPE consistency", "integrality not imposed by the real LP"]),indent=2)+"\n")


if __name__ == "__main__":
    main()
