"""Finite certificates for mixed four/six-A neighbour full-group bounds."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import hashlib
import json
import os

ROOT=Path(__file__).resolve().parents[1]


def basis(rows):
    piv={}
    for x in rows:
        while x:
            i=x.bit_length()-1
            if i in piv:x^=piv[i]
            else:
                piv[i]=x
                break
    return tuple(piv[i] for i in sorted(piv,reverse=True))


def span(rows):
    out={0}
    for x in rows:out|={v^x for v in tuple(out)}
    return out


def permute(x,p):
    return sum(((x>>i)&1)<<j for i,j in enumerate(p))


def parts(n,minimum=1):
    if n==0:yield ();return
    for x in (1,2,4,8):
        if minimum<=x<=n:
            for rest in parts(n-x,x):yield (x,)+rest


def glue_certificate(a,b):
    am=(1<<a)-1;bm=(1<<b)-1;eps=(a//2+b)%2
    def pack(x,y,v,s):return x|(y<<a)|(v<<(2*a))|(s<<(2*a+b))
    def unpack(w):return w&am,(w>>a)&am,(w>>(2*a))&bm,w>>(2*a+b)
    code=set()
    kernel=set()
    for t,x,s in product(range(2),range(1<<a),range(1<<b)):
        if (x.bit_count()+s.bit_count())%2==eps*t:
            code.add(pack(x,x^(am*t),bm*t,s))
        if (x.bit_count()+s.bit_count())%2==eps*t:
            kernel.add(pack(x^(am*t),x,bm*t,s))
    assert code==kernel and len(code)==1<<(a+b)
    gen=basis(code)
    def pairing(u,w):
        x,y,v,s=unpack(u);X,Y,V,S=unpack(w)
        return ((x&X).bit_count()+(y&Y).bit_count()+(v&S).bit_count()+(s&V).bit_count())%2
    assert all(not pairing(u,w) for u,w in product(gen,repeat=2))
    minimum=100
    for word in code-{0}:
        x,y,v,s=unpack(word)
        # Four times conformal weight: E7=3, A1=1, D8 vector=2,
        # either spinor=4.  This also checks even lattice glue.
        w=3*x.bit_count()+y.bit_count()
        w+=sum(4 if s>>j&1 else 2 if v>>j&1 else 0 for j in range(b))
        assert w%4==0
        minimum=min(minimum,w//4)
    assert minimum>=2
    allowed=[]
    for p in permutations(range(a)):
        for flips in range(1<<b):
            if all(pack(x,permute(y,p),v^(s&flips),s) in code
                   for x,y,v,s in map(unpack,gen)):
                allowed.append((list(p),flips))
    assert allowed==[(list(range(a)),0)]
    return dict(a=a,b=b,glue_words=sorted(code),generators=list(gen),
                encoding="E7 x | A1 y << a | D8 vector v << 2a | D8 spin s << (2a+b)",
                central_kernel_words=sorted(kernel),minimum_nonzero_coset_weight=minimum,
                relative_permutation_and_flip_candidates=__import__('math').factorial(a)*(1<<b),
                relative_permutations_and_flips_allowed=allowed,residual_center_rank=a+b,
                center_relation_quantum_exponent=eps)


def strong_or_certificate():
    n=4;size=1<<n;one=(1<<size)-1
    lines={a:sum(((a&x).bit_count()%2)<<x for x in range(size)) for a in range(size)}
    forms={0:()}
    for a in range(1,size):forms[lines[a]]=(a,)
    for a in range(1,size):
        for b in range(a+1,size):forms[lines[a]|lines[b]]=basis((a,b))
    families={}
    for f,g in product(forms,repeat=2):
        if f!=g:families.setdefault(f^g,set()).add(f)
    hist=Counter();checks=0;maxgap=-100
    for nu,fam in families.items():
        seq=sorted(fam);supports=[()]*(1<<len(seq));derivatives=[()]*(1<<len(seq))
        derivatives[0]=(nu,)
        for mask in range(1,1<<len(seq)):
            bit=mask&-mask;i=bit.bit_length()-1;prev=mask^bit;f=seq[i]
            supports[mask]=basis((*supports[prev],*forms[f]))
            derivatives[mask]=basis((*derivatives[prev],nu,one^f^nu))
            h=len(supports[mask]);d=len(derivatives[mask])
            J=[x for x in range(size) if all((x&s).bit_count()%2==0 for s in supports[mask])]
            zeros=[x for x in J if not (nu>>x&1)]
            assert len(zeros)==1<<len(basis(zeros))
            k=n-h-(len(zeros).bit_length()-1)
            assert 0<=k<=2
            gap=h+k-d
            assert gap<=2
            hist[str(gap)]+=1;checks+=1;maxgap=max(maxgap,gap)
    return dict(ambient_dimension=n,OR_functions=len(forms),nonzero_differences=len(families),
                all_nonempty_subfamilies_checked=checks,maximum_h_plus_k_minus_d=maxgap,
                gap_histogram=dict(hist))


def subspaces(p):
    spaces={frozenset((0,))};todo=list(spaces)
    while todo:
        U=todo.pop()
        for v in range(1,1<<p):
            if v in U:continue
            V=U|{x^v for x in U}
            if V not in spaces:spaces.add(V);todo.append(V)
    return {d:sorted((U for U in spaces if len(U)==1<<d),key=lambda U:tuple(sorted(U)))
            for d in range(p+1)}


def action(sizes,spaces,p):
    out=[list(range(sum(sizes))) for _ in range(p)];start=0;it=iter(spaces)
    for n in sizes:
        rows=() if n==1 else basis(next(it))
        for j in range(p):
            shift=sum(((r>>j)&1)<<i for i,r in enumerate(rows))
            for k in range(n):out[j][start+k]=start+(k^shift)
        start+=n
    return out


def invariant_centers(gens,n,eps):
    relation=(1<<n)-1|(eps<<n);pivot=relation.bit_length()-1
    representatives=[x for x in range(1<<(n+1)) if not(x>>pivot&1)]
    def move(x,g):return permute(x&((1<<n)-1),g)|(x&(1<<n))
    fixed=[x for x in representatives if all(move(x,g)^x in (0,relation) for g in gens)]
    return len(fixed).bit_length()-1


def permutation_certificate():
    spaces={p:subspaces(p) for p in range(5)}
    profiles=[]
    for a in (4,6):
        for b in range(1,9-a):
            eps=(a//2+b)%2;count=Counter();reps={}
            for A in parts(a):
                for B in parts(b):
                    if max(B)>2:continue
                    sizes=A+B;logs=[n.bit_length()-1 for n in sizes if n>1]
                    f=A.count(1)+B.count(1)
                    for p in range(max(logs,default=0),sum(logs)+1):
                        for U in product(*(spaces[p][d] for d in logs)):
                            if len(basis(v for W in U for v in W))!=p:continue
                            common=set(range(1<<p))
                            for W in U:common.intersection_update(W)
                            e=0 if f or eps else len(common).bit_length()-1
                            key=(A,B,p,e);count[key]+=1;reps.setdefault(key,U)
            for (A,B,p,e),multiplicity in sorted(count.items()):
                fa=A.count(1);qa=len(A)-fa;fb=B.count(1);qb=len(B)-fb
                gens=action(A+B,reps[(A,B,p,e)],p)
                cent=invariant_centers(gens,a+b,eps)
                assert cent==fa+qa+fb+qb+e
                common=9*fa//2+7*qa+5*fb+8*qb+e+p
                nz=common+2+qa
                z=common+(2+2*qa if fa>=4 else 2*qa if fa==2 else 2*qa-1)
                assert nz<=5*(a+b) and z<=5*(a+b)
                profiles.append(dict(a=a,b=b,A_orbit_sizes=A,B_orbit_sizes=B,
                    permutation_rank=p,extra_invariant_center_dimension=e,
                    invariant_center_dimension=cent,faithful_dual_systems=multiplicity,
                    representative_permutation_generators=gens,
                    bound_nu_nonzero_on_kernel=nz,bound_nu_zero_on_kernel=z,
                    benchmark=5*(a+b)))
    return profiles


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    records=[]
    for t in range(8,4,-1):
        for a in (4,6):
            for b in range(1,t-a+1):
                u=t-a-b
                records.append(dict(class_id=f'E8(t={t};p=0,a={a},b={b},i={u})',c=8*t,
                    base_rank=5*t,full_rank_exact=5*t,gain_bound=0,
                    certificate='round6_e8_mixed_higha.tex: mixed central quotient, strengthened OR support estimate and all component actions'))
    assert len(records)==13
    capacities=[]
    for f in (0,2,4,6):
        for n in range(f+1):
            for b in range(5):
                bound=3*(f-n)+2*n+3*n//2+4*b
                assert bound<=7*f//2+4*b
                capacities.append(dict(fixed_E7=f,N_models=n,fixed_D8=b,
                                       center_quotient_capacity=bound))
    data=dict(status='thirteen exact mixed high-A full-group exclusions',records=records,
              glue=[glue_certificate(a,b) for a in (4,6) for b in range(1,9-a)],
              strong_OR=strong_or_certificate(),permutation_profiles=permutation_certificate(),
              capacities=capacities,
              theorem_dependencies=['full E8 tensor-product bound and adapted transport witnesses',
                'E7 square-zero-subgroup lemma and T/N models','linear-anomaly binary master bound',
                'regular inverse orbifolds and pointwise affine-kernel lemma',
                'round6_mixed_lowb.tex general mixed low-compression inverse-base lemma'])
    paths=['scripts/round6_e8_mixed_higha.py','round6_e8_mixed_higha.tex',
           'round6_mixed_lowb.tex','round6_e8_purea.tex','round6_pure_b.tex','round6_e8_d4.tex']
    data['source_sha256']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
    (ROOT/'results/round6_e8_mixed_higha.json').write_text(json.dumps(data,indent=2)+'\n')
    print(f"PASS candidate: {len(records)} high-A records; {len(data['permutation_profiles'])} orbit profiles; "
          f"{data['strong_OR']['all_nonempty_subfamilies_checked']} OR subfamilies")


if __name__=='__main__':main()
