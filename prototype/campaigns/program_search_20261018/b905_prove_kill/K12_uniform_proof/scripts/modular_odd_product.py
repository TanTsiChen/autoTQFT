#!/usr/bin/env python
"""Unrestricted necessary c16 congruences using an odd product of Singer groups."""
import argparse
import itertools
import json
import os
from pathlib import Path
import time
import numpy as np

from modular_c16_mixed_search import singer
from singer_divisibility import congruence

ROOT=Path(__file__).resolve().parents[1]


def run(a,b):
    start=time.monotonic(); r=a+b; v=2**r; mod=2**(2*r-4)
    la,pa,fa=singer(a); lb,pb,fb=singer(b)
    labels=list(itertools.product(range(len(la)),range(len(lb))))
    odd=[(i,j) for i,j in labels if pa[i]^pb[j]]
    oi={x:i for i,x in enumerate(odd)}
    matrix=[]; rhs=[]
    for i,j in labels:
        row=[fa[i][k]*fb[j][l] for k,l in odd]
        if (i,j) in oi:
            row[oi[i,j]]-=v//2; target=0
        else:
            row=[v*x for x in row]; target=-32*v
        matrix.append(row); rhs.append(target)
    solution=congruence(matrix,rhs,mod)
    out={"c":16,"r":r,"singer_blocks":[a,b],"odd_group_order":(2**a-1)*(2**b-1),
         "scope":"necessary unrestricted modular congruences; no positivity asserted",
         "matrix_shape":[len(labels),len(odd)],"modulus":mod,
         "result":"sat" if solution is not None else "unsat","elapsed_seconds":time.monotonic()-start}
    if solution is not None:
        assert np.all((np.asarray(matrix,dtype=np.int64)@solution-np.asarray(rhs))%mod==0)
        out["residue_solution"]=[int(x) for x in solution]
    (ROOT/"results"/f"modular_odd_singer_{a}_{b}.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k!="residue_solution"}),flush=True)


if __name__=="__main__":
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    p=argparse.ArgumentParser();p.add_argument("--a",type=int,default=5);p.add_argument("--b",type=int,default=6)
    args=p.parse_args();run(args.a,args.b)
