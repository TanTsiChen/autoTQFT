"""Bind the unitary gauge and its reversed double to the frozen exact scalar predicates."""
import os,json,measure
measure.begin()
from pathlib import Path
from itertools import product
import sympy as S
from autotqft.verification import scalar
fib=json.loads(Path('results/Fib.json').read_bytes())
assert fib==json.loads((Path(os.environ['AUTOTQFT_REPO_ROOT'])/'prototype/fixtures/braided/fibonacci.json').read_bytes())
d=S.GoldenRatio;t=1/S.sqrt(d)
for k,n in enumerate(['Fib','ZFib'],1):
    spec=json.loads(Path('results/'+n+'.json').read_bytes())
    names=spec['basis_labels']
    assert names[0]=='1' and len(names)==2**k
    assert spec['dual']=={x:x for x in names}
    def fusion(a,b,c):return all(((a>>j&1)+(b>>j&1)+(c>>j&1))!=1 for j in range(k))
    want={q for q in product(range(2**k),repeat=3) if fusion(*q)}
    assert want=={tuple(names.index(row[z]) for z in 'abc') for row in spec['fusion_coefficients'] if row['n']==1}
    for key,v in spec['f_symbols'].items():
        a,b,c,z,e,f=[names.index(w) for w in key.split('|')]
        val=1
        for j in range(k):
            if (a&b&c&z)>>j&1:val*=t if (e^f)>>j&1 else (-1)**(e>>j&1)*t*t
        assert S.simplify(S.sympify(v)-val)==0
    for key,v in spec['r_symbols'].items():
        a,b,c=[names.index(w) for w in key.split('|')]
        val=sum((-1)**j*(3 if c>>j&1 else -4) for j in range(k) if (a&b)>>j&1)
        assert S.simplify(S.sympify(v)-S.exp(S.I*S.pi*val/5))==0
    print(n,len(want),'fusion entries',len(spec['f_symbols']),'F',len(spec['r_symbols']),'R',flush=True)
    tests=scalar.check_stages(spec)
    assert len(tests)==2 and all(x['outcome']=='PROVED' for x in tests)
    print(tests,flush=True)
assert S.simplify((1+d*d)**2-5*d*d)==0
print('4 self-dual simples. Global dimension 5 phi^2.')
