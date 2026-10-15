"""Bounded exact degree-three elimination in the paired presentation.

Uses the (A4),(A5) polynomials and their multiples by one coordinate,
and selected (A10) entries. An exact row equal to 1 is a unit-ideal
certificate. Otherwise the saved moment functional witnesses only the
failure of this bounded linear-span test, never pentagon feasibility.
"""
from dataclasses import replace
from itertools import product
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

from associator_linear import ExactLinear
from associator_quadratic import quadratic_polynomials, row_reduce, multiply_add, add
from izumi_experiment import trivial_branch
from target_survey import from_blocks


def cubic(engine, br, model, h, ell, indices):
    b, reverse, invd = model
    a, chi, c = engine.phases(br)
    r, u, v, w, p, x = indices
    n, k, bar, eps = br.n, br.k, br.pairing, br.signs
    poly = {}
    for g, q, s in product(range(n), range(k), range(k)):
        B0 = reverse.get((g,v,w,q,s), {})
        if not B0:
            continue
        for t in range(k):
            B1 = b.get(((g+h) % n,bar[r],u,bar[t],s), {})
            B2 = b.get(((g+ell) % n,p,x,q,t), {})
            if not B1 or not B2:
                continue
            tmp = {}
            multiply_add(tmp, B0, B1)
            factor = eps[r]*eps[t]*engine.zpow[(c[r]-c[t]) % 72]
            multiply_add(poly, tmp, B2, factor)
    factor = eps[u]*eps[w]*engine.zpow[(chi[h][r]-chi[h][u]
              -(72//n)*br.bicharacter*h*ell) % 72]
    for y in range(k):
        multiply_add(poly, b.get((ell,p,y,v,r), {}),
                     b.get((h,x,bar[w],y,bar[u]), {}), -factor)
    if r == u and w == bar[v] and x == bar[p]:
        sqrtn = engine.sqrt6 if n == 6 else engine.z**6+engine.z**-6
        add(poly, (), engine.zpow[c[u]]*eps[bar[p]]*eps[v]*invd/sqrtn)
    return poly


class Span:
    def __init__(self, deadline=None):
        self.rows = {}
        self.derivations = []
        self.deadline = deadline

    def insert(self, poly, source):
        row = poly.copy()
        reductions = []
        while row:
            if self.deadline is not None and time.monotonic() > self.deadline:
                raise TimeoutError("Exact elimination exceeded its declared time bound")
            lead = max(row, key=lambda m: (len(m), m))
            factor = row[lead]
            if lead not in self.rows:
                idx = len(self.derivations)
                self.rows[lead] = (idx, {m: v/factor for m,v in row.items()})
                self.derivations.append((source, reductions, factor))
                return lead == ()
            j, old = self.rows[lead]
            reductions.append((j, factor))
            for m,v in old.items():
                add(row, m, -factor*v)
        return False

    def moments(self, engine):
        assert () not in self.rows
        values = {(): engine.p(1)}
        for lead in sorted(self.rows, key=lambda m: (len(m),m)):
            _, row = self.rows[lead]
            v = -sum((a*values.get(m,0) for m,a in row.items() if m != lead), engine.p(0))
            if v != 0:
                values[lead] = v
        return values


def run(engine, br, all_groups=False, multiples=True, limit=None, timeout_seconds=None):
    start = time.monotonic()
    polys, names, p, model = quadratic_polynomials(engine, br)
    span = Span(None if timeout_seconds is None else start+timeout_seconds)
    for i, poly in enumerate(polys):
        span.insert(poly, ("quadratic", i, -1))
    # A basis of the quadratic span suffices for multiplication by coordinates.
    qbasis = [row.copy() for _,row in span.rows.values()]
    print(json.dumps({"id":br.label(),"stage":"quadratic","rank":len(span.rows)}),flush=True)
    for j in range(p if multiples else 0):
        for i, poly in enumerate(qbasis):
            lifted = {tuple(sorted(m+(j,))): v for m,v in poly.items()}
            span.insert(lifted, ("quadratic_basis_times_variable",i,j))
        if j % 5 == 4:
            print(json.dumps({"id":br.label(),"stage":"degree3_multiples", "variables":j+1,
                              "rank":len(span.rows),"seconds":time.monotonic()-start}),flush=True)
        if () in span.rows:
            return {"id":br.label(),"status":"exact_degree3_unit_certificate",
                    "checked_cubic_entries":0,"rank":len(span.rows),
                    "derivations":[[s,[[i,str(v.lift())] for i,v in rs],str(f.lift())]
                                   for s,rs,f in span.derivations],
                    "seconds":time.monotonic()-start}
    pairs = list(product(range(br.n), repeat=2)) if all_groups else [(0,0)]
    checked = 0
    checked_entries = []
    for h,ell in pairs:
        for indices in product(range(br.k),repeat=6):
            if limit is not None and checked >= limit:
                break
            poly = cubic(engine,br,model,h,ell,indices)
            checked += 1
            checked_entries.append((h,ell,indices))
            if span.insert(poly,("A10",h,ell,*indices)):
                # Save the exact reduction DAG. Every node is a polynomial
                # identity; the terminal normalized row is the constant 1.
                return {"id":br.label(),"status":"exact_degree3_unit_certificate",
                        "checked_cubic_entries":checked,"rank":len(span.rows),
                        "derivations":[[s,[[j,str(v.lift())] for j,v in rs],str(f.lift())]
                                       for s,rs,f in span.derivations],
                        "seconds":time.monotonic()-start}
        print(json.dumps({"id":br.label(),"stage":"cubic","group_pair":[h,ell],
                          "rank":len(span.rows),"seconds":time.monotonic()-start}),flush=True)
    values = span.moments(engine)
    def evaluate(poly):
        return sum((a*values.get(m,0) for m,a in poly.items()),engine.p(0))
    assert all(evaluate(poly) == 0 for poly in polys)
    assert all(evaluate({tuple(sorted(m+(j,))): v for m,v in poly.items()}) == 0
               for poly in qbasis for j in range(p if multiples else 0))
    assert all(evaluate(cubic(engine,br,model,h,ell,indices)) == 0
               for h,ell,indices in checked_entries)
    return {"id":br.label(),"status":"degree3_linear_span_consistent",
            "scope":"Exact truncated moments only, not quadratic or pentagon feasibility.",
            "group_pairs":pairs,"checked_cubic_entries":checked,"rank":len(span.rows),
            "quadratic_multiples_included":multiples,"cubic_entry_limit":limit,
            "moments":[[list(m),str(v.lift())] for m,v in values.items()],
            "seconds":time.monotonic()-start}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control",action="store_true")
    parser.add_argument("--charge",type=int,choices=[1,2],default=1)
    parser.add_argument("--dimension-sign",type=int,choices=[1,-1],default=1)
    parser.add_argument("--all-groups",action="store_true")
    parser.add_argument("--no-multiples",action="store_true")
    parser.add_argument("--cubic-limit",type=int)
    parser.add_argument("--timeout",type=int,default=180)
    parser.add_argument("--worker",action="store_true",help=argparse.SUPPRESS)
    args=parser.parse_args()
    br=(trivial_branch(3,2) if args.control else
        replace(from_blocks(6,[(0,0,1),(args.charge,0,2),(3,0,1)]),dimension_sign=args.dimension_sign))
    suffix=("_nomul" if args.no_multiples else "")+(f"_limit{args.cubic_limit}" if args.cubic_limit else "")
    path=Path("results/associator_6_4")/("cubic_"+br.label()+suffix+".json")
    if not args.worker:
        # PARI owns signal handlers. A separate parent enforces the wall limit
        # without installing a Python SIGALRM handler during PARI arithmetic.
        try:
            subprocess.run([sys.executable,__file__,*sys.argv[1:],"--worker"],
                           check=True,timeout=args.timeout)
            return
        except subprocess.TimeoutExpired:
            result={"id":br.label(),"status":"incomplete_time_bound",
                    "timeout_seconds":args.timeout,"exact_certificate":False}
    else:
        try:
            result=run(ExactLinear(),br,args.all_groups,not args.no_multiples,args.cubic_limit,args.timeout)
        except TimeoutError:
            result={"id":br.label(),"status":"incomplete_time_bound",
                    "timeout_seconds":args.timeout,"exact_certificate":False}
        except KeyboardInterrupt:
            result={"id":br.label(),"status":"incomplete_interrupted","exact_certificate":False}
    path.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("moments","derivations")}),flush=True)


if __name__=="__main__":
    main()
