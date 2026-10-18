"""Recover explicit Type II Z4 codes from the searched even neighbours."""
from pathlib import Path
import json
from collections import Counter
import sympy as sp
from algebra import rank,pack,span

ROOT=Path(__file__).resolve().parents[1]


def main():
    models=json.loads((ROOT/'results/code_lattices.json').read_text())
    records=[];weights={}
    for model in models:
        n=model['n'];idx=model['code_index_one_based'];key=f'{n}:{idx}'
        if key not in weights:
            hist=Counter(x.bit_count() for x in span(model['code']))
            minimum=min(x for x in hist if x)
            weights[key]={'weight_enumerator':dict(sorted(hist.items())),'minimum':minimum}
        if model['kind']!='neighbor':continue
        B=sp.Matrix([[sp.Rational(x) for x in row] for row in model['B']])
        scale=sp.Rational(model['scale'])
        R=sp.diag(*[sp.Matrix([[2,2],[2,-2]]) for _ in range(n//2)])
        assert scale*R*R.T==4*sp.eye(n)
        embedding=R*B.inv()
        assert all(x.q==1 for x in embedding)
        assert abs(embedding.det())==2**n
        C=4*B*R.inv()
        assert all(x.q==1 for x in C)
        code=[[int(x)%4 for x in row] for row in C.tolist()]
        assert all(sum(a*b for a,b in zip(x,y))%4==0 for x in code for y in code)
        assert all(sum(min(x,4-x)**2 for x in row)%8==0 for row in code)
        residue=[pack(row) for row in code]
        assert all(x.bit_count()%4==0 for x in residue)
        extremal=weights[key]['minimum']>=8
        rec={'n':n,'source_binary_code_index':idx,'Z4_generators':code,
             'Z4_code_log2_size':n,'binary_residue_dimension':rank(residue),
             'binary_source_minimum':weights[key]['minimum'],
             'norm4_frame_embedding':[[int(x) for x in row] for row in embedding.tolist()],
             'even_unimodular':True,'minimum_norm_4_certified':extremal,
             'reason':'Integer-neighbour sector has no norms below 4 when binary distance >=8; half-coordinate sector has norm >= n/8; displayed norm-4 frame attains 4',
             'scope':'These are framed lattice VOAs. This is not a classification of non-lattice Z4-code VOAs.'}
        records.append(rec)
    out={'binary_codes_verified':len(weights),'weight_enumerators':weights,
         'Z4_codes':len(records),'extremal_lattice_models':sum(x['minimum_norm_4_certified'] for x in records),'records':records}
    (ROOT/'results/z4_frames.json').write_text(json.dumps(out,indent=2)+'\n')
    print({k:v for k,v in out.items() if k not in ['records','weight_enumerators']})


if __name__=='__main__':main()
