"""Exact quarter-shift refinements and explicit full-group rank witnesses."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import sympy as sp
from algebra import bits, pack, rank, echelon, reduce, nullspace, span
from lattices import Lattice, row_hnf

ROOT=Path(__file__).resolve().parents[1]


def matrix_json(matrix):return [[str(x) for x in row] for row in matrix.tolist()]


def construction(n,d):
    identity=sp.eye(n)
    integer=sp.Matrix.vstack(*[identity[j,:]-identity[-1,:] for j in range(n-1)],4*identity[-1,:])
    shift=sp.ones(1,n)/4+sum((identity[j,:] for j in range(d)),sp.zeros(1,n))
    L=Lattice(f'L({n},{d})',row_hnf(integer.col_join(shift)))
    S=L.permutation([j^1 for j in range(n)])
    fixed=L.fixed_binary([S])
    W=sp.Matrix([bits(x,n) for x in fixed])
    positive=W*(identity+S)/2
    negative=W*(identity-S)/2
    assert all(x.q==1 for x in positive) and all(x.q==1 for x in negative)
    qgram=W*L.G*W.T
    plusgram=positive*L.G*positive.T
    assert qgram==plusgram+negative*L.G*negative.T
    k=len(fixed)
    common=nullspace([pack(row) for row in qgram.tolist()+plusgram.tolist()],k)
    def halfnorm(vector,gram):
        row=sp.Matrix(1,k,bits(vector,k))
        return int((row*gram*row.T)[0]/2)%2
    assert len(common)==n//2-2
    assert all(halfnorm(x,qgram)==halfnorm(x,plusgram)==0 for x in common)
    basis=echelon(common)
    complement=[]
    for j in range(k):
        if reduce(1<<j,basis):
            complement.append(1<<j)
            basis=echelon(basis+[1<<j])
    assert len(complement)==4
    quotient=span(complement)
    valid=[x for x in quotient if halfnorm(x,qgram)==halfnorm(x,plusgram)==0]
    plane=next((x,y) for x,y in combinations(valid,2) if x and y and x!=y and x^y in valid)
    chosen=common+list(plane)
    K=sp.Matrix([bits(x,k) for x in chosen])*W
    assert rank(pack(row) for row in K.tolist())==n//2
    projections=[K,K*(identity+S)/2,K*(identity-S)/2]
    grams=[V*L.G*V.T for V in projections]
    assert all(int(M[j,j])%4==0 and all(int(M[j,l])%2==0 for l in range(M.cols))
               for M in grams for j in range(M.rows))
    lift=L.phase_system([S],standard=True,certificate_data=True)
    assert lift['consistent']
    phase=lift['generator_phases'][0]
    fixed_lattices=[L.fixed_rows(T) for T in (S,-S)]
    for T,U in zip((S,-S),fixed_lattices):
        assert all((sum(int(U[j,l])*phase[l] for l in range(n))+L.F(T,U[j,:]))%2==0
                   for j in range(U.rows))
        assert L.type_numerator(T,phase)==n//2
    higher=[dict(s=s,bound=2*s+n//(2**s)+2) for s in range(2,n.bit_length()) if n%(2**s)==0]
    assert all(x['bound']<=n//2+2 for x in higher)
    record=dict(class_id=f'D{n}:quarter',c=n,d=d,base_rank=5*n//8,
                full_rank_exact=n//2+2,gain_bound=n//2+2-5*n//8,
                certificate='round6_quarter.tex: full projective-unitary bound and rank n/2+2 lattice witness',
                refinement_of_previously_closed=True,
                lattice_basis=matrix_json(L.B),gram=matrix_json(L.G),isometry=matrix_json(S),
                toral_generators=matrix_json(K),projected_grams=[matrix_json(M) for M in grams],
                lift_phase=phase,fixed_lattices=[matrix_json(U) for U in fixed_lattices],
                fixed_binary_dimension=k,common_radical_dimension=len(common),
                quotient_dimension=4,common_singular_quotient_dimension=2,
                quotient_values=[[halfnorm(x,qgram),halfnorm(x,plusgram)] for x in quotient],
                higher_projective_bounds=higher,
                elements_certified=2**(n//2+2)-1)
    print(f'PASS L({n},{d}): full exact rank {n//2+2}; {record["elements_certified"]} elements certified algebraically',flush=True)
    return record


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    records=[construction(48,2),construction(64,0)]
    paths=['scripts/quarter_round6.py','round6_quarter.tex','scripts/lattices.py','scripts/algebra.py']
    result=dict(status='PASS',records=records,previous_intervals_refined=2,
                source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
    (ROOT/'results/quarter_round6.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
