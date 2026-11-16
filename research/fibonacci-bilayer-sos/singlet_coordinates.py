"""Coupled highest-weight coordinates for the physical spin-zero bilayer at k=(0,0)."""
from functools import lru_cache
from itertools import product
import math
import numpy as np
from scipy.linalg import null_space
from scipy.sparse import coo_matrix
from full_layer_trial import orbit, integer_action, bare_layers
from rectangular_tori import _COS_R, _COS_S, _SIN_R, _SIN_S
from strip_index import orthogonal
from whole_layer_upper import transfer

MOMENTA = tuple(product(range(3), range(4)))
ZERO = (0, 0)
ROOTS = (_COS_R + np.sqrt(3.) * _COS_S + 1j * (_SIN_R + np.sqrt(3.) * _SIN_S)) / 2


def add(k, q):
    return ((k[0] + q[0]) % 3, (k[1] + q[1]) % 4)


def neg(k):
    return ((-k[0]) % 3, (-k[1]) % 4)


def angles(k):
    return np.array([(4*k[0]*x+3*k[1]*y) % 12 for x,y in MOMENTA])


def local_angles(q):
    return np.array([(4*q[0]*(i%3) + 3*q[1]*(i//3)) % 12 for i in range(12)])


def coefficients():
    rows = transfer()
    if any(rows[i][j] != rows[0][(j%3-i%3)%3 + 3*((j//3-i//3)%4)]
           for i in range(12) for j in range(12)):
        raise ValueError('interlayer kernel is not a torus convolution')
    # Use the four integral Fourier quadratures. On this torus all coefficients are rational.
    from fractions import Fraction
    result = {}
    for q in MOMENTA:
        idx = local_angles(q)
        parts = [sum(w*int(a[t]) for w,t in zip(rows[0],idx))/2
                 for a in (_COS_R,_COS_S,_SIN_R,_SIN_S)]
        if any(parts[1:]):
            raise ValueError('the exchange kernel has a non-rational Fourier coefficient')
        if parts[0] != Fraction(0):
            result[q] = float(parts[0])
    return result


class Layer:
    def __init__(self, d):
        self.d = d
        self.terms = bare_layers()[0 if d==4 else 1]
        self.h_error = 0.

    @lru_cache(None)
    def basis(self, s):
        return orbit(self.d, magnetic=s)

    @lru_cache(None)
    def selection(self, s, k):
        reps, ds, powers, pos, arg, stabilizer, size = self.basis(s)
        ids = np.flatnonzero(~np.any(stabilizer & (angles(k)[:,None]!=0), axis=0))
        lookup = np.full(len(reps), -1, dtype=np.int32)
        lookup[ids] = np.arange(len(ids),dtype=np.int32)
        return ids,lookup

    def dim(self, s, k):
        return len(self.selection(s,k)[0])

    @lru_cache(None)
    def h(self, s, k):
        parts,den,w = integer_action(self.d,self.terms,self.basis(s),k)
        h, err = orthogonal(parts,den,w)
        self.h_error = max(self.h_error, err)
        if err > 1e-9 or np.max(np.diff(h.indptr))>160:
            raise ValueError('unresolved bare-layer matrix')
        return h

    @lru_cache(None)
    def zentries(self, s, k, q):
        src, _ = self.selection(s,k)
        _,dst = self.selection(s,add(k,q))
        digits = self.basis(s)[1]
        # Each sum has twelve terms. Stabilizers forbidden in the destination cancel.
        z = ((self.d-1)/2-digits[src])  @  ROOTS[local_angles(q)] / np.sqrt(12.)
        keep = dst[src]>=0
        return dst[src[keep]],np.flatnonzero(keep),z[keep]

    def z(self, s, k, q, x):
        if q == ZERO:
            return x * (s/np.sqrt(12.))
        dst,src,values = self.zentries(s,k,q)
        y=np.zeros((self.dim(s,add(k,q)), x.shape[1]),dtype=complex)
        y[dst]=values[:,None]*x[src]
        return y

    @lru_cache(maxsize=144)
    def plus(self, s, k, q):
        reps,ds,powers,_,_,_,sizes = self.basis(s)
        _,_,_,pos,arg,_,dsizes = self.basis(s+1)
        src,_ = self.selection(s,k)
        kp=add(k,q)
        dst,lookup=self.selection(s+1,kp)
        kp_angles=angles(kp)
        q_angles=local_angles(q)
        rows=[]; cols=[]; data=[]
        for j in range(12):
            digits=ds[src,j]
            ix=np.flatnonzero(digits>0)
            codes=reps[src[ix]]-powers[j]
            orbit_id=pos[codes]
            if np.any(orbit_id<0):
                raise ValueError('raising left its magnetic weight')
            row=lookup[orbit_id]
            keep=row>=0
            ix=ix[keep]; codes=codes[keep]; orbit_id=orbit_id[keep]
            n=digits[ix]
            phase=ROOTS[(q_angles[j]-kp_angles[arg[codes]])%12]
            values=phase*np.sqrt((sizes[src[ix]]*n*(self.d-n))/(12.*dsizes[orbit_id]))
            rows.append(row[keep]); cols.append(ix); data.append(values)
        return coo_matrix((np.concatenate(data),(np.concatenate(rows),np.concatenate(cols))),
                          shape=(len(dst),len(src))).tocsr()

    def highest(self, s, k, x):
        """Remove higher-spin components; every subtracted column is in range(J_-)."""
        if self.dim(s,k)==0 or s==6*(self.d-1):
            return x
        # On spin s+1 and s+2 the two nonconstant terms cancel the input exactly.
        p=self.plus(s,k,ZERO)
        a=p @ x
        if s+1<6*(self.d-1):
            r=self.plus(s+1,k,ZERO)
            a=a-(12./(2*(2*s+3)))*(r.conj().T @ (r @ a))
        return x-(12./(2*s+2))*(p.conj().T @ a)

    def purify(self,s,k,x):
        """Orthogonally project discovery columns using the gapped raising map."""
        if self.dim(s,k)==0 or s==6*(self.d-1):
            return x
        p=self.plus(s,k,ZERO)
        adj=p.conj().T.tocsr()
        for _ in range(2):
            y=p @ x
            if np.linalg.norm(y)<1e-12:
                break
            # All nonzero squared singular values of F_+ are
            # (j-s)(j+s+1)/12. CG solves columns independently.
            w=np.zeros_like(y)
            v=y.copy()
            rr=np.sum(abs(y)**2,axis=0)
            for j in range(45):
                active=rr>1e-29
                if not np.any(active):
                    break
                a=p @ (adj @ v)
                den=np.sum((v.conj()*a).real,axis=0)
                scale=np.divide(rr,den,out=np.zeros_like(rr),where=active & (den>0))
                w+=v*scale
                y-=a*scale
                new=np.sum(abs(y)**2,axis=0)
                beta=np.divide(new,rr,out=np.zeros_like(rr),where=active)
                v=y+v*beta
                rr=new
            x=x-adj @ w
        if np.linalg.norm(p @ x)>3e-10*max(1.,np.linalg.norm(x)):
            raise ValueError('highest-weight purification did not converge')
        return x


class SmallLayer:
    def __init__(self,layer,frames=None):
        self.layer=layer
        self.u={}
        self.h={}
        for s in range(7):
            for k in MOMENTA:
                key=(s,k);n=layer.dim(s,k)
                if frames is not None:
                    u=frames[key]
                elif not n or s==6:
                    u=np.eye(n,dtype=complex)
                else:
                    u=null_space(layer.plus(s,k,ZERO).toarray(),rcond=1e-12)
                h=layer.h(s,k).toarray() if n else np.empty((0,0),complex)
                if frames is None and u.shape[1]:
                    _,v=np.linalg.eigh(u.conj().T @ h @ u)
                    u=u @ v
                self.u[key]=np.ascontiguousarray(u)
                self.h[key]=u.conj().T @ h @ u
        for (s,k),u in self.u.items():
            expected=layer.dim(s,k)-(layer.dim(s+1,k) if s<6 else 0)
            if u.shape!=(layer.dim(s,k),expected):
                raise ValueError('incomplete highest-weight frame in one B momentum')
        if [sum(self.u[s,k].shape[1] for k in MOMENTA) for s in range(7)]!=[132,297,275,154,54,11,1]:
            raise ValueError('incomplete B spin multiplicities')

    def transitions(self,active):
        """All ordered spin-preserving channels, and the upward half of spin-changing channels."""
        out=[]
        for s,k in active:
            b=self.u[s,neg(k)]
            for q,c in coefficients().items():
                kp=add(k,q); qb=neg(q)
                if s and (s,kp) in active:
                    dest=self.u[s,neg(kp)]
                    bmat=dest.conj().T @ self.layer.z(s,neg(k),qb,b)
                    out.append(('z',(s,k),(s,kp),q,-c*(s+1)/s*bmat))
                if q!=ZERO and (s+1,kp) in active:
                    dest=self.u[s+1,neg(kp)]
                    bmat=dest.conj().T @ (self.layer.plus(s,neg(k),qb) @ b)
                    out.append(('+',(s,k),(s+1,kp),q,-.5*c*math.sqrt((2*s+3)/(2*s+1))*bmat))
        return out
