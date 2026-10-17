"""Independent hexacode stabilizer, central-neighbor and saturation audit."""
from common import *
from itertools import product, permutations, combinations
from collections import Counter

def mul(a,b):
    p=0
    while b:
        if b&1:p^=a
        b>>=1;a<<=1
        if a&4:a^=7
    return p

def pack(w):return sum(a<<(2*i) for i,a in enumerate(w))
def unpack(x):return [(x>>(2*i))&3 for i in range(6)]
def pairing(x,y):
    return parity(((x&0x555)*2)&y)^parity(((y&0x555)*2)&x)
def weight(x):return sum(bool(x>>(2*i)&3) for i in range(6))

def hexacode():
    return {pack([a,b,c,a^b^c,a^mul(2,b)^mul(3,c),a^mul(3,b)^mul(2,c)])
            for a,b,c in product(range(4),repeat=3)}

def action(x,p):
    w=unpack(x);out=0
    for i,a in enumerate(w):
        if a:
            j=p[3*i+a-1];out|=(j%3+1)<<(2*(j//3))
    return out

def stabilizer(C):
    # All maps x_i -> scale_i * x_i^(2^e), followed by a factor permutation.
    # Exhaust all 6! * 3^6 * 2 choices; obtain the full 3.S6, then odd-index cover.
    sysgens=[unpack(x) for x in basis(C)[::2]]
    # Use the three explicit F4 generators, avoiding binary-basis ordering choices.
    sysgens=[[1,0,0,1,1,1],[0,1,0,1,2,3],[0,0,1,1,3,2]]
    S=permutation_closure([(1,0,2,3,4,5),(2,3,0,1,4,5),
                           (0,1,3,2,4,5),(0,1,2,3,5,4)],6)
    assert len(S)==16
    small=[]; full_count=0; permpart=Counter()
    for p in permutations(range(6)):
        for e in [0,1]:
            rows=[[mul(a,a) if e else a for a in w] for w in sysgens]
            for scales in product([1,2,3],repeat=6):
                good=True
                for w in rows:
                    v=sum(mul(a,s)<<(2*p[i]) for i,(a,s) in enumerate(zip(w,scales)))
                    if v not in C:good=False;break
                if not good:continue
                full_count+=1;permpart[p]+=1
                if p in S:
                    perm=[]
                    for i,s in enumerate(scales):
                        for a in [1,2,3]:
                            b=mul(s,mul(a,a) if e else a)
                            perm.append(3*p[i]+b-1)
                    small.append(tuple(perm))
    assert full_count==2160 and set(permpart.values())=={3}
    identity=tuple(range(18))
    small=[identity]+sorted(set(small)-{identity})
    assert len(small)==48
    assert all(action(c,p) in C for c in C for p in small)
    return small,full_count

def main():
    C=hexacode();cb=basis(C)
    assert len(C)==64 and Counter(map(weight,C))=={0:1,4:45,6:18}
    assert all(pairing(a,b)==0 for a in C for b in C)
    reps={}
    for x in range(4096):
        r=reduce(x,cb)
        if r not in reps or (weight(x),x)<(weight(reps[r]),reps[r]):reps[r]=x
    histogram=Counter(weight(x) for x in reps.values())
    assert histogram=={0:1,1:18,2:45}
    neighbor_rows=[]
    for r,z in reps.items():
        if weight(z)!=2:continue
        C0={c for c in C if not pairing(c,z)}
        new=C0|{c^z for c in C0}
        roots=[unpack(c) for c in new if weight(c)==2]
        pairs=[{i for i,a in enumerate(w) if a} for w in roots]
        assert len(new)==64 and len(roots)==3
        assert set.union(*pairs)==set(range(6)) and sum(map(len,pairs))==6
        neighbor_rows.append({'central_representative':z,'norm_two_words':[pack(w) for w in roots],
                              'roots':336,'type':'D8^3'})
    allowed=[()] + [(z,) for z in reps.values() if weight(z)==1]
    for i in range(6):allowed.append((1<<(2*i),2<<(2*i)))
    # Exhaustively rule out further allowed planes or a dimension-three space.
    normone={r for r,z in reps.items() if weight(z)==1}
    planes={frozenset([a,b,a^b]) for a,b in combinations(normone,2) if a^b in normone}
    assert len(planes)==6
    assert not any(all(x^c in normone for x in pl) for pl in planes for c in normone-pl)
    group,full_count=stabilizer(C)
    es=elementary_subgroups(group);hist=Counter(len(gs) for _,gs in es)
    assert hist=={0:1,1:23,2:35,3:6}
    rows=[];alternatives=0
    for _,gs in es:
        if not gs:
            rows.append({'rank':0,'bound':15,'reason':'connected triality/code proof'});continue
        fixed=[c for c in C if all(action(c,group[g])==c for g in gs)]
        tests=[]
        for K in allowed:
            if not all(reduce(action(z,group[g])^z,cb)==0 for g in gs for z in K):continue
            ann=[c for c in fixed if all(not pairing(c,z) for z in K)]
            d=len(ann).bit_length()-1
            bound=len(gs)+len(K)+9+d
            assert bound<=15
            alternatives+=1;tests.append({'central_generators':K,'fixed_annihilator_dimension':d,'bound':bound})
        rows.append({'rank':len(gs),'generators':gs,'fixed_code_dimension':len(fixed).bit_length()-1,
                     'alternatives':tests,'bound':max(t['bound'] for t in tests)})
    assert alternatives==166
    R=[sum((a>>4^parity((a&15)&x))<<x for x in range(16)) for a in range(32)]
    Rb=basis(R); lower=span([x<<(16*j) for j in range(3) for x in Rb])
    assert len(lower)==32768
    assert all(x.bit_count()%8==0 and all(((x>>(8*i))&255).bit_count()%4==0 for i in range(6)) for x in lower)
    assert all(255<<(8*i) in lower for i in range(6))
    save('d4_components.json',{'full_component_order':full_count,'odd_index_cover_order':48,
          'actual_elementary_histogram':dict(hist),'nontrivial_central_alternatives':alternatives,
          'central_cocode_norm_histogram':dict(histogram),'neighbor_rows':neighbor_rows,
          'component_rows':rows,'full_bound':15,'rank15_sign_code_dimension':15,
          'rank15_code_weight_histogram':dict(Counter(x.bit_count() for x in lower))})
    print('D4: full 2160-element component group; all 65 cover images; 166 alternatives; rank 15.',flush=True)

if __name__=='__main__':main()
