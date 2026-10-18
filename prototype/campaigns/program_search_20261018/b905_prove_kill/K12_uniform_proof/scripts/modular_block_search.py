#!/usr/bin/env python
"""Exact full-Weil equations with product-orthogonal orbit compression.

SAT witnesses are full character vectors by the displayed symmetry, provided
positivity at all orders is separately proved. UNSAT proves only infeasibility
within the explicitly specified symmetry class. Finite positivity checks are
never advertised as all-order positivity.
"""
import argparse
from fractions import Fraction
import itertools
import json
import math
import os
from pathlib import Path
import time

import sympy as sp
import z3
from sympy.matrices.normalforms import hermite_normal_form
from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]


def theta_series(order):
    x = [0]*(order+1)
    # theta_2^4 = 16 t prod (1-t^(2n))^4 (1+t^(2n))^8
    t = sp.Symbol("t")
    # Direct fourth powers of theta series avoid eta quotient division.
    def mul(a,b):
        return [sum(a[j]*b[i-j] for j in range(i+1)) for i in range(order+1)]
    yroot = [0]*(order+1)
    yroot[0] = 1
    for j in range(1, math.isqrt(order)+1):
        yroot[j*j] = 2*(-1)**j
    y = mul(mul(yroot,yroot),mul(yroot,yroot))
    root = [0]*(order+1)
    for j in range(math.isqrt(order)+1):
        if j*(j+1) <= order:
            root[j*(j+1)] = 1
    fourth = mul(mul(root,root),mul(root,root))
    x[1:] = [16*v for v in fourth[:-1]]
    return x,y,mul


def data(k, order):
    x,y = sp.symbols("x y")
    C=(x+2*y)/2; D=x*x/256; A=x*(x+2*y)/32
    basis = [[sp.Poly(sp.expand(C**(2*k-2*j)*D**j),x,y) for j in range(k+1)],
             [sp.Poly(sp.expand(A*C**(2*k-2-2*j)*D**j),x,y) for j in range(k)]]
    def vector(p):
        return [p.coeff_monomial(x**j*y**(2*k-j)) for j in range(2*k+1)]
    B=[[vector(p) for p in bs] for bs in basis]
    SB=[[vector(sp.Poly(p.as_expr().subs({x:-y,y:-x},simultaneous=True),x,y))
         for p in bs] for bs in basis]
    xs,ys,mul=theta_series(order)
    def power(a,e):
        out=[1]+[0]*order
        for _ in range(e): out=mul(out,a)
        return out
    eta_inv=[1]+[0]*order
    for j in range(1,order//2+1):
        factor=[0]*(order+1)
        for a in range(order//(2*j)+1): factor[2*j*a]=math.comb(8*k+a-1,a)
        eta_inv=mul(eta_inv,factor)
    monomials=[mul(mul(power(xs,j),power(ys,2*k-j)),eta_inv) for j in range(2*k+1)]
    series=[[[sum(coef[j]*monomials[j][h] for j in range(2*k+1))
              for h in range(order+1)] for coef in bs] for bs in B]
    return B,SB,series


def local_fourier(r):
    v=2**r
    return [[1,(v*v+v-2)//2,(v*v-v)//2],[1,v//2-1,-v//2],[1,-v//2-1,v//2]]


def search(c, blocks, order=12, timeout=90, half_gap=0, hnf=False):
    assert c % 8 == 0
    start=time.monotonic(); k=c//8; r=sum(blocks); v=2**r
    labels=list(itertools.product(range(3),repeat=len(blocks)))
    mats=[local_fourier(n) for n in blocks]
    parity=[sum(x==2 for x in a)%2 for a in labels]
    B,SB,series=data(k,order)
    solver=z3.Solver(); solver.set(timeout=timeout*1000)
    var=[[z3.Int(f"a_{i}_{j}") for j in range(k+1-parity[i])] for i in range(len(labels))]
    lengths=[len(a) for a in var]
    offsets=[sum(lengths[:i]) for i in range(len(labels))]
    matrix=[]; rhs=[]
    if hnf:
        for i,p in enumerate(parity):
            if p==0:
                row=[0]*sum(lengths); row[offsets[i]]=1
                matrix.append(row); rhs.append(int(i==0))
    for i,p in enumerate(parity) if not hnf else []:
        if p==0: solver.add(var[i][0] == int(i==0))
        for h in range(order+1):
            exp=sum(z3.RealVal(str(a))*x for a,x in zip([s[h] for s in series[p]],var[i]))
            solver.add(exp>=0)
            if i and h < half_gap: solver.add(exp==0)
    for i,a in enumerate(labels):
        row=[math.prod(mats[t][a[t]][b[t]] for t in range(len(blocks))) for b in labels]
        for h in range(2*k+1):
            if not hnf:
                left=sum(z3.RealVal(str(co[h]))*x*v for co,x in zip(SB[parity[i]],var[i]))
                right=sum(z3.RealVal(str(co[h]*row[j]))*x for j in range(len(labels))
                          for co,x in zip(B[parity[j]],var[j]) if co[h] and row[j])
                solver.add(left==right)
            if hnf:
                eq=[sp.Rational(0)]*sum(lengths)
                for j,co in enumerate(SB[parity[i]]): eq[offsets[i]+j]+=co[h]*v
                for j in range(len(labels)):
                    for b,co in enumerate(B[parity[j]]): eq[offsets[j]+b]-=co[h]*row[j]
                den=sp.ilcm(*[x.q for x in eq])
                eq=[int(x*den) for x in eq]
                gcd=math.gcd(*eq)
                if gcd:
                    matrix.append([x//gcd for x in eq]); rhs.append(0)
    if hnf:
        mat=sp.Matrix(matrix); target=sp.Matrix(rhs)
        # FLINT computes row HNF, so transpose to compare column lattices.
        H=fmpz_mat([list(row) for row in zip(*matrix)]).hnf()
        HB=fmpz_mat([list(row) for row in zip(*matrix)]+[rhs]).hnf()
        hn=[tuple(int(H[i,j]) for j in range(H.ncols())) for i in range(H.nrows())
            if any(H[i,j] for j in range(H.ncols()))]
        hbn=[tuple(int(HB[i,j]) for j in range(HB.ncols())) for i in range(HB.nrows())
             if any(HB[i,j] for j in range(HB.ncols()))]
        feasible=hn==hbn
        out={"c":c,"r":r,"blocks":blocks,"scope":"exact integral modular equations only; product orthogonal symmetry",
             "orbit_count":len(labels),"result":"integer_feasible" if feasible else "integer_infeasible",
             "matrix_shape":list(mat.shape),"column_lattice_rank":len(hn),
             "method":"Hermite normal forms of A and [A|b]",
             "elapsed_seconds":time.monotonic()-start}
        name=f"modular_hnf_c{c}_"+"_".join(map(str,blocks))+".json"
        (ROOT/"results"/name).write_text(json.dumps(out,indent=2)+"\n")
        print(json.dumps(out),flush=True)
        return out
    status=solver.check()
    out={"c":c,"r":r,"blocks":blocks,"scope":"product orthogonal symmetry; finite positivity only",
         "orbit_count":len(labels),"order_in_half_weights":order,"result":str(status),
         "half_gap_nonvacuum":half_gap,"elapsed_seconds":time.monotonic()-start}
    if status==z3.sat:
        model=solver.model()
        out["polynomial_coefficients"]=[{"label":a,"coefficients":[model.eval(x).as_long() for x in row]}
                                         for a,row in zip(labels,var)]
    if status==z3.unknown: out["reason"]=solver.reason_unknown()
    name=f"modular_blocks_c{c}_"+"_".join(map(str,blocks))+f"_order{order}_gap{half_gap}.json"
    (ROOT/"results"/name).write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({key:value for key,value in out.items() if key!="polynomial_coefficients"}),flush=True)
    return out


if __name__=="__main__":
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    parser=argparse.ArgumentParser()
    parser.add_argument("--c",type=int,required=True)
    parser.add_argument("--blocks",type=int,nargs="+",required=True)
    parser.add_argument("--order",type=int,default=12)
    parser.add_argument("--timeout",type=int,default=90)
    parser.add_argument("--half-gap",type=int,default=0)
    parser.add_argument("--hnf",action="store_true")
    args=parser.parse_args()
    search(args.c,args.blocks,args.order,args.timeout,args.half_gap,args.hnf)
