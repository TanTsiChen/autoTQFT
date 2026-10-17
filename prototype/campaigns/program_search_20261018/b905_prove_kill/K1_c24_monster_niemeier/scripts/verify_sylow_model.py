"""Certify the faithful 2^11:S model in the Leech mod-2 representation."""
import sys,json,random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'pydeps'))
from mmgroup import Xsp2_Co1,XLeech2,mat24
from gf2 import combine

def multiply(a,b):return tuple(combine(x,b) for x in a)
def main():
    sy=json.loads((ROOT/'results/mathieu_sylow.json').read_text())
    c=json.loads((ROOT/'results/conway_cocycles.json').read_text())
    table=sy['multiplication'];perms=sy['permutations'];sg=c['sylow_generators']
    code={int(mat24.gcode_to_vect(i)) for i in range(4096)}
    cb=[int(mat24.gcode_to_vect(1<<i)) for i in range(12)]
    assert all(sum(((v>>i)&1)<<p[i] for i in range(24)) in code for p in perms for v in cb)
    Y=[tuple(map(int,Xsp2_Co1('y',a).as_compressed_Co1_bitmatrix())) for a in range(2048)]
    P=[tuple(map(int,Xsp2_Co1('p',int(mat24.perm_to_m24num(p))).as_compressed_Co1_bitmatrix())) for p in perms]
    I=tuple(1<<i for i in range(24))
    assert len(set(Y))==2048 and len(set(P))==1024
    assert set(Y)&set(P)=={I}
    for i in range(11):
        for a in range(2048):assert multiply(Y[1<<i],Y[a])==Y[(1<<i)^a]
    for g in sg:
        for a in range(1024):assert multiply(P[g],P[a])==P[table[g][a]]
        gi=table[g].index(0)
        for a in range(2048):
            image=int(mat24.op_gcode_perm(a,perms[g]))&2047
            assert multiply(multiply(P[gi],Y[a]),P[g])==Y[image]
    # Certify the split quadratic form from all basis squares and polars.
    for i in range(24):
        assert (XLeech2(1<<i)**2).ord==0
        for j in range(i):
            v=(1<<i)^(1<<j)
            assert ((XLeech2(v)**2).ord>>24)==((v&(v>>12)).bit_count()%2)
    fusion=json.loads((ROOT/'results/mathieu_fusion.json').read_text())
    flat=[i for orb in fusion['fusion'] for i in orb]
    assert sorted(flat)==list(range(752)) and len(fusion['fusion'])==54
    # Linear section equations, independently checked on all H1 basis graphs.
    graphs=0
    for r in c['representatives']:
        ps=[P[i] for i in r['generator_indices']]
        for cocycle in [0]+r['H1_basis']:
            gg=[multiply(Y[(cocycle>>(11*j))&2047],p) for j,p in enumerate(ps)]
            for g in gg:assert multiply(g,g)==I
            for i,g in enumerate(gg):
                for h in gg[:i]:assert multiply(g,h)==multiply(h,g)
            graphs+=1
    # Orders establish Sylow coverage; this uses the standard group orders.
    M24=244823040;Co1=4157776806543360000
    assert Co1%(2048*M24)==0 and (Co1//(2048*M24))%2==1
    out=dict(sign_group_order=2048,Mathieu_sylow_order=1024,
             intersection_order=1,faithful_semidirect_product_order=2097152,
             Co1_order=Co1,monomial_index_in_Co1=Co1//(2048*M24),
             complete_Sylow_representation_verified=True,
             all_1024_permutations_preserve_Golay=True,
             sign_multiplication_checks=11*2048,Mathieu_multiplication_checks=len(sg)*1024,
             conjugation_checks=len(sg)*2048,cocycle_basis_graphs_verified=graphs,
             M24_fusion_partition_verified=True,
             source_dependencies='mmgroup construction of G_x0 and the standard orders |Co1|_2=2^21, |M|_2=2^46')
    (ROOT/'results/sylow_model_verified.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
