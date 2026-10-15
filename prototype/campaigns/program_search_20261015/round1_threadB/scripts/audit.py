"""Independent exact cross-checks of the computational witnesses.

This deliberately uses modular characters to audit the affine fusion algorithm,
and S-intertwining to audit ADE branching, rather than repeating only dimension
identities. It is not an F/R completeness or categorical-existence validator.
"""
import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path

from corpus import *
from exact import *

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results"


def su3_sraw(C,k):
    """Weyl characters at the shifted alcove points, S/S_00."""
    matrix=[]
    for a,b in C.labels:
        row=[]
        for j,(c,d) in enumerate(C.labels):
            char=sum(mult*root(C.n,-2*(2*u*(c+1)+u*(d+1)+v*(c+1)+2*v*(d+1)))
                     for (u,v),mult in su3_weights(a,b).items())
            row.append(char*C.dims[j])
        matrix.append(row)
    return matrix


def main():
    rows=[]
    for k in range(1,6):
        C=su3(k);S=su3_sraw(C,k);r=len(C.labels)
        assert all(S[i][j]==S[j][i] for i in range(r) for j in range(r))
        assert all(S[0][j]==C.dims[j] and S[j][0]==C.dims[j] for j in range(r))
        for i in range(r):
            for j in range(r):
                assert sum(S[i][t]*conjugate(S[j][t],C.n) for t in range(r))==C.D*int(i==j)
        for label in [(1,0),(0,1)]:
            i=C.labels.index(label)
            for j in range(r):
                for t in range(r):
                    assert sum(C.N[i][j][ell]*S[ell][t] for ell in range(r))==S[i][t]*S[j][t]/S[0][t]
        rows.append({"case":C.name,"independent_test":"Weyl-character S symmetry, norm, and diagonalization of both fundamental fusion matrices",
                     "scalar_equalities":2*r*r+2*r*r,"pass":True})
        if k==5:
            op=su3_embedding5(C);B=op["branching_matrix"]
            local=[a for a,s in enumerate(op["sectors"]) if s["local"]]
            Z=[[sum(B[i][a]*B[j][a] for a in local) for j in range(r)] for i in range(r)]
            assert all(sum(S[i][ell]*Z[ell][j] for ell in range(r))==sum(Z[i][ell]*S[ell][j] for ell in range(r)) for i in range(r) for j in range(r))
            assert all(not Z[i][j] or C.phases[i]==C.phases[j] for i in range(r) for j in range(r))
            rows.append({"case":"SU(3)_5 conformal embedding","independent_test":"local branching modular invariant commutes with character S and twist T","pass":True})
    for k,kind in [(10,"E6"),(28,"E8")]:
        C=su2(k);op=ade_exception(C,kind);B=op["branching_matrix"]
        local=[a for a,s in enumerate(op["sectors"]) if s["local"]]
        # Vacuum first, then the other local sectors in their computed order.
        vacuum=next(a for a in local if B[0][a]);local.remove(vacuum);local.insert(0,vacuum)
        A=sum(C.dims[i] for i in op["algebra_labels"])
        ds=[sum(B[i][a]*C.dims[i] for i in range(k+1))/A for a in local]
        if kind=="E6":
            sigma=next(a for a in range(3) if ds[a]*ds[a]==field(C.n).convert(2))
            psi=next(a for a in range(1,3) if a!=sigma)
            order=[0,psi,sigma];local=[local[a] for a in order];ds=[ds[a] for a in order]
            Dsmall=[[1,1,ds[2]],[1,1,-ds[2]],[ds[2],-ds[2],0]]
        else:Dsmall=[[1,ds[1]],[ds[1],-1]]
        for i in range(k+1):
            for b in range(len(local)):
                left=sum(quantum_integer(C.n,(i+1)*(j+1),k+2)*B[j][local[b]] for j in range(k+1))
                right=A*sum(B[i][local[a]]*Dsmall[a][b] for a in range(len(local)))
                assert left==right
        rows.append({"case":f"SU(2)_{k} {kind}","independent_test":"S_C B = B S_child, after clearing the positive normalizations","pass":True})
    # These reported full conformal boundaries are forced by norm-one rows,
    # rather than relying on the optional heuristic Gram-splitting step.
    for C,support in [(su3(5),[(0,0),(2,2)]),
                      (deligne(su2(6),su2(6)),[(0,0),(2,4),(4,2),(6,6)])]:
        r=len(C.labels);ids=[C.labels.index(x) for x in support]
        M=sp.Matrix([[sum(C.N[C.dual[i]][j][a] for a in ids) for j in range(r)] for i in range(r)])
        cols=[]
        while any(M):
            p=next((i for i in range(r) if M[i,i]==1),None)
            assert p is not None, 'branching is not forced by this certificate'
            v=M[:,p];M-=v*v.T;cols.append(v)
            assert all(x>=0 for x in M)
        assert len(cols)==12
        rows.append({"case":C.name,"independent_test":"all 12 Gram columns forced by norm-one rows; no heuristic splitting","pass":True})
        if r==49:
            B=sp.Matrix.hstack(*cols);A=sum(C.dims[i] for i in ids)
            local=[j for j in range(B.cols) if len({C.phases[i] for i in range(r) if B[i,j]})==1]
            local.sort(key=lambda j: next(C.phases[i] for i in range(r) if B[i,j]))
            sqrt2=root(C.n,4)+root(C.n,-4)
            small=[[1,1,sqrt2],[1,1,-sqrt2],[sqrt2,-sqrt2,0]]
            for i,(a,b) in enumerate(C.labels):
                for t in range(3):
                    left=sum(quantum_integer(C.n,(a+1)*(c+1),8)*quantum_integer(C.n,(b+1)*(d+1),8)*int(B[j,local[t]]) for j,(c,d) in enumerate(C.labels))
                    right=A*sum(int(B[i,local[j]])*small[j][t] for j in range(3))
                    assert left==right
            rows.append({"case":"SU(2)_6 x SU(2)_6 -> SO(9)_1","independent_test":"exact modular S branching intertwiner to Ising(9)","pass":True})
    cards=json.loads((OUT/"cards.json").read_text())
    assert len(cards)>=15 and len({c['id'] for c in cards})==len(cards)
    assert all(c['tests'] for c in cards)
    for c in cards:
        assert json.loads((OUT/(c['id']+'.json')).read_text())==c
    literature=json.loads((OUT/'literature.json').read_text())
    assert all(ref in literature['references'] for c in cards for ref in c['references'])
    rings=json.loads((OUT/"ring_canon_checks.json").read_text())
    assert len(rings)==115 and all(not x['categorification_inferred'] if 'categorification_inferred' in x else not x['condensates_or_categorification_inferred'] for x in rings)
    # Immutability check against the hashes recorded at load time.
    for r in rings:
        path=ROOT/"inputs"/"rings"/f"rings_rank{r['rank']}.json"
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r['source_sha256']
    rows.append({"case":"deliverables","independent_test":"per-card tables agree, have tests and resolved references; inputs retain recorded hashes","pass":True})
    (OUT/"audit.json").write_text(json.dumps(rows,indent=2)+"\n")
    print(json.dumps(rows,indent=2))


if __name__=="__main__":main()
