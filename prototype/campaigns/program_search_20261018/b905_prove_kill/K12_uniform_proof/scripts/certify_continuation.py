#!/usr/bin/env python
"""Save exact certificates for the new full-component modular statements."""
from fractions import Fraction as F
import hashlib
import json
import os
from pathlib import Path
import sys

import sympy as sp
from sympy.solvers.simplex import lpmin

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"


def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")


def binary_rank(rows):
    pivots={}
    for row in rows:
        while row:
            p=row.bit_length()-1
            if p in pivots: row^=pivots[p]
            else:
                pivots[p]=row
                break
    return len(pivots)


def root_phase_obstruction():
    code_basis=[255]+[sum(((i>>j)&1)<<i for i in range(8)) for j in range(3)]
    code={0}
    for word in code_basis: code |= {a^word for a in list(code)}
    assert len(code)==16 and min(a.bit_count() for a in code if a)==4
    rows=[]; rhs=[]
    # a(i,j) is the phase of image generator e_i on root j.
    for i in range(8):
        for word in code_basis:
            row=sum(1<<(8*i+j) for j in range(8) if j!=i and ((word>>j)&1))
            rows.append(row); rhs.append((word>>i)&1)
    for i in range(8):
        for j in range(i):
            for word in code_basis:
                row=(((word>>i)&1)<<(8*j+i)) ^ (((word>>j)&1)<<(8*i+j))
                rows.append(row); rhs.append(0)
    rank=binary_rank(rows)
    augmented=binary_rank([row+(bit<<64) for row,bit in zip(rows,rhs)])
    assert rank==56 and augmented==57
    # Independent short-support proof: the pair equations force every
    # off-diagonal entry to vanish, since no weight-one/two word is in C.
    assert all((1<<i) not in code for i in range(8))
    assert all(((1<<i)|(1<<j)) not in code for i in range(8) for j in range(i))
    save("root_sign_realization_rejection.json",{
        "proposed_isometry_image":"eight independent root reflections on one E8 factor",
        "code_generator_masks":code_basis,"root_phase_variable_count":64,
        "equation_coefficient_masks":rows,"equation_rhs":rhs,
        "coefficient_rank":rank,"augmented_rank":augmented,
        "second_method":"minimum code weight four forces all off-diagonal phases to zero; a generator then has q=e_i outside C",
        "oscillator_cutoff":"negative rank <=8, so the rational rho=1/2 sectors pass",
        "failure":"square/commutator compatibility fails before twisted anomalies can be evaluated",
        "actual_elementary_action":False,"KILL":False})


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    x,y,v=sp.symbols("x y v",nonzero=True)
    C=(x+2*y)/2; D=x*x/256; A=x*(x+2*y)/32
    basis=[C**4-112*C*C*D+3072*D*D,C*C*D-64*D*D,D*D,A*(C*C-64*D),A*D]
    delta,singular,anisotropic,n,m=sp.symbols("delta singular anisotropic n m")
    coefficients=[delta,n,65536/v*singular,m,8192/v*anisotropic]
    transformed=[singular+anisotropic,
                 12*v*m-v*n/2+248*v*delta+496*singular-272*anisotropic,
                 65536/v*(v*v*delta/2+v*(singular-anisotropic)/2),
                 v*delta+v*n/16-32*singular+v*m/2,
                 8192/v*(v*v*delta/2-v*(singular-anisotropic)/2)]
    left=sum(co*p.subs({x:-y,y:-x},simultaneous=True) for co,p in zip(coefficients,basis))
    right=sum(co*p/v for co,p in zip(transformed,basis))
    assert sp.expand(left-right)==0
    E4=x*x+x*y+y*y
    assert sp.expand(E4**2-basis[0]-496*basis[1]-65536*basis[2])==0
    seed=[C*C-56*D,8*D,A]
    seed_S=sp.Matrix([[1,527,496],[1,15,-16],[1,-17,16]])/32
    assert all(sp.expand(seed[i].subs({x:-y,y:-x},simultaneous=True)-(seed_S*sp.Matrix(seed))[i])==0
               for i in range(3))
    assert sp.expand(seed[0]+31*seed[1]-E4)==0
    gap=[]
    t=sp.symbols("t")
    for charge in (16,24,32,40):
        k=charge//8
        for j in range(k):
            p=A*C**(2*k-2-2*j)*D**j
            transformed=p.subs({x:-y,y:-x},simultaneous=True)
            constant=sp.Rational(1,2**(2*k+3+6*j))
            assert transformed.subs({x:0,y:1})==constant
            derivative=(16*sp.diff(transformed,x)-8*sp.diff(transformed,y)).subs({x:0,y:1})
            assert derivative==constant*16*(3*k-2-4*j)
        valuation=((k-2)&-(k-2)).bit_length()-1 if k>=3 else None
        bound=5 if k==2 else charge-11+valuation
        gap.append({"c":charge,"no_half_weight_rank_upper_bound":bound,
                    "forced_involution_above_bound":"rho=1/2, negative rank <=8",
                    "full_integer_rank_upper_bound":charge-3})
    save("joint_half_weight_gap.json",gap)
    save("continuation_polynomial_certificates.json",{
        "c16_full_S_identity":"PASS as an exact polynomial identity with symbolic v",
        "c16_all_Lagrangian_character_identity":"X(2tau)+496 U+65536 P=X(tau)^2",
        "c8_rank5_seed_full_S_identity":"PASS",
        "tensor_integer_feasible_points":[{"c":8*k,"r":5*k,"label_count":4**(5*k),
                                           "all_order_positivity":"positive seed products"} for k in range(2,6)],
        "scope":"modular character certificates; not new VOA realization proofs"})
    rows=[]
    for c in (16,24,32,40):
        r=5*c//8+1; size=2**r
        nzero,ns,ma=sp.symbols("nzero ns ma")
        optimum,point=lpmin(nzero,[nzero>=0,ns>=0,ma>=0,
            sp.Eq(nzero+(size-1)*ns,496),
            sp.Eq(8*size*(size-1)*ma,16*size-512+size*nzero)])
        assert optimum==0 and point[ns]==sp.Rational(496,size-1)
        vals={"c":c,"r":r,"individual_components":4**r,
              "rational_LP_optimum":"unbounded",
              "rational_LP_with_extrinsic_r_le_2c_optimum":2*c,
              "seed_nonzero_singular_weight_one":str(F(496,size-1)),
              "seed_nonsingular_weight_half":str(F(2*(size-32),size*(size-1))),
              "seed_P_coefficient":str(F(65536,size)),
              "seed_Z_coefficient":str(F(8192,size)),
              "all_Lagrangian_sum":f"X^{c//8}","all_Lagrangian_V1":31*c,
              "full_integer_IP_optimum":"unresolved",
              "full_integer_feasible_lower_bound":5*c//8,
              "full_integer_upper_bound":c-3,
              "exact_LP_solver":"SymPy rational simplex on the full-vector radial charge-16 seed",
              "exact_LP_objective":"minimize seed vacuum V1 at the displayed rank",
              "exact_LP_optimum":str(optimum),
              "exact_LP_point":{str(x):str(value) for x,value in point.items()},
              "integer_feasible":False,
              "lattice_eigenvalue_cutoffs":"not specified; these vectors have rho=1/2 in nonzero sectors",
              "KILL":False}
        assert F(vals["seed_nonzero_singular_weight_one"]).denominator>1
        rows.append(vals)
    save("full_character_lp.json",rows)
    save("continuation_structural_results.json",{
        "charge_minimal_counterexample":{
            "c_minimum":32,"glue_generator_rank_minimum":5,
            "glue_generator_rank_minimum_at_c32":6,
            "small_glue_scope":"K11 proves d<=4 in all charges and d<=5 at c=32",
            "delta":"c/2-k >= 1","b":"c/8+delta+s, s >=1",
            "new_projected_parity":"some x in D and character chi have norm(e_chi*x) not in 2 Z",
            "new_saturation":"common zeros of mixed anomaly quadratics on W/K equal {0}",
            "quadratic_dimension_bound":"dim(W/K) <= 2*t-ell"},
        "not_proved":["strict violation forces an even projected cut", "strict violation forces a d-lowering move",
                      "unrestricted full-character IP optimum", "Statement L"],
        "KILL":False})
    root_phase_obstruction()
    save("continuation_metadata.json",{
        "environment":os.environ["CONDA_DEFAULT_ENV"],"python":sys.executable,
        "proof_document":"K12_REPORT.tex",
        "script_hashes":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                         for p in sorted((ROOT/"scripts").glob("*.py"))},
        "full_L_proved":False})
    print(json.dumps({"polynomial_identities":"PASS","LP_charges":[16,24,32,40],
                      "rational_LP_optimum":"unbounded","unrestricted_IP":"unresolved"}))


if __name__=="__main__": main()
