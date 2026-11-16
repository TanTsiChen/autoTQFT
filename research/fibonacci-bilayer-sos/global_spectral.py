"""Replay the complete-system SOS lower certificate, including spectral index."""
import argparse,json,time
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from bilayer import MODEL_SHA,ROOT,physical,matrix
from tangent_certificate import digest
from fourier import split
from layer_product import WEIGHTS
from fourier_band import Band
from index_coercivity import ordered_layout,assemble,sub
from band_audit import audit
from validate_operations import reference_and_transfer_errors,schur_error
from spectral_residual import verify as verify_residual

def certificate(folder,problem):
    sides=json.loads((folder/'band-audit.json').read_bytes())
    if sides['model']!=MODEL_SHA or list(map(F,sides['weights']))!=list(WEIGHTS):raise ValueError('wrong reference')
    _,c0=split(WEIGHTS)
    frame=[Band(j,folder/'full-band') for j in (0,1)]
    for side,result in zip(frame,sides['sides']):
        if side.l!=result['side']:raise ValueError('wrong layer')
        for key in result['blocks']:
            if key['file']!=digest(folder/'full-band'/f'{side.prefix}-{key["m"]}-{key["k"]}.npz'):
                raise ValueError('incorrect reference frame binding')
    total=index=0;outputs=[]
    z=F(problem['index_level']);cut=F(problem['cut'])
    for k in range(9):
        file=folder/'index-certificate'/f'weighted-K{k}.npz'
        M=np.load(file);layout,n=ordered_layout(frame,k,float(cut))
        if int(M['maximum_transfer_row'])>180:raise ValueError('sparse row budget violated')
        if not all(np.all(np.isfinite(M[name])) for name in ('H','G','E')):raise ValueError('nonfinite moments')
        # z and cut below are interpreted as their binary64 values; rounded
        # reference eigenvalues are dyadic. No tolerance is used for membership.
        if float(M['cut'])!=float(cut) or F.from_float(float(M['level']))!=z:
            raise ValueError('different index thresholds')
        if not np.array_equal(M['E'],np.concatenate([s[5] for s in layout])):raise ValueError('incomplete low product space')
        dim=sum(len(frame[0].E[m,j])*len(frame[1].E[-m,sub(k,j)]) for m in range(-9,10,2) for j in range(9))
        if int(M['physical_dimension'])!=dim:raise ValueError('sector dimension mismatch')
        total+=dim
        op_err,d0,source=reference_and_transfer_errors(frame,sides,layout,k,sub)
        eig,error,details=schur_error(M,op_err,d0,float(z))
        count=int(sum(x<=error for x in eig))
        if count>=len(eig):raise ValueError('insufficient separated positive eigenvalues')
        index+=count
        outputs.append(dict(k=k,dimension=dim,finite_update=n,index_upper=count,positive_margin=float(eig[count]-error),
                        operator_error=error,first_four=list(map(float,eig)),assembly=source,schur=details,moments_sha256=digest(file)))
        print('verified momentum',k,'full dimension',dim,'index upper',count,'safe positive margin',eig[count]-error,flush=True)
    expected=sum(len(matrix((4,)*9,{},m).states)*len(matrix((2,)*9,{},-m).states) for m in range(-9,10,2))
    if total!=expected or total!=14368844:raise ValueError('incomplete global central representation')
    intervals=json.loads((folder/'spectral-intervals.json').read_text())
    if intervals['model']!=MODEL_SHA or intervals['conditions']!=digest(ROOT/'input/physical_conditions.json'):raise ValueError('incorrect residual scope')
    trials=intervals['trials'];ranges=[]
    for i,tr in enumerate(trials):
        if digest(folder/f'trial-{i}.npy')!=tr['ket']:raise ValueError('integer residual ket mismatch')
        e=F(tr['energy']);var=F(tr['variance']);err=F(tr['residual_upper']);lo,hi=map(F,tr['interval'])
        if var<0 or err<0 or err**2<var or lo!=e-err or hi!=e+err:raise ValueError('incorrect spectral inclusion')
        ranges.append((lo,hi))
    ranges.sort()
    if len(ranges)!=2 or index!=2 or any(hi>=z for lo,hi in ranges) or ranges[0][1]>=ranges[1][0]:
        raise ValueError('inclusion intervals do not exhaust the validated index')
    energy=F(trials[0]['energy']);variance=F(trials[0]['variance'])
    if tuple(map(F,trials[0]['interval']))!=ranges[0] or energy>=ranges[1][0]:
        raise ValueError('ground trial is not isolated below the second interval')
    # Spectral inclusion and the certified count give beta <= lambda_2.
    # Temple's inequality follows from positivity of
    # (H-lambda_1)(H-beta) on the complete central-weight space.
    beta=ranges[1][0]
    lower=max(ranges[0][0],energy-variance/(beta-energy))
    units=(lower.numerator*10**12)//lower.denominator
    published=F(units,10**12)-F(1,10**12)
    if not published<lower:raise ValueError('invalid outward lower rounding')
    return dict(schema='complete-fourier-index-sos-v1',status='CERTIFIED_LOWER',scope='global-ground-energy',
            model_sha256=MODEL_SHA,conditions_sha256=digest(ROOT/'input/physical_conditions.json'),
            problem_sha256=digest(folder/'global-problem.json'),energy_kind='total',units='J_ref',
            full_dimension=8**9,central_dimension=total,momenta=outputs,index_level=str(z),index_upper=index,
            residual_intervals=[[str(lo),str(hi)] for lo,hi in ranges],lower_before_decimal_rounding=str(lower),
            temple_separation=str(beta-energy),bound=str(published),decimal=f'{float(published):.12f}',rayleigh_upper=trials[0]['energy'],
            band_audit_sha256=digest(folder/'band-audit.json'),residual_sha256=digest(folder/'spectral-intervals.json'))

def verify_energy_lower_bound(folder,rebuild=False):
    begin=time.monotonic();problem=json.loads((folder/'global-problem.json').read_text())
    if (problem['model']!=MODEL_SHA or problem['conditions']!=digest(ROOT/'input/physical_conditions.json')
        or problem['shape']!=[3,3] or problem['family']!='complete-fourier-square-index'
        or list(map(F,problem['mode_weights']))!=list(WEIGHTS)):raise ValueError('unsupported global problem')
    if rebuild:
        for name,d in problem['frame_files'].items():
            if not name.startswith('band-') or Path(name).name!=name or digest(folder/'full-band'/name)!=d:raise ValueError('invalid retained basis')
        sides=[audit(j,folder/'full-band') for j in (0,1)]
        (folder/'band-audit.json').write_text(json.dumps(dict(model=MODEL_SHA,weights=list(map(str,WEIGHTS)),sides=sides),indent=2)+'\n')
        bands=[Band(j,folder/'full-band') for j in (0,1)]
        for k in range(9):assemble(bands,k,float(F(problem['index_level'])),float(F(problem['cut'])),folder/'index-certificate')
        del bands
        verify_residual(folder)
    proof=certificate(folder,problem)
    out=folder/'global-receipt.json'
    if out.exists():
        retained=json.loads(out.read_bytes())
        # Roundoff on different BLAS backends can change auxiliary positive
        # margins. The integer bound and complete inertia must agree exactly.
        for key in ('model_sha256','problem_sha256','bound','residual_sha256','index_upper','central_dimension'):
            if retained[key]!=proof[key]:raise ValueError('replayed global certificate differs')
        if [u['index_upper'] for u in retained['momenta']]!=[u['index_upper'] for u in proof['momenta']]:raise ValueError('momentum counts differ')
    if rebuild or not out.exists():out.write_text(json.dumps(proof,indent=2)+'\n')
    print('CERTIFIED GLOBAL SOS',proof['bound'],proof['decimal'],'elapsed',time.monotonic()-begin,flush=True)
    return proof

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('--rebuild',action='store_true');a=p.parse_args()
    verify_energy_lower_bound(a.folder,a.rebuild)
