"""All overlap equalities as matrix maps on positive whole-layer and strip densities.

Small examples can use explicit matrices. The actual 3x3 certificates use
the adjoints or compatible partial traces from a shared parent.
"""
from math import prod
import numpy as np


def reduce_density(rho,dims,keep):
    """Partial trace onto the ordered physical sites in keep."""
    n=len(dims)
    if len(set(keep))!=len(keep) or any(k<0 or k>=n for k in keep):
        raise ValueError('invalid partial trace coordinates')
    if rho.shape!=(prod(dims),prod(dims)): raise ValueError('invalid density shape')
    rest=[j for j in range(n) if j not in keep]
    axes=list(keep)+rest
    kept=prod(dims[i] for i in keep);traced=prod(dims[i] for i in rest)
    arr=rho.reshape(tuple(dims)*2).transpose(axes+[j+n for j in axes])
    return np.trace(arr.reshape(kept,traced,kept,traced),axis1=1,axis2=3)


def marginal_differences(layer_a,layer_b,strip,dimensions,strip_sites,row_length):
    """Return all three matrix differences for one oriented strip in its local coordinates.

    layers are translation/quarter-turn averaged, strip_sites is in row order.
    Call for each translated/rotated placement when densities are unaveraged.
    In translation-reduced coordinates the two parallel-strip marginals are
    the two end rows of the same strip.
    """
    da,db=dimensions
    if len(strip_sites)!=2*row_length or len(set(strip_sites))!=len(strip_sites):
        raise ValueError('one strip consists of two disjoint rows')
    def full_sites(rho,d):
        if d<2: raise ValueError('local dimension must be at least two')
        n=0;dim=1
        while dim<rho.shape[0]:
            dim*=d;n+=1
        if dim!=rho.shape[0]:raise ValueError('invalid full layer dimension')
        return (d,)*n
    dims=(da,db)*len(strip_sites)
    end=2*row_length
    aa=reduce_density(layer_a,full_sites(layer_a,da),strip_sites)
    bb=reduce_density(layer_b,full_sites(layer_b,db),strip_sites)
    return (reduce_density(strip,dims,range(end))-reduce_density(strip,dims,range(end,2*end)),
            aa-reduce_density(strip,dims,range(0,len(dims),2)),
            bb-reduce_density(strip,dims,range(1,len(dims),2)))
