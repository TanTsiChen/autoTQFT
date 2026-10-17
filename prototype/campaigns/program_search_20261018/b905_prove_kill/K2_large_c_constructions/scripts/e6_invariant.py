"""Recover the unique invariant Boolean cubic of the ATLAS E6(2) 27-module.

Input is parsed as numerical data, never executed. This is finite binary
linear algebra, followed by preparation for an exhaustive polar-rank check.
"""
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from exact import basis, nullspace

ROOT=Path(__file__).resolve().parents[1]
N=27


def read_matrix(name):
    lines=(ROOT/"results"/"literature"/(name+".html")).read_text().splitlines()
    header=list(map(int,lines[0].split()))
    assert header==[1,2,N,N]
    data=[line.strip() for line in lines[1:] if line.strip()]
    assert len(data)==N and all(len(line)==N and set(line)<={"0","1"} for line in data)
    return np.array([[int(x) for x in line] for line in data],dtype=np.int64)


def polynomial_multiply(a,b):
    result=set()
    for x in a:
        for y in b:
            value=x|y
            if value in result:
                result.remove(value)
            else:
                result.add(value)
    return result


def invariant(generators,monomials):
    index={v:i for i,v in enumerate(monomials)}
    constraints=[]
    for gen in generators:
        linear=[{1<<j for j in range(N) if gen[i,j]} for i in range(N)]
        transformed={0:{0}}
        rows=[0]*len(monomials)
        for col,monomial in enumerate(monomials):
            bit=monomial&-monomial
            transformed[monomial]=polynomial_multiply(transformed[monomial^bit],linear[bit.bit_length()-1])
            rows[col]^=1<<col
            for image in transformed[monomial]:
                rows[index[image]]^=1<<col
        constraints.extend(rows)
    answer=nullspace(constraints,len(monomials))
    assert len(answer)==1
    return [m for i,m in enumerate(monomials) if answer[0]>>i&1]


def main():
    generators=[read_matrix("e6_m1"),read_matrix("e6_m2")]
    eye=np.eye(N,dtype=np.int64)
    assert np.array_equal(generators[0]@generators[0]%2,eye)
    assert np.array_equal(generators[1]@generators[1]@generators[1]%2,eye)
    monomials=[sum(1<<i for i in I) for degree in (1,2,3) for I in combinations(range(N),degree)]
    polynomial=invariant(generators,monomials)
    assert any(m.bit_count()==3 for m in polynomial)
    polar=[[0]*N for _ in range(N)]
    for monomial in polynomial:
        if monomial.bit_count()!=3:
            continue
        I=[i for i in range(N) if monomial>>i&1]
        for i in I:
            j,k=[j for j in I if j!=i]
            polar[i][j]^=1<<k
            polar[i][k]^=1<<j
    result=dict(group="ATLAS E62G1-f2r27aB0",dimension=N,
                boolean_monomial_count=len(monomials),invariant_dimension_degrees_1_to_3=1,
                polynomial_monomials=polynomial,degree_histogram={str(d):sum(m.bit_count()==d for m in polynomial) for d in (1,2,3)},
                triple_polar_slices=polar,
                scope="Exact invariant calculation on the ATLAS module. VOA identification is a separately stated representation-theory input.")
    (ROOT/"results"/"e6_invariant.json").write_text(json.dumps(result,indent=2)+"\n")
    # Boolean Mobius transform gives exact values at every one of 2^27 points.
    values=np.zeros(1<<N,dtype=np.uint8)
    values[polynomial]=1
    for bit in range(N):
        width=1<<bit
        blocks=values.reshape(-1,2*width)
        blocks[:,width:]^=blocks[:,:width]
    np.packbits(values, bitorder="little").tofile(ROOT/"results"/"e6_cubic_values.bin")
    np.array(polar,dtype=np.uint32).tofile(ROOT/"results"/"e6_polar_slices.bin")
    result["exhaustive_cubic_value_counts"]={"0":int(np.count_nonzero(values==0)),"1":int(np.count_nonzero(values==1))}
    result["truth_table_storage"]="Little-endian bits: value(x) is bit x%8 of byte x//8; 16 MiB"
    (ROOT/"results"/"e6_invariant.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("polynomial_monomials","triple_polar_slices")}),flush=True)


if __name__=="__main__":
    main()
