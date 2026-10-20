"""Independent exact-coordinate verification of the two quarter-shift witnesses.

Imports no producer or project lattice/phase arithmetic module. The two type
evaluations use projected ambient norms and the dual saturated fixed lattice.
"""
from pathlib import Path
import hashlib
import json
import os
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

ROOT=Path(__file__).resolve().parents[1]


def binary_rank(matrix):
    rows=[[int(x)%2 for x in row] for row in matrix]
    rank=0
    for j in range(len(rows[0]) if rows else 0):
        pivot=next((i for i in range(rank,len(rows)) if rows[i][j]),None)
        if pivot is None:continue
        rows[rank],rows[pivot]=rows[pivot],rows[rank]
        for i in range(rank+1,len(rows)):
            if rows[i][j]:rows[i]=[a^b for a,b in zip(rows[i],rows[rank])]
        rank+=1
    return rank


def integral(matrix):return all(x.q==1 for x in matrix)


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    artifact=ROOT/'results/quarter_round6.json'
    data=json.loads(artifact.read_text())
    for name,digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    answers=[]
    for record in data['records']:
        n,d=record['c'],record['d']
        B,G,S,K=(sp.Matrix(record[key]) for key in ('lattice_basis','gram','isometry','toral_generators'))
        identity=sp.eye(n)
        assert B*B.T==G and G.det()==1 and integral(G)
        assert all(G[j,j]%2==0 for j in range(n))
        # Recover the original defining lattice; equal volume plus inclusion
        # gives equality independently of the producer's rational row HNF.
        A=sp.Matrix.vstack(*[identity[j,:]-identity[-1,:] for j in range(n-1)],4*identity[-1,:])
        u=sp.ones(1,n)/4+sum((identity[j,:] for j in range(d)),sp.zeros(1,n))
        assert integral(A*B.inv()) and integral(u*B.inv())
        assert A.det() in (4,-4) and not integral(u/2*A.inv())
        assert integral(4*u*A.inv()) and not integral(2*u*A.inv())
        assert integral(S) and S*S==identity and S*G*S.T==G
        assert S*B==B[:,[j^1 for j in range(n)]]
        assert binary_rank(K.tolist())==K.rows==n//2
        assert integral(K*(S-identity)/2)
        # This also verifies that projected half-norms descend modulo 2L.
        assert all((G*S.T)[j,j]%2==0 for j in range(n))
        C=sp.Matrix(n,n,lambda i,j:G[i,j] if i>j else G[i,i]/2 if i==j else 0)
        phase=sp.Matrix(record['lift_phase'])
        def cochain(T,row):
            D=C-T*C*T.T
            return int(sum(D[i,j]*row[i]*row[j] for i in range(n) for j in range(i+1,n)))%2
        def value(T,row):return (int((row*phase)[0])+cochain(T,row))%2
        assert all((value(S,identity[i,:])+value(S,S[i,:]))%2==0 for i in range(n))
        # Canonical negation has zero cochain; any sign-phase lift commutes.
        assert C-(-identity)*C*(-identity).T==sp.zeros(n)
        assert C-(-S)*C*(-S).T==C-S*C*S.T
        ambient=K*B
        toral=ambient*ambient.T
        assert all(toral[i,i]%4==0 for i in range(K.rows))
        assert all(x%2==0 for x in toral)
        polar_checks=[]
        for sign,rawU,rawGram in zip((1,-1),record['fixed_lattices'],record['projected_grams'][1:]):
            T=sign*S
            U=sp.Matrix(rawU)
            assert U*(T-identity)==sp.zeros(U.rows,n)
            assert U.rows==U.rank()==n//2
            # A primitive row submodule of the correct rational fixed space
            # equals its saturated fixed lattice. HNF column minors give its
            # lattice index without relying on the producer's Smith kernel.
            assert hermite_normal_form(U).det() in (1,-1)
            assert all(value(T,U[i,:])==0 for i in range(U.rows))
            H=U*G*U.T
            pairings=K*G*U.T
            inverse=H.inv()
            assert all(inverse[j,j].q==1 for j in range(U.rows)) and integral(2*inverse)
            assert integral(pairings*inverse)
            fixed_dual=pairings*inverse*pairings.T
            projected=K*(identity+T)*B/2
            projected_gram=projected*projected.T
            assert fixed_dual==projected_gram==sp.Matrix(rawGram)
            assert integral(projected_gram)
            assert all(projected_gram[i,i]%4==0 for i in range(K.rows))
            assert all(x%2==0 for x in projected_gram)
            # The actual fixed characters are bit vectors. Reducing their
            # integral pairing vectors modulo two changes the dual norm by
            # a multiple of four, so it preserves the twisted type.
            for i in range(K.rows):
                character=pairings[i,:].applyfunc(lambda x:int(x)%2)
                bit_norm=(character*inverse*character.T)[0]
                assert (bit_norm-fixed_dual[i,i])%4==0
            assert (n-U.rows)%8==0
            polar_checks.append(U.rows)
        assert toral==sp.Matrix(record['projected_grams'][0])
        assert n%16==0
        assert record['full_rank_exact']==n//2+2<=5*n//8
        for s in range(2,n.bit_length()):
            if n%(2**s)==0:assert 2*s+n//(2**s)+2<=n//2+2
        answers.append(dict(c=n,rank=n//2+2,toral_rank=K.rows,
                            fixed_ranks=polar_checks,elements_certified=2**(n//2+2)-1))
    assert [(r['c'],r['rank']) for r in answers]==[(48,26),(64,34)]
    out=dict(status='PASS',refined_exact_classes=2,records=answers,
             artifact_sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
             dependency_sha256=data['source_sha256'],
             scope='All lift, toral and coset type identities verified by ambient projection and fixed-dual arithmetic; full upper bound in round6_quarter.tex')
    (ROOT/'results/quarter_round6_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
