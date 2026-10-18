"""Strengthen K2's BW32 extraspecial bound using simultaneous polar radicals."""
from pathlib import Path
import json
import numpy as np
from binary import rank, pack, unpack, echelon, nullspace, quadratic_index
from lattices import Lattice, barnes_wall, integer_matrix
from search_lattices import fixed_equations, polynomial_words

ROOT=Path(__file__).resolve().parents[1]

def polar_data(lattice,generators):
    n=lattice.n; I=np.eye(n,dtype=np.int64)
    F=unpack(nullspace([x for S in generators for x in fixed_equations(S)],n),n)
    group=[I]
    for S in generators: group += [T @ S for T in group]
    forms=[F @ lattice.gram @ F.T]
    for S in group[1:]:
        numerator=F @ (I+S)
        assert np.all(numerator%2==0)
        W=numerator//2
        forms.append(W @ lattice.gram @ W.T)
    return F,forms

def saturated_radical_obstruction(forms,target):
    """If K reaches a form's maximal polar-isotropic dimension, rad(M) <= K."""
    f=len(forms[0]); ranks=[rank(pack(M)) for M in forms]
    forced=[]; active=[]
    for i,r in enumerate(ranks):
        if target>f-r//2:
            return {'excluded':True,'reason':'individual polar bound','form':i,'rank':r}
        if target==f-r//2:
            forced.extend(nullspace(pack(forms[i]),f)); active.append(i)
    R=unpack(echelon(forced),f)
    record={'target_kernel_dimension':target,'saturated_forms':active,
            'forced_radical_span_dimension':len(R),'forced_radical_basis':pack(R)}
    if len(R)>target:
        return {**record,'excluded':True,'reason':'forced radical span exceeds target'}
    for i,M in enumerate(forms):
        restricted=R @ M @ R.T
        if np.any(restricted%2):
            return {**record,'excluded':True,'reason':'forced radical span not isotropic',
                    'violated_form':i,'restricted_polar':(restricted%2).tolist()}
    return {**record,'excluded':False}

def main():
    lattice=Lattice('BW32',*barnes_wall()); _,words=polynomial_words()
    linear=[lattice.sign(w) for w in words[:5]]; rows=[]
    for k in range(1,6):
        generators=linear[:k]
        F,forms=polar_data(lattice,generators)
        pr=[rank(pack(M)) for M in forms]
        cap=min(16,quadratic_index(forms[0])['index'],len(F)-max(pr)//2)
        obstruction=saturated_radical_obstruction(forms,19-(k+1))
        rows.append({'orbit':'linear signs','k':k,'fixed_dimension':len(F),
                     'polar_ranks':pr,'initial_kernel_bound':cap,'image_rank_with_negation':k+1,
                     'initial_total_bound':cap+k+1,'rank19_obstruction':obstruction,
                     'final_total_bound':min(cap+k+1,18) if obstruction['excluded'] else cap+k+1})
    # The other Omega^+(10,2) orbit of maximal singular quotient subspaces:
    # retain Z_0,...,Z_3 and replace Z_4 by translation X_4.
    P=np.zeros((32,32),dtype=np.int64)
    for j in range(32): P[j,j^16]=1
    X=integer_matrix(lattice.basis*__import__('sympy').Matrix(P)*lattice.inverse)
    assert np.array_equal(X @ lattice.gram @ X.T,lattice.gram)
    F,forms=polar_data(lattice,linear[:4]+[X]); pr=[rank(pack(M)) for M in forms]
    cap=min(16,quadratic_index(forms[0])['index'],len(F)-max(pr)//2)
    obs=saturated_radical_obstruction(forms,13)
    rows.append({'orbit':'four Z signs and X_4','k':5,'fixed_dimension':len(F),
                 'polar_ranks':pr,'initial_kernel_bound':cap,'image_rank_with_negation':6,
                 'initial_total_bound':cap+6,'rank19_obstruction':obs,
                 'final_total_bound':min(cap+6,18) if obs['excluded'] else cap+6})
    result={'scope':'Representatives from the extraspecial orbit reduction proved in K2; arbitrary torus-shifted lifts.',
            'rows':rows,'upper_bound':max(x['final_total_bound'] for x in rows)}
    (ROOT/'results'/'extraspecial_refinement.json').write_text(json.dumps(result,indent=2)+'\n')
    for row in rows: print(row['orbit'],row['k'],row['initial_total_bound'],row['final_total_bound'],row['rank19_obstruction']['reason'] if row['rank19_obstruction']['excluded'] else 'open')

if __name__=='__main__': main()
