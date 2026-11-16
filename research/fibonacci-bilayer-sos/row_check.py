"""Check both full shared-row matrices exactly, stripping off the common basis metric."""
from itertools import product
from math import comb, prod
import numpy as np

from overlap import conjugate_rows


def row_norm(dims):
    weights=np.array([prod(comb(d-1,j) for d,j in zip(dims,indices))
                      for indices in product(*(range(d) for d in dims))],dtype=np.int64)
    return weights


def exact_row_match(act,coord,rows,shift=None,raw_pair=False):
    """Check Tr_right rho == Tr_left rho for a glide orbit or a periodic layer.

    Split the product weight D as D_row times D_environment. Both marginals
    have the same diagonal congruence sqrt(D_row) and the same normalization.
    For a periodic layer average each row's two adjacent-strip positions.
    """
    if coord.dtype!=np.int32 or coord.shape!=(len(act.states),2) or not coord.any():
        raise ValueError('invalid integer amplitudes')
    width=len(act.dims)//rows
    dims=act.dims[:width]
    if dims*rows!=act.dims: raise ValueError('nonuniform rows')
    n=prod(dims)
    index=np.arange(n)
    row_down=np.unravel_index(index, dims)
    charges=np.sum(row_down,axis=0)
    groups=[index[charges==j] for j in range(int(charges.max())+1)]
    norms=row_norm(dims*(rows-1))
    size=int(abs(coord.astype(np.int64)).max())
    copies=6 if shift is not None else rows
    def gram(c,site):
        shape=(n,)*rows+(2,)
        z=np.zeros((n**rows,2),np.int64)
        z[act.states]=c
        z=np.moveaxis(z.reshape(shape),site,0).reshape(n,-1,2)
        xr,xi=z[:,:,0].copy(),z[:,:,1].copy()
        result=np.zeros((2,n,n),np.int64)
        for indices in groups:
            # Distinct conserved row weights cannot share an environment ket.
            keep=np.any((xr[indices]!=0)|(xi[indices]!=0),axis=0)
            # Each component of a partial product is at most twice this weighted
            # sum. Include both endpoints and all copies in the accumulation.
            if 4*copies*sum(map(int,norms[keep]))*size**2>=2**63:
                raise ValueError('row Gram exceeds signed integer bounds')
            rc=xr[indices][:,keep];ic=xi[indices][:,keep]
            er=rc*norms[keep];ei=ic*norms[keep]
            pos=np.ix_(indices,indices)
            result[0][pos]=er @ rc.T+ei @ ic.T
            result[1][pos]=ei @ rc.T-er @ ic.T
        return result
    difference=np.zeros((2,n,n),np.int64)
    if raw_pair:
        if rows!=2: raise ValueError('an unaveraged strip has two rows')
        difference=gram(coord,0)-gram(coord,1)
    elif shift is None:
        # Summing y on each endpoint is the simultaneous y-translation average.
        # Simultaneous x averaging preserves the resulting matrix identity.
        for y in range(rows):
            difference+=gram(coord,y)-gram(coord,(y+1)%rows)
    else:
        if rows!=2: raise ValueError('a glide must act on two rows')
        if n==512:
            ex,tx=conjugate_rows(act.states,shift)
        else:
            d=dims[0]
            if dims!=(d,)*3 or d not in (2,4): raise ValueError('unsupported row')
            a,b=np.divmod(act.states,n)
            tx1=lambda z:(z%d**2)*d+z//d**2
            v=b
            for _ in range(shift): v=tx1(v)
            ex=np.searchsorted(act.states,n*v+a)
            tx=np.searchsorted(act.states,n*tx1(a)+tx1(b))
        for p in (np.arange(len(ex)),tx,tx[tx],ex,ex[tx],ex[tx[tx]]):
            difference+=gram(coord[p],0)-gram(coord[p],1)
    return int(np.max(np.abs(difference)))


def check_strip_trial(kind,states,acts,top,small,cover):
    if kind in ('0','1','2'):
        return exact_row_match(acts[0][2],states[2],2,int(kind))
    results=[]
    for l,k in enumerate(kind[-2:]):
        if k=='t': results.append(exact_row_match(top[0][l],states[2+l],3))
        elif k=='c': results.append(exact_row_match(cover[0][0],states[2+l],4))
        else: results.append(exact_row_match(small[0][l],states[2+l],2,int(k)))
    # A tensor product of equal marginal pairs remains equal after the common
    # B polarisation flip or independent spin-rotation averages.
    return max(results)
