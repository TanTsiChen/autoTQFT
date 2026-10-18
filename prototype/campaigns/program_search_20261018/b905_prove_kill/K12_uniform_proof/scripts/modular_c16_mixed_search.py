#!/usr/bin/env python
"""All-order c16 integer search with O^+(2a,2) times an odd Singer group.

This retains many more module types than the product three-orbit searches.
Feasible solutions would be actual full formal character vectors. Infeasibility
is still restricted to this symmetry class.
"""
import argparse
import json
import os
from pathlib import Path
import time
import z3
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from singer_divisibility import field

ROOT=Path(__file__).resolve().parents[1]


def singer(r):
    v=2**r; mul,tr,inv=field(r)
    K=[sum((-1)**(tr[x]^tr[mul(t,inv[x])]) for x in range(1,v)) for t in range(v)]
    labels=["0","A","B"]+list(range(1,v))
    rows=[]
    for a in labels:
        if a=="0": row=[1]+[v-1]*(v+1)
        elif a=="A": row=[1,v-1,-1]+[-1]*(v-1)
        elif a=="B": row=[1,-1,v-1]+[-1]*(v-1)
        else: row=[1,-1,-1]+[K[mul(a,b)] for b in range(1,v)]
        rows.append(row)
    return labels,[0,0,0]+[tr[t] for t in range(1,v)],rows


def search(a,b,timeout,backend="z3"):
    start=time.monotonic(); u=2**a; v=2**(a+b)
    local=[[1,(u*u+u-2)//2,(u*u-u)//2],[1,u//2-1,-u//2],[1,-u//2-1,u//2]]
    sl,parity,sf=singer(b)
    labels=[(i,j) for i in range(3) for j in range(len(sl))]
    odd=[(i,j) for i,j in labels if ((i==2)+parity[j])%2]
    even=[x for x in labels if x not in set(odd)]
    solver=z3.Solver(); solver.set(timeout=timeout*1000)
    m={x:z3.Int(f"m_{x[0]}_{x[1]}") for x in odd}
    n={x:z3.Int(f"n_{x[0]}_{x[1]}") for x in even}
    for x,value in m.items():
        size=local[0][x[0]]*sf[0][x[1]]
        solver.add(value>=0,value<=(32*v-32)//size)
    for value in n.values(): solver.add(value>=0,value<=496)
    for i,j in labels:
        expr=sum(local[i][k]*sf[j][l]*m[k,l] for k,l in odd)
        if (i,j) in m: solver.add(2*expr==v*m[i,j])
        else: solver.add(16*expr==16*v*int((i,j)==(0,0))+v*n[i,j]-512)
    if backend=="highs":
        index={x:i for i,x in enumerate(labels)}
        matrix=[]; target=[]; upper=[]
        for i,j in labels:
            row=[0]*len(labels)
            fac=2 if (i,j) in m else 16
            for k,l in odd: row[index[k,l]]+=fac*local[i][k]*sf[j][l]
            row[index[i,j]]-=v
            matrix.append(row)
            target.append(0 if (i,j) in m else 16*v*int((i,j)==(0,0))-512)
            upper.append((32*v-32)//(local[0][i]*sf[0][j]) if (i,j) in m else 496)
        result=milp(c=np.zeros(len(labels)),integrality=np.ones(len(labels)),
                    bounds=Bounds(np.zeros(len(labels)),upper),
                    constraints=LinearConstraint(np.asarray(matrix,dtype=float),target,target),
                    options={"time_limit":timeout,"mip_rel_gap":0})
        values=None
        if result.x is not None:
            candidate=[int(round(x)) for x in result.x]
            if all(0<=x<=bound for x,bound in zip(candidate,upper)) and all(
                    sum(a*x for a,x in zip(row,candidate))==rhs for row,rhs in zip(matrix,target)):
                values=candidate
        status=z3.sat if values is not None else z3.unknown
    else:
        status=solver.check()
    out={"c":16,"r":a+b,"orthogonal_rank":a,"singer_rank":b,
         "scope":"all-order full character IP within the stated symmetry",
         "orbit_count":len(labels),"result":str(status),"backend":backend,"elapsed_seconds":time.monotonic()-start}
    if status==z3.sat:
        if backend=="z3":
            model=solver.model(); values=[model.eval((m|n)[i,j]).as_long() for i,j in labels]
        out["low_multiplicities"]=[{"orthogonal_label":i,"singer_label":sl[j],
                                    "parity":int(((i==2)+parity[j])%2),
                                    "value":values[t]} for t,(i,j) in enumerate(labels)]
    elif status==z3.unknown:
        out["reason"]=solver.reason_unknown() if backend=="z3" else result.message
        if backend=="highs": out["numerical_solver_status"]=int(result.status)
    (ROOT/"results"/f"modular_c16_mixed_{a}_{b}_{backend}.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({k:v for k,v in out.items() if k!="low_multiplicities"}),flush=True)


if __name__=="__main__":
    assert os.environ.get("CONDA_DEFAULT_ENV")=="instrMCPdev"
    p=argparse.ArgumentParser(); p.add_argument("--a",type=int,default=5);p.add_argument("--b",type=int,default=6)
    p.add_argument("--timeout",type=int,default=120)
    p.add_argument("--backend",choices=["z3","highs"],default="z3")
    args=p.parse_args()
    search(args.a,args.b,args.timeout,args.backend)
