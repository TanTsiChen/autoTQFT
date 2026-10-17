"""Arithmetic certificates for the E6^4 exclusion in K1_REPORT.tex."""
import json,itertools,math
from pathlib import Path
from gf2 import nullspace,quadratic_data
ROOT=Path(__file__).resolve().parents[1]

def t3(a,b,c):
    out=0
    for k in (0,3,6):
        x,y,z=(a>>k)&7,(b>>k)&7,(c>>k)&7
        for i,j,l in ((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0)):
            out^=((x>>i)&1)&((y>>j)&1)&((z>>l)&1)
    return out

def main():
    # E6 root Gram matrix: each diagonal is 2, each edge contributes -1.
    edges=[(0,2),(2,3),(1,3),(3,4),(4,5)]
    q=lambda x: ((x.bit_count())+sum(((x>>i)&1)*((x>>j)&1) for i,j in edges))%2
    toral=quadratic_data([1<<i for i in range(6)],q)
    assert toral['max_singular_dimension']==2
    assert sum(q(x) for x in range(64))==36
    # Every 7-space in F2^9 is the annihilator of exactly one 2-space.
    checked=0
    for p,r in itertools.combinations(range(9),2):
        free=[j for j in range(r) if j!=p]
        for a in range(1<<p):
            x=(1<<p)|a
            for mask in range(1<<len(free)):
                y=(1<<r)|sum(((mask>>i)&1)<<j for i,j in enumerate(free))
                L=nullspace([x,y],9)
                assert len(L)==7
                assert any(t3(a,b,c) for a,b,c in itertools.combinations(L,3))
                checked+=1
    assert checked==43435
    # A six-space on which T vanishes: two coordinates in each triple.
    witness=[1<<i for i in (0,1,3,4,6,7)]
    assert not any(t3(a,b,c) for a,b,c in itertools.combinations(witness,3))
    # MacWilliams / Krawtchouk nonnegativity for even-weight additive
    # length-four codes over the additive alphabet F2^3.
    def K(j,i):
        return sum((-1)**s*7**(j-s)*math.comb(i,s)*math.comb(4-i,j-s)
                   for s in range(j+1) if s<=i and j-s<=4-i)
    coefficients={str(j):[K(j,i) for i in (0,2,4)] for j in (1,3)}
    assert coefficients=={'1':[28,12,-4],'3':[1372,-84,-4]}
    feasible=[]
    for rank in range(13):
        N=1<<rank
        vals=[a2 for a2 in range(N) if 32+16*a2-4*N>=0 and 1376-80*a2-4*N>=0]
        if vals:feasible.append(rank)
    assert max(feasible)==6
    out=dict(E6_toral_quadratic_space=toral,toral_2A_count=36,
             classification='Yu Section 6 and ADL Table 5: toral, or contained in F2^2 x F2^3 with anomaly OR3.',
             alternating_three_form=dict(dimension=9,codimension_two_spaces_checked=checked,
                all_have_nonzero_restriction=True,max_isotropic_dimension=6,witness_basis=witness),
             even_weight_F8_length4=dict(Krawtchouk_coefficients=coefficients,
                inequality='B1>=0 gives A2>=N/4-2; B3>=0 gives A2<=(344-N)/20; hence N<=64.',maximum_binary_dimension=6),
             E6_squared_anomaly_free_bound=7,
             E6_fourth_inner_bounds_by_nontoral_factors={'0':12,'1':13,'2':14,'3':14,'4':14},
             E6_fourth_full_VOA_bound=15,
             outer_argument='GL2(3) has elementary rank 2 and permutation kernel C2. Single-transposition image gives inner bound 6+7=13; other nontrivial images have at most 2 component orbits.')
    (ROOT/'results/e6_audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
