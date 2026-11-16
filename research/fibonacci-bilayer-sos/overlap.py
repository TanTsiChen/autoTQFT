"""Complete adjacent-strip marginal equality and a scalar SOS search within its dual."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
import numpy as np
from bilayer import clean,scalar
from rotated import split

ROW_DIMENSION=512
ROW_MATRIX_COORDINATES=ROW_DIMENSION**2

@lru_cache
def row_chiralities():
    """C3 averages of scalar chiralities on triples of the six spins in one row."""
    forms=[]
    for triple in combinations(range(6),3):
        coeff=Counter()
        for dx in range(3):
            key,sign=scalar(tuple(2*((i//2+dx)%3)+i%2 for i in triple))
            coeff[key]+=sign
        orbit=tuple(sorted(clean(coeff).items()))
        if orbit and orbit not in forms and tuple((k,-c) for k,c in orbit) not in forms:
            forms.append(orbit)
    return tuple(forms)

def shape(params):
    """Add X on the first physical row and -X on the second, with zero torus sum."""
    m=len(row_chiralities())
    if len(params)!=8+m or any(not isinstance(t,F) for t in params):
        raise ValueError('eight distribution weights and complete row-chirality weights required')
    parts,shift=split(params[:8])
    dims,terms,copies=parts[2]
    amended=Counter(terms)
    for orb,x in zip(row_chiralities(),params[8:]):
        for k,s in orb:
            amended[k]+=x*s
            amended[tuple(i+6 for i in k)]-=x*s
    return [*parts[:2],(dims,clean(amended),copies)],shift

def partials(states, coord, local_norm):
    """Full row density matrices of a product-basis vector in orthogonal coordinates."""
    v=np.asarray(coord)
    vals=v if np.iscomplexobj(v) else v[:,0]+1j*v[:,1]
    vals=vals*np.sqrt(local_norm); vals/=np.linalg.norm(vals)
    phi=np.zeros(ROW_DIMENSION**2,complex)
    phi[states]=vals
    phi=phi.reshape((ROW_DIMENSION,)*2)
    return phi @ phi.conj().T,phi.T @ phi.conj()

def conjugate_rows(state_codes,kind):
    """T:(a,b)->(t^l b,a); repeated T and simultaneous cyclic shifts form a group.
    Orbit averaging gives equal matrix-valued row marginals in a common lattice frame.
    """
    if kind not in (0,1,2):
        raise ValueError('unknown relative translation')
    a,b=np.divmod(state_codes,ROW_DIMENSION)
    digits=np.array(np.unravel_index(np.arange(512),(8,8,8))).T
    tx=np.ravel_multi_index(digits[:,[1,2,0]].T,(8,8,8))
    move=np.arange(512)
    for _ in range(kind): move=tx[move]
    def index(row,col):
        dest=512*row+col; p=np.searchsorted(state_codes,dest)
        if not np.array_equal(state_codes[p],dest):
            raise ValueError('unsupported state permutation')
        return p
    return index(move[b],a),index(tx[a],tx[b])
