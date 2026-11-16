"""Certified centered quadratic form using sector weights and a posteriori binary64 errors."""
import math
import numpy as np

from singlet_coordinates import ZERO, add, neg, coefficients
from singlet_residual_certificate import dot, norm

U=2.**-53


def gamma(n):
    t=8*n*U
    return t/(1.-t)


def upper_norm(x):
    return norm(x)*(1.+2e-12)+1e-290


def matrix_cap(a):
    """An upper bound on the absolute operator norm, for a sparse or dense matrix."""
    if not a.shape[0] or not a.shape[1]:return 0.
    ab=abs(a)
    rows=float(np.max(np.asarray(ab.sum(axis=1))))
    cols=float(np.max(np.asarray(ab.sum(axis=0))))
    return math.sqrt(rows*cols)*(1+2e-12)+1e-290


def sparse_cap(h):
    a=matrix_cap(h)
    n=max(np.diff(h.indptr),default=0)
    return a,gamma(n)*a


def frame_errors(b):
    out={}
    for (s,k),v in b.u.items():
        n,m=v.shape
        if not m:continue
        if n>80 or m>26:raise ValueError('unexpected B dimensions')
        vnorm=upper_norm(v)
        gram=v.conj().T @ v
        eg=(upper_norm(gram-np.eye(m))+gamma(n)*vnorm**2+5*U*(vnorm**2+math.sqrt(m)))
        leak=0.
        if s<6:
            p=b.layer.plus(s,k,ZERO)
            # Assembly and coalescing of up to twelve site symbols, then a
            # twelve-term sparse dot. The unnormalized site-space cap is 3.5.
            leak=math.sqrt(12./(2*s+2))*(upper_norm(p @ v)+(128*U+gamma(12))*3.5*vnorm)
        out[s,k]=leak+2*(eg+leak*leak)+5*U
        if out[s,k]>1e-6:raise ValueError('B polar frame')
    return out


def b_compression(b,src,dst,q,kind,frame_dist):
    s,k=src;t,kp=dst
    v=b.u[s,neg(k)];w=b.u[t,neg(kp)]
    if kind=='z':
        work=b.layer.z(s,neg(k),neg(q),v)
        absop=1.74
        op_error=(128*U+gamma(12))*absop
        multiplier=-(s+1)/s
    else:
        op=b.layer.plus(s,neg(k),neg(q))
        work=op @ v;absop=3.5
        op_error=(128*U+gamma(12))*absop
        multiplier=-.5*math.sqrt((2*s+3)/(2*s+1))
    prod=w.conj().T @ work
    c=coefficients()[q]*multiplier
    bm=c*prod
    nw=upper_norm(w);nv=upper_norm(v);nwork=upper_norm(work)
    source_error=frame_dist[s,neg(k)]
    dest_error=frame_dist[t,neg(kp)]
    # True polar frames are isometries. Intermediate matrix roundoff uses
    # Frobenius absolute operands. Only the source operator is sparse.
    err=absop*(dest_error+source_error+dest_error*source_error)
    err+=(1+dest_error)*op_error*nv+gamma(w.shape[0])*nw*nwork
    berr=abs(c)*(err+12*U*(upper_norm(prod)+err))
    return bm,berr


def precise_mean(la,b,xx,z):
    bd=frame_errors(b);qcs=coefficients()
    nx={a:upper_norm(x) for a,x in xx.items()}
    vals=[];errs=[];abs_bare=[];a_leak2=[];details={}
    for (s,k),x in xx.items():
        h=la.h(s,k); hcap,hround=sparse_cap(h)
        if hcap>350 or la.h_error>1e-9:raise ValueError('A matrix cap')
        h_assembly=la.h_error
        hb=b.layer.h(s,neg(k)).toarray()
        bhcap=matrix_cap(hb); v=b.u[s,neg(k)]
        nv=upper_norm(v);rho=bd[s,neg(k)]
        hv=hb @ v
        bm=v.conj().T @ hv
        # Keep induced operator norms for the middle factor, including its
        # measured assembly error. Frobenius factors bound entrywise products.
        hb_error=bhcap*(2*rho+rho*rho)
        hb_error+=(1+rho)*(b.layer.h_error*nv+gamma(len(hb))*bhcap*nv)
        hb_error+=gamma(len(hb))*nv*upper_norm(hv)
        xnorm=nx[s,k]
        centered=h @ x+x @ bm.T-z*x
        contribution=dot(x,centered).real
        vals.append(contribution)
        arithmetic=(hround+h_assembly+hb_error+gamma(bm.shape[0])*matrix_cap(bm)
                    +12*U*(hcap+matrix_cap(bm)+abs(z)))*xnorm
        err=xnorm*arithmetic+2e-12*xnorm*upper_norm(centered)
        errs.append(err);abs_bare.append(err)
        p=la.plus(s,k,ZERO)
        le=math.sqrt(12./(2*s+2))*(upper_norm(p @ x)+(128*U+gamma(12))*7*xnorm)
        a_leak2.append(le*le)
    details['bare_error']=math.fsum(abs_bare)
    bterms=[]
    for (s,k),x in xx.items():
        a=(s,k)
        for q in qcs:
            kp=add(k,q)
            for tt,kind in ((s,'z'),(s+1,'up')):
                d=(tt,kp)
                if d not in xx or (kind=='z' and (not s or a>d)) or (kind=='up' and q==ZERO):continue
                y=xx[d]
                bm,be=b_compression(b,a,d,q,kind,bd)
                if kind=='z':
                    work=la.z(s,k,q,x);acap=5.2
                else:
                    work=la.plus(s,k,q) @ x;acap=7.
                action=work @ bm.T
                multiplicity=1 if d==a else 2
                vals.append(multiplicity*dot(y,action).real)
                op_error=(128*U+gamma(12))*acap
                bcap=matrix_cap(bm)
                # ||exact B map|| <= ||stored B||+be.
                er=(op_error*(bcap+be)+acap*be)*nx[a]
                er+=gamma(bm.shape[1])*bcap*upper_norm(work)
                er=nx[d]*er+2e-12*nx[d]*upper_norm(action)
                bterms.append(multiplicity*er)
    errs.extend(bterms)
    da=math.sqrt(math.fsum(a_leak2))*(1+1e-12)+1e-19
    raw_error=math.fsum(errs)*(1+1e-10)+2e-14
    details.update(exchange_error=math.fsum(bterms),A_distance=da,B_distance=max(bd.values()),
                   A_assembly=la.h_error,B_assembly=b.layer.h_error,
                   computed=math.fsum(vals),raw_mean_error=raw_error)
    return details
