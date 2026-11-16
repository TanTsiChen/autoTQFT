"""Outward 3x4 total-energy endpoints from a centered mean and a separate norm certificate."""
import argparse
from fractions import Fraction as F
import json
import math
from pathlib import Path
import time

import numpy as np
from certificate import save,sha
from singlet_coordinates import Layer,SmallLayer
from singlet_ritz import read_trial
from singlet_precision import precise_mean
from singlet_residual_certificate import CAP,checked_inputs,norm,outward,raw_action


def endpoints(prior,other,beta,z,nlo,nhi,centered,err,r):
    if not nlo>0 or nhi<nlo or r<0 or err<0:raise ValueError('invalid input interval')
    fl=outward(centered-err,False,15)
    fu=outward(centered+err,True,15)
    mu_lo=z+min(fl/nlo,fl/nhi)
    mu_hi=z+max(fu/nlo,fu/nhi)
    if not mu_lo<=mu_hi<min(other,beta):raise ValueError('unresolved ground sector')
    var=r*r/nlo
    lower=prior; steps=[]
    for _ in range(6):
        gap=lower+beta-2*mu_hi
        if gap<=0:raise ValueError('insufficient complement')
        lower=max(lower,F(math.floor((mu_lo-var/gap)*10**13),10**13))
        steps.append(str(lower))
    lower=min(lower,other)
    upper=F(math.ceil(mu_hi*10**13),10**13)
    if upper<lower:raise ValueError('inconsistent physical enclosure')
    return lower,upper,var,steps


def verify(folder,index,global_lower,previous):
    idx,base,other=checked_inputs(folder,index,global_lower)
    previous_cert=json.loads(previous.read_bytes())
    if (previous_cert['index']!=sha(index) or previous_cert['previous']!=sha(global_lower)
        or any(previous_cert[k]!=base[k] for k in ('model','conditions','units','scope','shape'))
        or previous_cert['sector']!='00:0'
        or F(previous_cert['upper'])-F(previous_cert['lower'])!=F(previous_cert['width'])):
        raise ValueError('different previous physical certificate')
    z,frames,trial=read_trial(folder/'trial.npz')
    if not -49.<z<-46.:raise ValueError('center or model outside arithmetic envelope')
    la=Layer(4); b=SmallLayer(Layer(2),frames)
    xx={a:np.ascontiguousarray(u @ c) for a,(u,c) in trial.items()}
    del trial
    if any(not np.all(np.isfinite(x)) for x in xx.values()):raise ValueError('nonfinite trial')
    xm=math.sqrt(math.fsum(norm(x)**2 for x in xx.values()))
    if not .99<xm<1.01:raise ValueError('invalid trial scale')
    start=time.monotonic()
    mean=precise_mean(la,b,xx,z)
    print('weighted quadratic form',mean, 'elapsed',round(time.monotonic()-start),flush=True)
    obs=raw_action(la,b,xx,z)
    da,db=mean['A_distance'],mean['B_distance']
    xn=xm*(1+1e-11)
    if max(da,db)>1e-7:raise ValueError('physical frame leakage')
    # Use the independently bounded coarse action for the variance. Its
    # norm, and not the global Hamiltonian norm, controls the linear error
    # of projecting the centered Rayleigh numerator onto exact A spin.
    raw_error=(1e-6+CAP*db)*xn+1e-11
    raw_norm=obs['raw_norm']*(1+3e-12)+raw_error
    err_mean=mean['raw_mean_error']+2*da*raw_norm+CAP*da*da+1e-15
    err_res=raw_error+CAP*da+2e-10*(1+obs['range_witness_norm']+obs['raw_norm'])
    if (abs(obs['linear_imag'])>raw_error*xn+1e-11
        or abs(mean['computed']-obs['linear_real'])>raw_error*xn+err_mean
        or not math.isfinite(err_mean+err_res)):
        raise ValueError('inconsistent centered actions')
    nlo=outward(xm*xm*(1-3e-11)-da*da,False,15)
    nhi=outward(xm*xm*(1+3e-11),True,15)
    r=outward(obs['projected_residual']*(1+1e-10)+err_res,True,15)
    beta=F(idx['at_most_one_below'])
    lower,upper,var,steps=endpoints(F(previous_cert['lower']),other,beta,F.from_float(z),
                                    nlo,nhi,mean['computed'],err_mean,r)
    target=F(1,10**8)
    return dict(scope=base['scope'],shape=base['shape'],units=idx['units'],sector='00:0',
                model=idx['model'],conditions=idx['conditions'],index=sha(index),previous=sha(previous),
                sector_certificate=sha(global_lower),trial=sha(folder/'trial.npz'),
                lower=str(lower),upper=str(upper),width=str(upper-lower),target=str(target),
                target_met=(upper-lower<=target),second_lower=str(beta),outside_sector_lower=str(other),
                variance_upper=str(var),square_steps=steps,
                arithmetic=dict(mean=mean,center=z,mean_error=err_mean,residual_error=err_res,
                                norm_lower=str(nlo),norm_upper=str(nhi),numerator_residual_upper=str(r),**obs))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('folder','index','global_lower','previous','output'):p.add_argument(key,type=Path)
    a=p.parse_args()
    result=verify(a.folder,a.index,a.global_lower,a.previous)
    save(a.output,result)
    print('global physical interval',float(F(result['lower'])),float(F(result['upper'])),
          'width',float(F(result['width'])),'passes',result['target_met'],flush=True)
