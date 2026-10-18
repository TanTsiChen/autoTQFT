#!/usr/bin/env python
"""Odd-order Singer averaging test for the c=16 half-weight multiplicities.

The row HNF of [A|1] gives the image of the SATURATED integer kernel
under coordinate sum. Its gcd is exact. This is arithmetic, not positivity.
"""
import argparse
import json
import math
import os
from pathlib import Path
import time
from flint import fmpz_mat
import numpy as np

POLYS={1:3,2:7,3:11,4:19,5:37,6:67,7:131,8:285,9:529,10:1033,11:2053,
       12:4179,13:8219}
ROOT=Path(__file__).resolve().parents[1]


def field(r):
    v=2**r; poly=POLYS[r]
    def mul(a,b):
        c=0
        while b:
            if b&1: c^=a
            b>>=1; a<<=1
            if a&v: a^=poly
        return c
    def power(a,n):
        result=1
        while n:
            if n&1: result=mul(result,a)
            a=mul(a,a); n>>=1
        return result
    trace=[]
    for a in range(v):
        x=a; result=0
        for _ in range(r): result^=x; x=mul(x,x)
        assert result in (0,1)
        trace.append(result)
    inv=[0]+[power(x,v-2) for x in range(1,v)]
    assert all(mul(x,inv[x])==1 for x in range(1,v))
    return mul,trace,inv


def congruence(A, b, modulus):
    """Solve A*x=b modulo 2^e using exact small integer row operations."""
    A=np.asarray(A,dtype=np.int64).copy()%modulus
    b=np.asarray(b,dtype=np.int64).copy()%modulus
    n=A.shape[1]; columns=list(range(n)); records=[]; pos=0; mod=modulus
    while pos < min(A.shape):
        block=A[pos:,pos:]
        while not np.any(block&1):
            if np.any(b[pos:]&1): return None
            if not np.any(block):
                if np.any(b[pos:]): return None
                pos=min(A.shape); break
            A[pos:,pos:]//=2; b[pos:]//=2; mod//=2
            block=A[pos:,pos:]
        if pos==min(A.shape): break
        row,col=np.argwhere(block&1)[0]+pos
        A[[pos,row],:]=A[[row,pos],:]; b[[pos,row]]=b[[row,pos]]
        A[:,[pos,col]]=A[:,[col,pos]]
        columns[pos],columns[col]=columns[col],columns[pos]
        # Earlier recorded rows must follow this same column permutation.
        for record in records:
            record[1][pos],record[1][col]=record[1][col],record[1][pos]
        inv=pow(int(A[pos,pos]),-1,mod)
        pivot=A[pos,:].copy()*inv%mod; value=int(b[pos])*inv%mod
        factors=A[pos+1:,pos].copy()
        A[pos+1:,pos:]=(A[pos+1:,pos:]-factors[:,None]*pivot[None,pos:])%mod
        b[pos+1:]=(b[pos+1:]-factors*value)%mod
        records.append([pos,pivot,value,mod]); pos+=1
    if pos==A.shape[1] and np.any(b[pos:]): return None
    x=np.zeros(n,dtype=np.int64)
    for p,row,value,mod in reversed(records): x[p]=(value-int(row[p+1:]@x[p+1:]))%mod
    result=np.zeros(n,dtype=np.int64)
    for i,col in enumerate(columns): result[col]=x[i]
    return result


def run(r, modulus=None, c16_system=False):
    start=time.monotonic(); v=2**r
    mul,trace,inv=field(r)
    walsh=[0]+[(-1)**trace[inv[x]] for x in range(1,v)]
    step=1
    while step<v:
        for pos in range(0,v,2*step):
            for j in range(step):
                a,b=walsh[pos+j],walsh[pos+j+step]
                walsh[pos+j],walsh[pos+j+step]=a+b,a-b
        step*=2
    dual=[sum(trace[mul(t,1<<j)]<<j for j in range(r)) for t in range(v)]
    kloosterman=[walsh[t] for t in dual]
    odd=[t for t in range(v) if trace[t]]
    matrix=[[kloosterman[mul(a,b)]-v//2*int(a==b) for b in odd] for a in odd]
    if c16_system:
        factor=v; mod=2**(2*r-4)
        matrix += [[factor*kloosterman[mul(a,b)] for b in odd]
                   for a in range(1,v) if not trace[a]]
        matrix += [[factor]*len(odd)]
        target=[0]*len(odd)+[-32*factor]*(v//2-1)+[32*factor]
        solution=congruence(matrix,target,mod)
        out={"r":r,"c":16,"modulus":mod,"scope":"necessary full-component equations after odd-order averaging",
             "result":"sat" if solution is not None else "unsat",
             "elapsed_seconds":time.monotonic()-start}
        if solution is not None:
            assert np.all((np.asarray(matrix,dtype=np.int64)@solution-np.asarray(target))%mod==0)
            out["residue_solution"]=[int(x) for x in solution]
        (ROOT/"results"/f"singer_c16_congruences_r{r}.json").write_text(json.dumps(out,indent=2)+"\n")
        print(json.dumps({k:v for k,v in out.items() if k!="residue_solution"}),flush=True)
        return out
    if modulus:
        solution=congruence(matrix,[1]*len(odd),modulus)
        out={"r":r,"modulus":modulus,"field_polynomial":POLYS[r],
             "matrix_dimension":len(odd),"result":"sat" if solution is not None else "unsat",
             "elapsed_seconds":time.monotonic()-start}
        if solution is not None:
            assert np.all((np.asarray(matrix,dtype=np.int64)@solution)%modulus==1)
            out["dual_divisibility_certificate"]=[int(x) for x in solution]
        (ROOT/"results"/f"singer_dual_r{r}_mod{modulus}.json").write_text(json.dumps(out,indent=2)+"\n")
        print(json.dumps({k:v for k,v in out.items() if k!="dual_divisibility_certificate"}),flush=True)
        return out
    A=fmpz_mat([row+[1] for row in matrix])
    H=A.hnf()
    kernel_sums=[int(H[i,len(odd)]) for i in range(len(odd))
                 if not any(H[i,j] for j in range(len(odd)))]
    gcd=math.gcd(*kernel_sums)
    kernel_rank=len(odd)-sum(any(H[i,j] for j in range(len(odd))) for i in range(len(odd)))
    row={"r":r,"matrix_dimension":len(odd),"kernel_rank":kernel_rank,
         "gcd_of_integer_kernel_sums":gcd,"averaging_group_order":v-1,
         "elapsed_seconds":time.monotonic()-start}
    (ROOT/"results"/f"singer_divisibility_r{r}.json").write_text(json.dumps(row,indent=2)+"\n")
    print(json.dumps(row),flush=True)
    return row


if __name__=="__main__":
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    parser=argparse.ArgumentParser(); parser.add_argument("--ranks",type=int,nargs="+",default=list(range(2,9)))
    parser.add_argument("--modulus",type=int)
    parser.add_argument("--c16-system",action="store_true")
    args=parser.parse_args()
    for r in args.ranks: run(r,args.modulus,args.c16_system)
