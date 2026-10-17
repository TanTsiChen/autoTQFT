"""Read the full ATLAS Co0 integer generators, recover and verify their Gram form.

Floating SVD proposes a candidate only. Every invariance equation, determinant,
and parity assertion is then verified with exact integer/rational arithmetic.
The independent Golay model is the model used for the subgroup enumeration.
"""
import ast
import json
import re
from pathlib import Path
import numpy as np
from scipy.linalg import svd
from sympy import Matrix
from binary import Quadratic, kernel, image


def main():
    out=Path('results')
    text=(out/'sources/atlas_co0_z_generators.txt').read_text()
    gs=[np.array(ast.literal_eval(re.search(r'g%d:=(\[.*?\]);;' % i,text,re.S).group(1)),
                 dtype=np.int64) for i in (1,2)]
    pairs=[(i,j) for i in range(24) for j in range(i,24)]
    position={p:k for k,p in enumerate(pairs)}
    equations=[]
    for g in gs:
        for i,j in pairs:
            row=[int(g[i,a]*g[j,b] + (g[i,b]*g[j,a] if a!=b else 0))
                 for a,b in pairs]
            row[position[i,j]]-=1
            equations.append(row)
    equations=np.array(equations,dtype=np.int64)
    _,singular,vh=svd(equations.astype(float),full_matrices=False)
    v=vh[-1]
    if v[position[0,0]]<0:v=-v
    scale=min(v[position[i,i]] for i in range(24))
    candidate=np.rint(v*4/scale).astype(np.int64)
    assert np.all(equations@candidate==0)
    gram=np.zeros((24,24),dtype=np.int64)
    for x,(i,j) in zip(candidate,pairs):gram[i,j]=gram[j,i]=x
    assert Matrix(gram).det()==1
    assert all(gram[i,i]%2==0 for i in range(24))
    assert all(Matrix(gram[:k,:k]).det()>0 for k in range(1,25))
    for g in gs:assert np.array_equal(g@gram@g.T,gram)
    q=Quadratic(gram.tolist())
    assert q.index([1<<i for i in range(24)])['w']==12
    matrices=[[sum((int(x)&1)<<j for j,x in enumerate(row)) for row in g] for g in gs]
    def mul(a,b):return [image(v,b) for v in a]
    identity=[1<<i for i in range(24)]
    def order(a,limit=1000):
        v=identity
        for n in range(1,limit+1):
            v=mul(v,a)
            if v==identity:return n
        raise AssertionError('order exceeds limit')
    a,b=matrices
    orders=[order(a),order(b),order(mul(a,b)),order(mul(mul(mul(mul(a,b),a),b),b))]
    assert orders==[2,3,40,6]
    # Load the separate ATLAS binary representation as well, checking standards.
    binary=[]
    for name in ('a','b'):
        lines=(out/f'sources/atlas_co1_f2_{name}.txt').read_text().splitlines()
        assert list(map(int,lines[0].split()))==[1,2,24,24]
        rows=lines[1:]
        assert len(rows)==24 and all(len(r.strip())==24 for r in rows)
        binary.append([sum((int(x)&1)<<j for j,x in enumerate(r.strip())) for r in rows])
    a,b=binary
    binorders=[order(a),order(b),order(mul(a,b)),order(mul(mul(mul(mul(a,b),a),b),b))]
    assert binorders==orders
    quadratic_pairs=[(i,j) for i in range(24) for j in range(i+1,24)]
    def features(v):
        return v | sum(1<<(24+k) for k,(i,j) in enumerate(quadratic_pairs)
                       if (v>>i)&1 and (v>>j)&1)
    invariant_dimensions=[]
    for generators in (matrices,binary):
        equations=[]
        for g in generators:
            equations += [features(g[i])^features(1<<i) for i in range(24)]
            equations += [features(g[i]^g[j])^features((1<<i)^(1<<j))
                          for i,j in quadratic_pairs]
        invariant_dimensions.append(len(kernel(equations,300)))
    assert invariant_dimensions==[1,1]
    result=dict(source='ATLAS 2Co1G1-Zr24B0; Co1G1-f2r24B0',
                integer_generators=[g.tolist() for g in gs], gram=gram.tolist(),
                generators_mod2=matrices, binary_generators=binary,
                exact_integral_isometries=True, gram_determinant=1,
                even_positive_definite=True, quadratic_space=q.index(identity),
                standard_generator_orders=orders,
                invariant_quadratic_dimensions=invariant_dimensions,
                smallest_singular_values=singular[-3:].tolist(),
                role='Full Co0/Co1 representations built independently; Golay model used for Sylow computation')
    (out/'atlas_model.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ['integer_generators','gram','generators_mod2','binary_generators']})


if __name__=='__main__':main()
