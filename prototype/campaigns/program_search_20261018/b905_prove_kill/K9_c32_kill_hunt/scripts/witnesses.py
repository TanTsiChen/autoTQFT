"""Two all-involution verifications of a rank-20 D32+ action, and BW32 rank 18."""
from pathlib import Path
from collections import Counter
import itertools
import json
import numpy as np
from binary import echelon, rank, pack, unpack, nullspace, span, singular_basis
from lattices import Lattice, dplus, barnes_wall
from search_lattices import fixed_equations, polynomial_words

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'

def reed_muller_one(m):
    return [(1<<(1<<m))-1]+[sum(((x>>i)&1)<<x for x in range(1<<m)) for i in range(m)]

def clifford_sign(x,y):
    """Exponent from sorting e_x e_y, with e_i^2=+1."""
    result=0
    while x:
        bit=x&-x
        result^=(y&(bit-1)).bit_count()&1
        x^=bit
    return result

def d32_witness():
    lattice=Lattice('D32+',*dplus(32))
    seed=reed_muller_one(4)
    code=[w<<(16*j) for j in range(4) for w in seed]
    assert rank(code)==20
    full=(1<<64)-1
    assert full==code[0]^code[5]^code[10]^code[15]
    # Nineteen code generators and the Spin center -1, quotienting by +volume.
    complement=code[1:]
    assert rank(complement+[full])==20
    for u in code:
        assert not clifford_sign(u,u)
        for v in code:
            assert clifford_sign(u,v)==clifford_sign(v,u)
    code_words=span(complement)
    weight_hist=Counter(w.bit_count() for w in code_words)
    # Method 1: Ramond/Neveu-Schwarz oscillator vacua, including extension sector.
    fermion_hist=Counter()
    for w in code_words:
        k=w.bit_count()
        assert k%8==0
        for central in (0,1):
            twice_rho=central if not k else min(k,64-k)//8
            fermion_hist[twice_rho]+=1
    # Method 2: independent exact D32+ shifted-coset minimum. Coordinates are 2h.
    # For 0<r<32 the integer and spinor sectors minimize independently; each
    # has a half-integral coordinate on which parity can be corrected for free.
    inner_table={}
    for k in weight_hist:
        for central in (0,1):
            r=k//2
            h2=np.array([1]*r+[0]*(32-r),dtype=np.int64)
            h2[0]+=2*central
            assert h2.sum()%2==0 # 2h is in D32.
            assert int(h2 @ h2)%4==0 # h^2 integral, hence h^2/2 in half Z.
            # Direct closest-vector dynamic programming in both parity cosets.
            costs=[]
            for spinor in (0,1):
                dp=[0,None]
                for target in h2:
                    nxt=[None,None]
                    for parity,cost in enumerate(dp):
                        if cost is None: continue
                        for z in range(-4,5):
                            value=2*z+spinor+int(target)
                            new=cost+value*value
                            p=(parity+z)%2
                            if nxt[p] is None or new<nxt[p]: nxt[p]=new
                    dp=nxt
                costs.append(dp[0])
            # 4*minimum norm = costs; twice conformal weight is norm=cost/4.
            assert min(costs)%4==0
            inner_table[k,central]=min(costs)//4
    inner_hist=Counter()
    for k,count in weight_hist.items():
        for central in (0,1): inner_hist[inner_table[k,central]]+=count
    assert fermion_hist==inner_hist
    assert sum(inner_hist.values())==1<<20 and inner_hist[0]==1
    return {'lattice':lattice.record(),'rank':20,'faithful':True,
            'construction':'preimage of RM(1,4)^4 in Spin(64), quotient by the positive volume element; generators are 19 Clifford monomials and the residual Spin center.',
            'code_basis_hex':[hex(x) for x in code],
            'group_clifford_generator_hex':[hex(x) for x in complement],
            'extra_generator':'-1 in Spin(64)',
            'quotient_relation':'e_1 ... e_64 = +1',
            'elements_checked':1<<20,'nonidentity_elements':(1<<20)-1,
            'code_complement_weight_histogram':dict(sorted(weight_hist.items())),
            'twice_ground_weight_histogram_fermions':dict(sorted(fermion_hist.items())),
            'twice_ground_weight_histogram_lattice_CVP':dict(sorted(inner_hist.items())),
            'all_spectra_in_half_Z':True,
            'independent_CVP_table':[{'negative_real_fermions':k,'central_sign':c,'twice_rho':v}
                                     for (k,c),v in sorted(inner_table.items())]}

def bw_witness():
    lattice=Lattice('BW32',*barnes_wall())
    _,words=polynomial_words(); S=lattice.sign(words[0]); n=32
    F=unpack(nullspace(fixed_equations(S),n),n)
    Wp=F @ (np.eye(n,dtype=np.int64)+S)//2
    Wm=F @ (np.eye(n,dtype=np.int64)-S)//2
    Gp=Wp @ lattice.gram @ Wp.T; Gm=Wm @ lattice.gram @ Wm.T
    Rp=unpack(nullspace(pack(Gp),len(F)),len(F))
    Rm=unpack(nullspace(pack(Gm),len(F)),len(F))
    Ap=unpack(singular_basis(Rm @ Gp @ Rm.T),len(Rm)) @ Rm
    Am=unpack(singular_basis(Rp @ Gm @ Rp.T),len(Rp)) @ Rp
    A=unpack(echelon(pack(np.vstack([Ap,Am]) @ F)),n)
    assert len(A)==16
    matrices=[]
    for projected in (A,A @ (np.eye(n,dtype=np.int64)+S)//2,
                       A @ (np.eye(n,dtype=np.int64)-S)//2):
        G=projected @ lattice.gram @ projected.T
        assert np.all(G%2==0) and np.all(np.diag(G)%4==0)
        matrices.append(G.tolist())
    # This sign has a trivial cocycle in the chosen Barnes--Wall basis.
    H=np.tril(lattice.gram,-1)+np.diag(np.diag(lattice.gram)//2)
    assert np.all((H-S @ H @ S.T)%2==0)
    # Independent exhaustive evaluation on all 65536 toral vectors and both
    # projected shifts, without using the stored polarized Gram certificates.
    values=unpack(span(pack(A)),n)
    checks=[]
    for numerator in (2*values,values @ (np.eye(n,dtype=np.int64)+S),
                      values @ (np.eye(n,dtype=np.int64)-S)):
        assert np.all(numerator%2==0)
        physical=numerator//2 @ lattice.ibasis
        norm_numer=np.einsum('ij,ij->i',physical,physical)
        # physical basis includes den, and the BW coordinate scale is 1/8.
        denom=lattice.den**2*8
        assert np.all(norm_numer%(4*denom)==0)
        checks.append(len(norm_numer))
    return {'lattice':lattice.record(),'rank':18,'kernel_rank':16,'image_rank':2,
            'image_generators':['linear sign x_0','scalar negation'],
            'toral_basis':A.tolist(),'sign_matrix':S.tolist(),
            'projected_gram_certificates':matrices,'independent_exhaustive_counts':checks,
            'trivial_sign_cocycle':True,'involutions_certified':(1<<18)-1,
            'all_spectra_in_half_Z':True}

def bw_sign_witness(indices, name):
    from extraspecial import polar_data, saturated_radical_obstruction
    lattice=Lattice('BW32',*barnes_wall()); _,words=polynomial_words()
    matrices=[lattice.sign(words[i]) for i in indices]
    F,forms=polar_data(lattice,matrices)
    if len(F)==16:
        A=F
    else:
        obs=saturated_radical_obstruction(forms,16)
        assert not obs['excluded']
        A=unpack(obs['forced_radical_basis'],len(F)) @ F
    assert rank(pack(A))==16
    n=32;I=np.eye(n,dtype=np.int64)
    H=np.tril(lattice.gram,-1)+np.diag(np.diag(lattice.gram)//2)
    for S in matrices:
        assert np.all((H-S @ H @ S.T)%2==0)
        assert np.all((A @ S-A)%2==0)
    images=[I]
    for S in matrices: images += [T @ S for T in images]
    images += [-T for T in images]
    assert len({T.tobytes() for T in images})==1<<(len(indices)+1)
    values=unpack(span(pack(A)),n)
    certificates=[]
    for S in images:
        dminus=(32-int(np.trace(S)))//2
        assert dminus%8==0
        numerator=A @ (I+S)
        assert np.all(numerator%2==0)
        W=numerator//2
        G=W @ lattice.gram @ W.T
        assert np.all(G%2==0) and np.all(np.diag(G)%4==0)
        # Method 2 evaluates projected Euclidean vectors for every toral word,
        # independently of the binary basis/polar-form verification above.
        projected=values @ (I+S)
        assert np.all(projected%2==0)
        physical=(projected//2) @ lattice.ibasis
        norm_numer=np.einsum('ij,ij->i',physical,physical)
        assert np.all(norm_numer%(4*lattice.den**2*8)==0)
        certificates.append({'minus_dimension':dminus,'projected_gram':G.tolist(),
                              'vectors_checked':len(values)})
    r=16+len(indices)+1
    return {'lattice':lattice.record(),'rank':r,'kernel_rank':16,
            'image_rank':len(indices)+1,'nonconstant_monomial_indices':indices,
            'toral_basis':A.tolist(),'sign_generators':[S.tolist() for S in matrices],
            'additional_image_generator':'scalar negation',
            'trivial_cocycles':True,'all_lifts_standard':True,
            'coset_certificates':certificates,'elements_checked':1<<r,
            'nonidentity_elements':(1<<r)-1,'all_spectra_in_half_Z':True}

def main():
    OUT.mkdir(exist_ok=True)
    for name,fn in [('d32_rank20',d32_witness),('bw_rank18',bw_witness)]:
        result=fn(); (OUT/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        print(name,result['rank'],result.get('twice_ground_weight_histogram_lattice_CVP','PASS'),flush=True)
    for indices,name in [([0,1],'bw_rank19'),([0,1,5],'bw_rank20')]:
        result=bw_sign_witness(indices,name)
        (OUT/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        print(name,result['rank'],result['elements_checked'],'PASS',flush=True)

if __name__=='__main__': main()
