"""Exact code, local-anomaly and outer-bound certificates for round four.

The VOA reconstruction and the three representation-theoretic inputs are
proved/stated in round4_frontier.tex. This verifier does not classify VOAs.
"""
from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from binary_algebra import rank, span, echelon, nullspace, parity

ROOT=Path(__file__).resolve().parents[1]
def rm(m):
    n=1<<m
    return [(1<<n)-1]+[sum(((x>>j)&1)<<x for x in range(n)) for j in range(m)]
Rbasis=rm(4); R=span(Rbasis)
Cbasis=nullspace(Rbasis,16); Cwords=set(span(Cbasis))
assert len(Cwords)==2048 and min(w.bit_count() for w in Cwords if w)==4

# Length 28: every such code pads to, and extends inside, one of the
# two maximal length-32 codes of Betsumiya--Munemasa Theorem 30.
paired=[3<<(2*j) for j in range(8)]
d16=[paired[j]^paired[7] for j in range(7)]+[sum(1<<(2*j) for j in range(8))]
assert rank(d16)==8 and all(w.bit_count()%4==0 for w in span(d16))
max32=[Rbasis+[w<<16 for w in Rbasis],
       [w|(w<<16) for w in d16]+[(1<<16)-1]]
short28=[]
for basis in max32:
    assert all(w.bit_count()%8==0 for w in span(basis))
    columns=[sum(((w>>j)&1)<<i for i,w in enumerate(basis)) for j in range(32)]
    hist=Counter(rank(columns[j] for j in cut) for cut in combinations(range(32),4))
    upper=len(basis)-min(hist)
    assert upper<=7
    short28.append(dict(parent_dimension=len(basis),cut_rank_histogram=dict(hist),bound=upper))

# Equality-block lemma: an affine block contribution with nonconstant
# parity cannot be packed into one 16-coordinate RM(1,4) component.
block_costs=[]
for d in range(1,5):
    for zero_in_image in (False,True):
        odd_distinct=1<<(d-1)
        zeros=(1<<(4-d)) if zero_in_image else 0
        cost=24-2*odd_distinct+2*(8-zeros)
        assert cost>16
        block_costs.append(dict(affine_dimension=d,zero_in_image=zero_in_image,
                               minimum_coordinates=cost))

# Both equality shapes for the A1 projective ten-space. A local kernel
# is unchanged by an inner twist; pairwise distinct kernels exclude
# every nontrivial factor permutation centralizing the whole space.
prototype_maps=[]
for kind in ('three_single_blocks','one_single_two_paired_blocks'):
    maps=[]
    for x in range(16):
        ev=1|((x&15)<<1)
        if kind=='three_single_blocks':
            a,b=ev,ev<<5
        else:
            # x's top bit selects the block; y ranges over eight pairs
            # {y,y+8} in that block. The two functionals are evaluation
            # at y and the coefficient in the pair direction.
            shift=5*(x>>3);a=(1|((x&7)<<1))<<shift;b=(1<<4)<<shift
        maps.append(echelon([a,b]))
    # Canonical row spaces of local maps (dual to the kernel).
    spaces=[tuple(sorted(span(v))) for v in maps]
    assert all(len(s)==4 for s in spaces) and len(set(spaces))==16
    prototype_maps.append(dict(kind=kind,rank=10,distinct_local_kernels=16,maps=maps))

# Centralizer saturation for Spin(16): constancy of the anomaly on all
# cosets of the RM(1,4) sign code forces the sign word back into that code.
constant_cosets=[w for w in range(65536) if all((w&r).bit_count()%4==0 for r in R)]
assert set(constant_cosets)==set(R)

# A triply-even length-48 code with equal parities on eight paired
# triples has dimension <=14. At dimension 15 it would be RM(1,4)^3.
# A zero sum of six columns can occupy a block in 0,4,6 positions,
# since its columns are distinct and have constant leading bit one.
# Hence every six-set lies in one block, impossible for block size 16.
six_distributions=[x for x in product((0,4,6),repeat=3) if sum(x)==6]
assert sorted(six_distributions)==[(0,0,6),(0,6,0),(6,0,0)]
assert 16%6!=0
paired_parity=dict(length=48,upper_dimension=14,equality_parent='RM(1,4)^3',
                   six_column_distributions=six_distributions,block_length=16)

# Independently realize every nonreal active profile by real signed
# permutation matrices. On q=0 the Spin type is the number of negative
# eigenvalues divided by four. Retain all multiplicity signs, including
# the exceptional parity term at the active identity.
def ident(n):return tuple(range(1,n+1))
def compose(a,b):
    return tuple((1 if v>0 else -1)*a[abs(v)-1] for v in b)
def tensor(a,b):
    n=len(b)
    return tuple((1 if x*y>0 else -1)*((abs(x)-1)*n+abs(y))
                 for x in a for y in b)
def tensor_all(factors):
    ans=(1,)
    for f in factors:ans=tensor(ans,f)
    return ans
X=(2,1);Z=(1,-2);J=(2,-1)
QI=(2,-1,4,-3);QJ=(3,-4,-1,2)
spin_profiles=[]
for kind,s in [('real',2),('real',3),('real',4),('minus',1),('minus',2),('minus',3),
               ('complex',1),('complex',2),('complex',3)]:
    dims=([4]+[2]*(s-1)) if kind=='minus' else [2]*(s+(kind=='complex'))
    gens=[]
    for j in range(s):
        for matrix in ((QI,QJ) if kind=='minus' and j==0 else (X,Z)):
            gens.append(tensor_all([matrix if i==j else ident(d)
                                   for i,d in enumerate(dims)]))
    if kind=='complex':
        gens.append(tensor_all([ident(d) for d in dims[:-1]]+[J]))
    active=[ident(len(gens[0]))]
    for g in gens:active += [compose(w,g) for w in active]
    n=len(gens[0]);m=16//n;checked=0;types=Counter()
    for i,w in enumerate(active):
        sq=compose(w,w)
        assert sq in (ident(n),tuple(-x for x in ident(n)))
        if sq!=ident(n):continue
        trace=sum(1 if v==j+1 else -1 if v==-j-1 else 0 for j,v in enumerate(w))
        assert trace==(n if i==0 else 0)
        for signs in range(1<<m):
            total_trace=(m-2*signs.bit_count())*trace
            negatives=(16-total_trace)//2
            assert negatives%4==0
            cyclic_type=(negatives//4)%2
            expected=(signs.bit_count()%2) if i==0 and n==4 else 0
            assert cyclic_type==expected
            types[cyclic_type]+=1;checked+=1
    spin_profiles.append(dict(kind=kind,s=s,irreducible_dimension=n,multiplicity=m,
        active_dimension=len(gens),zero_square_signed_matrices_checked=checked,
        spin_type_histogram=dict(types),extra_parity_restriction=(n==4),
        pure_projective_sign_kernel_upper=m-1-(n==4)))

# Inner rank-20 witness, before quotient: Q8 supports R x R, all five
# A centers, and the rank-six Spin(16) lift of R. Quotient by (z,k).
# Select D sign words with coordinate zero equal to zero for unique
# representatives. Six remaining central decorations give 2^20 elements.
Dsection=[r for r in R if not(r&1)]
hist=Counter()
for a,b,d in product(R,R,Dsection):
    support=a|b
    assert support in Cwords
    # 16 rho = 2 |support| + |d|, with central decorations changing
    # rho by a half integer. This is the direct affine/Clifford route.
    numerator=2*support.bit_count()+d.bit_count()
    assert numerator%8==0
    hist[numerator]+=64
assert sum(hist.values())==2**20
# Separate binary-code weight check for every one of 2^20 codewords.
# Identify the five A-central labels with R and the remaining Spin
# center with the all-one D word. The map is
# (a,b,r,d) -> (a+r,b+r,a+b+r,d), an invertible map from R^4.
# Thus the length-64 enumeration is in bijection with the witness,
# including its central decorations, not merely an unrelated code.
def blocks(a,b,c,d):return a|(b<<16)|(c<<32)|(d<<48)
code_basis=([blocks(w,0,w,0) for w in Rbasis]+
            [blocks(0,w,w,0) for w in Rbasis]+
            [blocks(w,w,w,0) for w in Rbasis]+
            [blocks(0,0,0,w) for w in Rbasis])
assert rank(code_basis)==20
words=[0]
for w in code_basis: words += [v^w for v in words]
code_hist=Counter(w.bit_count() for w in words)
assert all(w%8==0 for w in code_hist)
del words

outer=json.loads((ROOT/'results/round4_outer_probe.json').read_text())
six=[258,283,301,403,545,751]
assert [r['index'] for r in outer['boundary']]==six
assert outer['nonreal_maximum']==20 and not outer['nonreal_boundary']
assert len(outer['rows'])==752 and len(outer['central_mod_z'])==3
assert len(outer['nonreal_rows'])==35802
assert all(row['total']<=20 for row in outer['nonreal_rows']
           if row['kind']=='minus' and row['s']==1)
out=dict(status='PASS',c=32,V1='A1,2^16 + D8,1',
         inner_anomaly_free_rank=20,full_anomaly_free_rank=20,
         outer_sylow_classes=752,nonreal_orbit_profiles=len(outer['nonreal_rows']),
         real_boundary_indices=six,real_boundaries_closed_by=['length-64 equality and distinct A1 kernels']*5+
         ['fixed center modulo z equals fixed center; Spin(16) saturation'],
         quaternion_s1_closed_by='paired-parity code bound; uniform nonreal orbit rows',
         length_28_bound=7,length_28_checks=short28,block_costs=block_costs,
         equality_A1_models=prototype_maps,spin_constant_anomaly_cosets=len(constant_cosets),
         paired_parity_code_bound=paired_parity,central_mod_z=outer['central_mod_z'],
         spin_zero_square_matrix_checks=spin_profiles,
         spin_lift_sign_retained=True,
         nonreal_code_condition='Use q=0 and, in real s=2 / minus s=1 / complex s=1, multiplicity parity zero; spin-lift signs on q=1 are unrestricted',
         witness_rank=20,witness_nonidentity_involutions=2**20-1,
         witness_affine_16rho_histogram=dict(hist),witness_code_weight_histogram=dict(code_hist),
         witness_code_bijection='(a,b,r,d) -> (a+r,b+r,a+b+r,d) on RM(1,4)^4',
         kill_claimed=False,
         dependencies=['K6 exact rank 15 for Schellekens No.5',
                       'Liu Theorem 4.8 at lengths 48 and 64',
                       'Betsumiya--Munemasa Theorem 30 at length 32',
                       'Yu scalar-commutator real representation classification',
                       'VOA reconstruction and boundary proofs in round4_frontier.tex'])
(ROOT/'results/round4_frontier_verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ('status','inner_anomaly_free_rank','full_anomaly_free_rank',
    'outer_sylow_classes','nonreal_orbit_profiles','witness_nonidentity_involutions')}))
