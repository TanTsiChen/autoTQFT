"""Restricted full-sector c=16 integer bootstrap on product orthogonal orbits.

This searches ONLY characters invariant under O(H^n1) x ... x O(H^nr).
A verified feasible solution is a full, all-order formal character vector.
An infeasible MILP does NOT exclude unsymmetrized integer characters or VOAs.
"""
from itertools import product
import json
from pathlib import Path
import time

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parents[1]


def search(partition):
    sizes = [2**r for r in partition]
    K = np.ones((1,1), dtype=np.int64)
    orbit_sizes = np.ones(1, dtype=np.int64)
    for N in sizes:
        s, a = (N-1)*(N+2)//2, N*(N-1)//2
        K = np.kron(K, np.array([[1,s,a],[1,N//2-1,-N//2],[1,-N//2-1,N//2]],dtype=np.int64))
        orbit_sizes = np.kron(orbit_sizes, np.array([1,s,a],dtype=np.int64))
    orbits = list(product(range(3),repeat=len(partition)))
    odd = np.array([sum(x==2 for x in orbit)%2 for orbit in orbits],dtype=np.int64)
    N = 2**sum(partition)
    # Unknown v is p on odd labels, r on nonzero even labels, u at zero.
    A = 16*K*odd[None,:] - np.diag(np.where(odd==1,8*N,N))
    b = -512*(1-odd)
    b[0] += 16*N
    upper = np.where(odd==1,63,512).astype(float)
    upper[0] = 496
    objective = np.zeros(len(orbits)); objective[0]=1
    start = time.monotonic()
    result = milp(objective, integrality=np.ones(len(orbits)), bounds=Bounds(np.zeros(len(orbits)),upper),
                  constraints=LinearConstraint(A.astype(float),b.astype(float),b.astype(float)),
                  options={"time_limit":20,"mip_rel_gap":0})
    record = dict(partition=partition, c=16,n=sum(partition),orbit_count=len(orbits),
                  status=int(result.status),message=result.message,elapsed_seconds=round(time.monotonic()-start,3),
                  global_nonexistence_claim=False,scope="Product-orthogonal invariant integer characters only")
    if result.x is not None:
        point = np.rint(result.x).astype(np.int64)
        exact = np.array_equal(A@point,b) and np.all(point>=0) and np.all(point<=upper)
        record.update(exact_feasible=bool(exact),orbits=orbits,point=[int(x) for x in point],
                      vacuum_weight_one=int(point[0]),orbit_sizes=[str(x) for x in orbit_sizes])
        if exact:
            assert sum(partition)<=13
            record["all_order_integral_positive_formal_characters"] = True
            record["all_order_reason"] = "c=16 Fourier criterion and positive eta-quotient decomposition, proved in K3_REPORT.tex"
    print(json.dumps({k:v for k,v in record.items() if k not in ("orbits","point","orbit_sizes")}),flush=True)
    return record


def main():
    cases=[(5,5),(5,6),(1,5,5),(2,4,5),(3,4,4),(3,3,5),(2,3,6),
           (1,1,4,5),(1,2,4,4),(1,3,3,4),(2,2,3,4),(2,3,3,3),
           (1,5,6),(2,5,5),(4,4,4),(3,4,5),(1,1,5,5),(1,6,6),(3,5,5)]
    records=[]
    for case in cases:
        records.append(search(case))
        (ROOT/"results/integer_ansatz.json").write_text(json.dumps(dict(
            interpretation="Exact feasible points are formal full-character data, NOT VOAs. Numerical infeasibility is only for the stated symmetry ansatz.",
            records=records),indent=2)+"\n")


if __name__ == "__main__":
    main()
