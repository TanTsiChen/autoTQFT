"""Construct holomorphic lattice candidates from two 2-modular catalogue entries."""
from pathlib import Path
import json
import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
from catalogue import read_catalogue,power,sample_images
from binary import nullspace,unpack,pack,singular_basis,quadratic_index,rank
from lattices import integer_matrix

ROOT=Path(__file__).resolve().parents[1]

def main():
    summaries=[]
    for name in ('Q32','Q32a'):
        source=read_catalogue(ROOT/'results'/'sources'/(name+'.html'))
        G=np.array(source['gram'],dtype=np.int64)
        R=unpack(nullspace(pack(G),32),32)
        assert len(R)==16
        disc=R @ G @ R.T
        assert np.all(disc%2==0)
        disc//=2
        assert quadratic_index(disc)['index']==8
        U=unpack(singular_basis(disc),16) @ R
        T=hermite_normal_form(sp.Matrix.vstack(2*sp.eye(32),sp.Matrix(U)).T).T/2
        Gnew=integer_matrix(T*sp.Matrix(G)*T.T)
        assert sp.Matrix(Gnew).det()==1 and np.all(np.diag(Gnew)%2==0)
        # Search only original-lattice symmetries retaining this discriminant glue.
        generators=[np.array(S,dtype=np.int64) for S in source['generators']]
        rng=np.random.default_rng(9057+len(name));current=np.eye(32,dtype=np.int64)
        inv=T.inv(); td=integer_matrix(2*T); ti=integer_matrix(inv)
        kept={(-np.eye(32,dtype=np.int64)).tobytes():-np.eye(32,dtype=np.int64)}
        discarded=0
        for _ in range(300):
            for _ in range(3):current=current @ generators[int(rng.integers(len(generators)))]
            S=power(current,source['odd_group_order'])
            if np.array_equal(S,np.eye(32,dtype=np.int64)):continue
            for _ in range(source['v2_group_order']):
                SS=S @ S
                if np.array_equal(SS,np.eye(32,dtype=np.int64)):break
                S=SS
            num=td @ S @ ti
            if np.any(num%2):discarded+=1;continue
            Snew=num//2
            assert np.array_equal(Snew @ Gnew @ Snew.T,Gnew)
            kept[Snew.tobytes()]=Snew
        # A universally available, explicitly certified rank-17 action.
        A=unpack(singular_basis(Gnew),32)
        assert len(A)==16
        GA=A @ Gnew @ A.T
        assert np.all(GA%2==0) and np.all(np.diag(GA)%4==0)
        result={'source':name,'source_determinant':source['determinant'],
                'discriminant_quadratic_gram':disc.tolist(),
                'isotropic_glue_basis_mod2':(U%2).tolist(),
                'overlattice_change_of_basis':[[str(x) for x in row] for row in T.tolist()],
                'overlattice_gram':Gnew.tolist(),'overlattice_determinant':1,
                'minimum_norm_lower_bound':2,'extremality':'not determined',
                'retained_sampled_involutions':len(kept),
                'sampled_involutions_rejected_by_glue':discarded,
                'random_walk_draws':300,'toral_basis_rank16':A.tolist(),
                'toral_gram_certificate':GA.tolist(),'certified_rank':17,
                'extra_generator':'standard negation, twisted weight 2',
                'retained_isometry_matrices':[S.tolist() for S in kept.values()]}
        (ROOT/'results'/(name+'_unimodular_overlattice.json')).write_text(json.dumps(result,indent=2)+'\n')
        summaries.append({k:v for k,v in result.items() if k in ['source','overlattice_determinant','extremality','retained_sampled_involutions','random_walk_draws','certified_rank']})
        print(name,'unimodular overlattice: rank17, retained',len(kept),'involutions',flush=True)
    (ROOT/'results'/'quebbemann_overlattices.json').write_text(json.dumps(summaries,indent=2)+'\n')

if __name__=='__main__':main()
