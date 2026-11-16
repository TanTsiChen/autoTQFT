"""Sharper complete-relaxation ceiling using the exact energy of its PSD padding."""
import argparse
import json
import time
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from bilayer import MODEL_SHA,ROOT
from tangent_certificate import Space,digest

def verify_energy_ceiling(source, output):
    start=time.monotonic()
    q=json.loads((source/'receipt.json').read_text())
    m=json.loads((source/'manifest.json').read_text())
    if (q['model_sha256']!=MODEL_SHA or q['status']!='CERTIFIED_COMPLETE_RELAXATION_CEILING'
            or q['manifest_sha256']!=digest(source/'manifest.json') or m['conditions']!=digest(ROOT/'input/physical_conditions.json')
            or q['dimensions']!=[512,4096,64]):raise ValueError('wrong predecessor model or relaxation')
    s=Space()
    def read(name):
        path=source/f'{name}-integer.npy'
        if m['vectors'][name]!=digest(path):raise ValueError('vector binding')
        v=np.load(path,allow_pickle=False)
        if v.dtype!=np.int32 or v.shape!=(s.size,2) or np.max(abs(v.astype(np.int64)))>=2**30:raise ValueError('invalid integer vector')
        return v
    w=read('tangent');v=read('parent')
    nw,iw=s.inner(w,w);nv,iv=s.inner(v,v);ratio=F(nw,nv)
    if iw or iv or ratio!=F(q['tangent_norm_ratio']):raise ValueError('inconsistent physical vector norm')
    # Every physical term has integral action row norm at most the sum of
    # its absolute ladder/diagonal components in the divided-power basis.
    from math import lcm
    den=lcm(1,*(4*z.denominator for z in s.hcross.values()),*(k[1].scale for k in s.layers))
    rows=sum(max(int(np.max(np.asarray((abs(a.kr)+abs(a.ki)).sum(axis=1))))*(den//a.scale) for a in k.values()) for k in s.layers)
    rows+=sum(abs(int(den*z/4))*19 for z in s.hcross.values())
    if rows*int(abs(w).max())>=2**61:raise ValueError('physical action overflows int64')
    h,den=s.action(w,s.hcross,True);eh,ih=s.inner(w,h)
    if ih:raise ValueError('non-Hermitian energy')
    ew=F(eh,den*nw);ec=F(q['physical_trial']);cap=F(q['physical_hamiltonian_norm_upper'])
    a=F(q['oriented_transition']);ax=abs(F(q['axial_transition']));fix=F(q['signed_repair_trace_norm_upper'])
    # Exact stabilizer averaging costs six units of trace on both linear
    # and quadratic domination (one global copy per distinct support).
    def value(t):
        p=6*t*t*ratio;z=6*t*fix
        return (ec+(-9*a+45*ax)*t+ew*p+cap*z)/(1+p+z)
    init=(9*a-45*ax-6*fix*(cap-ec))/(12*ratio*(ew-ec))
    if not 0<init<1:raise ValueError('unexpected tangent line search')
    step=F(round(init*2**32),2**32);u=value(step)
    result=dict(schema='complete-tangent-energy-ceiling-v1',status=q['status'],
                model_sha256=MODEL_SHA,predecessor=digest(source/'receipt.json'),manifest=digest(source/'manifest.json'),
                tangent_energy=str(ew),step=str(step),exact_upper=str(u),upper_display=float(u),
                quadratic_padding=str(6*step**2*ratio),linear_padding=str(6*step*fix))
    f=output/'local-ceiling.json'
    if f.exists() and json.loads(f.read_text())!=result:raise ValueError('ceiling replay differs')
    if not f.exists():f.write_text(json.dumps(result,indent=2)+'\n')
    print('padding energy',float(ew),'step',float(step),'ceiling',float(u),'seconds',time.monotonic()-start,flush=True)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();verify_energy_ceiling(a.source,a.output)
