"""Replay the physical Rayleigh quotient and complementary-square bound with outward errors."""
import argparse
from fractions import Fraction as F
import json
import math
from pathlib import Path

import numpy as np
from bilayer import ROOT
from certificate import save, sha
from rectangular_tori import instance
from singlet_coordinates import Layer, SmallLayer, MOMENTA, ZERO, neg, add, coefficients
from singlet_ritz import read_trial, label

CAP=1000.0  # centered, unprojected highest-weight extension (see residual proof)


def dot(x,y):
    """Short complex inner products followed by correctly rounded scalar accumulation."""
    u=x.ravel();v=y.ravel();n=len(u)//1024*1024
    a=np.vecdot(u[:n].reshape(-1,1024),v[:n].reshape(-1,1024))
    a=np.append(a,np.vdot(u[n:],v[n:]))
    return complex(math.fsum(a.real),math.fsum(a.imag))


def norm(x):
    return math.sqrt(max(0.,dot(x,x).real))


def outward(x,up,places=11):
    a=F.from_float(float(x))*10**places
    return F(math.ceil(a) if up else math.floor(a),10**places)


def checked_inputs(folder,index,global_lower):
    idx=json.loads(index.read_bytes()); old=json.loads(global_lower.read_bytes())
    model=folder/'model.json'
    if (json.loads(model.read_bytes())!=instance(3) or idx['model']!=sha(model)
        or old['model']!=idx['model'] or idx['conditions']!=sha(ROOT/'input/physical_conditions.json')
        or old['conditions']!=idx['conditions'] or old['shape']!=idx['shape'] or idx['shape']!=[3,4]
        or idx['units']!=old['units'] or idx['units']!='total/J_ref'
        or idx['scope']!='physical-sector-eigenvalue-count' or idx['sector']!='00:0'
        or old['scope']!='global-ground-energy' or set(old['sectors'])!=
            {f'{x}{y}:{s}' for x,y in MOMENTA for s in range(25)}
        or idx['bindings']!=old['bindings']):
        raise ValueError('unmatched physical index, model, or full-sector bound')
    other=min(F(v) for k,v in old['sectors'].items() if k!='00:0')
    return idx,old,other


def b_error(b):
    distance=0.
    for (s,k),u in b.u.items():
        n,m=u.shape
        if n>80 or m>26 or not np.all(np.isfinite(u)):
            raise ValueError('B frame outside arithmetic envelope')
        if not m:continue
        gram=norm(u.conj().T @ u-np.eye(m))+3e-11
        leak=0. if s==6 else math.sqrt(12./(2*s+2))*(norm(b.layer.plus(s,k,ZERO) @ u)+3e-11)
        if gram>.00001 or leak>.00001:raise ValueError('B spin and normalization error')
        distance=max(distance,leak+2*(gram+leak**2)+2e-13)
        if n:
            h=b.layer.h(s,k)
            if max(np.asarray(abs(h).sum(axis=1)).ravel())>350 or max(np.asarray(abs(h).sum(axis=0)).ravel())>350:
                raise ValueError('B Hamiltonian outside the absolute matrix cap')
    return distance


def raw_action(la,b,xx,z):
    # This replay applies each local A map to the expanded X coefficient matrix;
    # it reconstructs both directions and every Fourier coefficient from scratch.
    allq=coefficients();pieces={}; data=[]; raw_norms=[]; tests=[]
    for t in range(7):
        for kp in MOMENTA:
            dest=(t,kp);frame=b.u[t,neg(kp)]
            if not frame.shape[1]:continue
            terms=[]
            for (s,k),x in xx.items():
                q=add(kp,neg(k)); c=allq.get(q,0.)
                if not c or abs(t-s)>1 or (s!=t and q==ZERO) or (s==t==0):continue
                input_b=b.u[s,neg(k)]
                if s==t:
                    ba=b.layer.z(s,neg(k),neg(q),input_b)
                    bm=frame.conj().T @ ba
                    terms.append(('z',s,k,q,-c*(s+1)/s*bm))
                elif t==s+1:
                    bm=frame.conj().T @ (b.layer.plus(s,neg(k),neg(q)) @ input_b)
                    terms.append(('up',s,k,q,-.5*c*math.sqrt((2*s+3)/(2*s+1))*bm))
                else:
                    bm=frame.conj().T @ (b.layer.plus(t,neg(kp),q).conj().T @ input_b)
                    terms.append(('down',s,k,q,-.5*c*math.sqrt((2*t+3)/(2*t+1))*bm))
            if dest in xx:
                x=xx[dest]
                ha=la.h(t,kp)
                if max(np.asarray(abs(ha).sum(axis=1)).ravel())>350 or max(np.asarray(abs(ha).sum(axis=0)).ravel())>350:
                    raise ValueError('absolute sparse row or column cap')
                y=ha @ x+x @ b.h[t,neg(kp)].T-z*x
            elif terms:
                y=np.zeros((la.dim(t,kp),frame.shape[1]),complex)
            else:
                continue
            if y.shape[0]>150000 or len(terms)>27:raise ValueError('arithmetic shape')
            for kind,s,k,q,bm in terms:
                x=xx[s,k]
                if kind=='z':v=la.z(s,k,q,x)
                elif kind=='up':v=la.plus(s,k,q) @ x
                else:v=la.plus(t,kp,neg(q)).conj().T @ x
                y+=v @ bm.T
            if dest in xx:tests.append(dot(xx[dest],y))
            raw_norms.append(norm(y)**2)
            # w is just a floating-point witness for a vector in range F_-.
            # Its accuracy as a solution does not enter the certificate.
            pp=la.plus(t,kp,ZERO)
            a=pp @ y
            rr=la.plus(t+1,kp,ZERO)
            w=(12./(2*t+2))*(a-(12./(2*(2*t+3)))*(rr.conj().T @ (rr @ a)))
            v=y-pp.conj().T @ w
            pieces[label(dest)]=norm(v)
            data.append((norm(y),norm(w),pieces[label(dest)]))
    obs=dict(linear_real=math.fsum(x.real for x in tests),linear_imag=math.fsum(x.imag for x in tests),
             raw_norm=math.sqrt(math.fsum(raw_norms)),projected_residual=math.sqrt(math.fsum(v*v for a,b,v in data)),
             range_witness_norm=math.sqrt(math.fsum(b*b for a,b,v in data)),pieces=pieces)
    return obs


def verify(folder,index,global_lower):
    idx,old,other=checked_inputs(folder,index,global_lower)
    z,frames,trial=read_trial(folder/'trial.npz')
    if not -49<z<-46 or not np.isfinite(z):raise ValueError('center outside arithmetic envelope')
    la=Layer(4); b=SmallLayer(Layer(2),frames)
    db=b_error(b)
    xx={a:np.ascontiguousarray(u @ c) for a,(u,c) in trial.items()}
    if any(not np.isfinite(x).all() for x in xx.values()):raise ValueError('nonfinite trial')
    xm=math.sqrt(math.fsum(norm(x)**2 for x in xx.values()))
    if not .99<xm<1.01:raise ValueError('trial scale')
    xn=xm*(1+1e-11)
    da=math.sqrt(math.fsum((12./(2*s+2))*(norm(la.plus(s,k,ZERO) @ x)+1e-10*norm(x))**2
                           for (s,k),x in xx.items()))+1e-12
    obs=raw_action(la,b,xx,z)
    # The direct-sum sparse/dense roundoff bound includes H_A,H_B,all 27
    # incoming terms, their accumulation and the final projection onto range.
    raw_error=(1e-6+CAP*db)*xn + 1e-11
    projection_error=2e-10*(1+obs['range_witness_norm']+obs['raw_norm'])
    inner_error=4e-12*xn*obs['raw_norm']+1e-11
    err_mean=raw_error*xn+CAP*da*(2*xn+da)+inner_error
    err_res=raw_error+CAP*da+projection_error
    if (abs(obs['linear_imag'])>err_mean or not np.isfinite(err_mean+err_res)
        or max(da,db)>1e-6):raise ValueError('uncertified centered action')
    nlo=outward(xm*xm*(1-3e-11)-da*da,False)
    nhi=outward(xm*xm*(1+3e-11),True)
    if nlo<=0:raise ValueError('zero projected trial norm')
    fl=outward(obs['linear_real']-err_mean,False);fh=outward(obs['linear_real']+err_mean,True)
    zz=F.from_float(z)
    mu_lo=zz+min(fl/nlo,fl/nhi);mu_hi=zz+max(fh/nlo,fh/nhi)
    r=outward(obs['projected_residual']*(1+1e-10)+err_res,True)
    var_cap=r*r/nlo
    beta=F(idx['at_most_one_below'])
    if mu_hi>=beta or mu_hi>=other:raise ValueError('physical ground not isolated')
    # In the plane spanned by the trial and any unit y perpendicular to it,
    # the trace is at least L+beta. Complete the scalar-vector square.
    lower=F(old['sectors']['00:0']);steps=[]
    for _ in range(5):
        gamma=lower+beta-mu_hi
        if gamma<=mu_hi:raise ValueError('insufficient complementary coercivity')
        proposed=mu_lo-var_cap/(gamma-mu_hi)
        lower=max(lower,F(math.floor(proposed*10**10),10**10))
        steps.append(str(lower))
    upper=F(math.ceil(mu_hi*10**10),10**10)
    if lower>upper:raise ValueError('reversed energy interval')
    lower=min(other,lower)
    result=dict(model=idx['model'],conditions=idx['conditions'],scope='global-ground-energy',shape=[3,4],
                units='total/J_ref',sector='00:0',lower=str(lower),upper=str(upper),width=str(upper-lower),
                target=str(F(1,10000)),target_met=(upper-lower<=F(1,10000)),second_lower=str(beta),
                outside_sector_lower=str(other),square_steps=steps,variance_cap=str(var_cap),
                index=sha(index),previous=sha(global_lower),trial=sha(folder/'trial.npz'),
                arithmetic=dict(A_projection_distance=da,B_polar_distance=db,center=z,norm_lower=str(nlo),
                                norm_upper=str(nhi),centered_mean_error=err_mean,residual_error=err_res,
                                numerator_residual_upper=str(r),raw_operator_error=raw_error,**obs))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('folder','index','global_lower','output'):p.add_argument(key,type=Path)
    a=p.parse_args();res=verify(a.folder,a.index,a.global_lower)
    save(a.output,res)
    print('global physical interval',float(F(res['lower'])),float(F(res['upper'])),
          'width',float(F(res['width'])),'target met',res['target_met'],flush=True)
