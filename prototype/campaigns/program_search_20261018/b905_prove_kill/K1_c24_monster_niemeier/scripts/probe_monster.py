"""Explore explicit liftable Conway subgroups; results are not exhaustive."""
import sys, json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import MM, XLeech2, Xsp2_Co1, mat24
from gf2 import basis, fixed_space, quadratic_data

def q(v):
    return (XLeech2(v)**2).ord >> 24

def main():
    random.seed(905)
    rows=[]
    for r in range(12):
        samples=[]
        for _ in range(40):
            aa=basis(random.sample(range(1,2048),r))
            if len(aa)!=r:
                continue
            gg=[Xsp2_Co1('y',a) for a in aa]
            fixed=fixed_space([g.as_compressed_Co1_bitmatrix() for g in gg])
            data=quadratic_data(fixed,q)
            data['bound']=1+r+data['max_singular_dimension']
            data['A_basis']=list(aa)
            samples.append(data)
        best=max(samples,key=lambda a:a['bound'])
        rows.append({'rank_A':r,'sample_count':len(samples),'min_bound':min(a['bound'] for a in samples),'maximum_sampled_bound':best})
        print(rows[-1],flush=True)
    (ROOT/'results/monster_sign_probe.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__': main()
