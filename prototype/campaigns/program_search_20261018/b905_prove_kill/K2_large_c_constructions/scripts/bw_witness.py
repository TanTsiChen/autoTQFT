"""Construct and certify nonproduct mixed torus/sign actions on BW lattices.

The four projection cosets are checked by exact quadratic identities on a
basis and all polar pairs; this verifies EVERY involution, not a sample.
"""
import json
from pathlib import Path

import numpy as np

from barnes_wall import lattice, sign_action, fixed_equations
from exact import basis, gram_functions, nullspace, quadratic_space
from mixed_anomaly import bits

ROOT=Path(__file__).resolve().parents[1]


def main():
    output=[]
    for m in (5,7):
        _,gram,exponents=lattice(m)
        n=len(gram)
        sign=sign_action(m,[1],exponents)
        identity=np.eye(n,dtype=np.int64)
        fixed=nullspace(fixed_equations([sign]),n)
        vectors=np.array([bits(v,n) for v in fixed])
        projected=[]
        qfunc=[]
        polar=[]
        for s in (sign,-sign):
            rows=vectors @ (identity+s)
            assert not np.any(rows%2)
            rows//=2
            projected.append(rows)
            local_gram=rows @ gram @ rows.T
            q,b=gram_functions(local_gram.tolist())
            qfunc.append(q)
            polar.append(b)
        dim=len(fixed)
        radicals=[]
        for b in polar:
            radicals.append(nullspace([sum(b(1<<i,1<<j)<<j for j in range(dim)) for i in range(dim)],dim))
        # H_+ = rad B_-, H_- = rad B_+. Each carries one quadratic form.
        assert all(qfunc[0](v)==0 for v in radicals[0])
        assert all(qfunc[1](v)==0 for v in radicals[1])
        plus=quadratic_space(radicals[1],qfunc[0],polar[0])
        minus=quadratic_space(radicals[0],qfunc[1],polar[1])
        chosen=basis(plus["singular_basis"]+minus["singular_basis"])
        for q,b in zip(qfunc,polar):
            assert all(q(v)==0 for v in chosen)
            assert all(b(v,w)==0 for v in chosen for w in chosen)
        toral=[]
        for v in chosen:
            lift=0
            for i,root in enumerate(fixed):
                if v>>i&1:
                    lift^=root
            toral.append(lift)
        q,b=gram_functions(gram.tolist())
        assert len(basis(toral))==len(toral)
        assert all(q(v)==0 for v in toral)
        assert all(b(v,w)==0 for v in toral for w in toral)
        # Recheck the actual ambient representatives after binary row
        # reduction, independently of the intermediate F-coordinate forms.
        ambient=np.array([bits(v,n) for v in toral])
        actual_projection_grams=[]
        for s in (sign,-sign):
            rows=ambient @ (identity+s)
            assert not np.any(rows%2)
            rows//=2
            pg=rows @ gram @ rows.T
            assert not np.any(pg%2)
            assert not np.any(np.diag(pg)%4)
            actual_projection_grams.append(pg.tolist())
        for v in toral:
            vector=bits(v,n)
            assert not np.any((vector @ sign-vector)%2)
        h=np.tril(gram,-1)+np.diag(np.diag(gram)//2)
        assert not np.any(np.tril((h-sign @ h @ sign.T)%2,-1))
        assert n%16==0
        data=dict(m=m,c=n,toral_rank=len(toral),group_rank=len(toral)+2,
                  toral_basis_bitmasks=toral,sign_polynomial_monomial=1,
                  projected_gram_certificates=actual_projection_grams,
                  q_plus_witt_data={key:value for key,value in plus.items() if key!="singular_basis"},
                  q_minus_witt_data={key:value for key,value in minus.items() if key!="singular_basis"},
                  involutions_covered=2**(len(toral)+2)-1,
                  types_in_four_projection_cosets=[0,0,0,0],
                  certificate="Toral q, q(pi_+ v), q(pi_- v) vanish identically; sign and negation lift commute and square to one",
                  faithfulness="Independent toral basis, and four distinct isometries 1,-1,sigma,-sigma")
        output.append(data)
        print(json.dumps({k:v for k,v in data.items() if k not in ("toral_basis_bitmasks","projected_gram_certificates")}),flush=True)
    (ROOT/"results"/"bw_witness.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__=="__main__":
    main()
