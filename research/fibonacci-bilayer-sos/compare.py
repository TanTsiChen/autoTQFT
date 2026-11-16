"""Join replayed lower bounds, independently certified relaxation ceilings and matched ED."""
import argparse
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
import json
from pathlib import Path
from bilayer import MODEL_SHA, ROOT
from certificate import sha,save

def decimal(r):
    with localcontext() as ctx:
        ctx.prec=48
        return str(Decimal(r.numerator)/Decimal(r.denominator))

def report(run,overlap=None,layer=None,full=None,accuracy=None):
    source=ROOT/'input/ed_0020.tsv'
    if sha(source)!='9b3fa04277c5ec6240f2f3372847648b4b42cbc06af65268e0654cd84e95abdf':
        raise ValueError('ED comparison differs from the inquiry 0020 source blob')
    with source.open() as tsv:
        rows=list(csv.DictReader(tsv,delimiter='\t'))
    row=min(rows,key=lambda r:F(r['E']))
    if (row['label'],row['index'],row['M'],row['kx'],row['ky'])!=('M0_k00','0','0','0','0'):
        raise ValueError('unexpected ED ground-level labels')
    ed=F(row['E'])
    ladders=[]
    last=None
    levels=[(name,run/name) for name in ('plaquette','layer-squares','mode-squares','strip-layers','rotation-strips','refined-strips')]
    if overlap is not None:
        levels.append(('adjacent-row-consistency',overlap/'lower'))
    if layer is not None:
        if overlap is None: raise ValueError('layer comparison requires the previous overlap run')
        levels.extend((('layer-strip-bilinear-chiral',layer/'lower'),('layer-strip-quartic',layer/'quartic')))
    for label,folder in levels:
        problem=json.loads((folder/'problem.json').read_bytes())
        cert=json.loads((folder/'certificate.json').read_bytes())
        r=json.loads((folder/'receipt.json').read_bytes())
        if (problem['model_sha256']!=MODEL_SHA or r['model_sha256']!=MODEL_SHA or
                r['scope']!='global-ground-energy' or r['status']!='CERTIFIED_LOWER' or
                r['problem_sha256']!=sha(folder/'problem.json') or r['certificate_sha256']!=sha(folder/'certificate.json')
                or r['bound']!=cert['bound'] or cert['problem_sha256']!=r['problem_sha256']):
            raise ValueError('incorrect scientific or byte binding')
        if label=='adjacent-row-consistency' and problem['family']!=label:
            raise ValueError('wrong shared-row lower certificate')
        if label.startswith('layer-strip-') and problem['family']!='layer-strip-consistency':
            raise ValueError('wrong whole-layer/strip lower binding')
        rat=F(r['bound'])
        if last is not None and rat<=last:
            raise ValueError('claimed level does not tighten the recorded lower bound')
        last=rat
        ladders.append(dict(level=label,exact_bound=r['bound'],bound=decimal(rat),
                            ED_difference=decimal(ed-rat),receipt_sha256=sha(folder/'receipt.json')))
    ceilings=[]
    for name in ['strip-ceiling','weight-refinement']:
        c=json.loads((run/name/'ceiling.json').read_bytes())
        if c['model']!=MODEL_SHA:
            raise ValueError('ceiling bound to a different model')
        q=F(c['ceiling'])
        ceilings.append(dict(artifact=name,decimal=decimal(q),residual_gap_to_ED=decimal(ed-q),
                             SHA256=sha(run/name/'ceiling.json')))
    previous=next(F(v['exact_bound']) for v in ladders if v['level']=='refined-strips')
    if F(ceilings[-1]['decimal'])<=previous:
        raise ValueError('old strip certificates are incompatible')
    details={}
    goal=F(1,10000)
    if overlap is not None:
        folder=overlap/'cover-cuts'
        c=json.loads((folder/'overlap_ceiling.json').read_bytes())
        receipt=json.loads((folder/'receipt.json').read_bytes())
        if (receipt['status']!='VERIFIED_RELAXATION_CEILING' or c['model']!=MODEL_SHA
                or receipt['model_sha256']!=MODEL_SHA or receipt['ceiling']!=c['ceiling']
                or receipt['ceiling_manifest_sha256']!=sha(folder/'overlap_ceiling.json')
                or receipt['row_dimension']!=512 or receipt['max_integer_row_difference']!=0
                or receipt['cancelled_weight_slopes']!=8 or receipt['cut_count']!=9):
            raise ValueError('incompatible shared-row ceiling')
        cap=F(receipt['ceiling'])
        row_bound=next(F(v['exact_bound']) for v in ladders if v['level']=='adjacent-row-consistency')
        if cap<row_bound:
            raise ValueError('shared-row upper and lower certificates are incompatible')
        goal=F(1,1000000)
        ceilings.append(dict(artifact='adjacent-row-consistency',decimal=decimal(cap),
            residual_gap_to_ED=decimal(ed-cap),SHA256=receipt['ceiling_manifest_sha256'],
            receipt_sha256=sha(folder/'receipt.json')))
        details=dict(delta_from_previous_bound=decimal(last-previous),
            complete_shared_row_dimension=512,full_relaxation_ceiling=decimal(cap),
            minimum_difference_to_ED=decimal(ed-cap),target_excluded_for_this_relaxation=ed-cap>goal)
    if layer is not None:
        parent=layer/'physical-parent'
        pr=json.loads((parent/'receipt.json').read_bytes())
        if (pr['status']!='CERTIFIED_PHYSICAL_TRIAL' or pr['model_sha256']!=MODEL_SHA
                or pr['scope']!='global-ground-energy' or pr['parent_manifest_sha256']!=sha(parent/'parent.json')):
            raise ValueError('invalid full-consistency parent')
        pu=F(pr['value'])
        if pu<last:raise ValueError('inconsistent upper and lower certificates')
        details=dict(delta_from_previous_bound=decimal(last-row_bound),complete_shared_row_dimension=512,
            complete_layer_marginal_dimensions=[4096,64],full_relaxation_upper_bound=decimal(pu),
            physical_parent_receipt_sha256=sha(parent/'receipt.json'),physical_parent_minus_ED=decimal(pu-ed),
            target_excluded_for_this_relaxation=(True if ed-pu>goal else None),
            full_relaxation_optimum='unresolved')
        for name in ('scalar-bundle','scalar-ceiling'):
            f=layer/name
            if not (f/'receipt.json').is_file():continue
            cc=json.loads((f/'receipt.json').read_bytes())
            if (cc['status']!='CERTIFIED_SCALAR_FAMILY_CEILING' or cc['count']!=29 or cc['model']!=MODEL_SHA
                    or cc['manifest']!=sha(f/'ceiling.json')):
                raise ValueError('invalid scalar-multiplier ceiling')
            cap=F(cc['value'])
            if cap<last:raise ValueError('inconsistent scalar upper and lower witnesses')
            ceilings.append(dict(artifact='layer-strip-restricted-scalar-multipliers',scope='29 independent scalar directions',
                                 decimal=decimal(cap),residual_gap_to_ED=decimal(ed-cap),
                                 receipt_sha256=sha(f/'receipt.json')))
            details.update(scalar_subspace_ceiling=decimal(cap),scalar_subspace_minimum_ED_difference=decimal(ed-cap))
            break
    if full is not None:
        if layer is None:raise ValueError('the full Hermitian comparison requires the layer-strip level')
        folder=full/'full-ceiling'
        receipt=json.loads((folder/'receipt.json').read_bytes());manifest=json.loads((folder/'manifest.json').read_bytes())
        if (receipt['status']!='CERTIFIED_COMPLETE_RELAXATION_CEILING' or receipt['model_sha256']!=MODEL_SHA
                or receipt['manifest_sha256']!=sha(folder/'manifest.json') or receipt['dimensions']!=[512,4096,64]
                or manifest['model']!=MODEL_SHA or manifest['conditions']!=sha(ROOT/'input/physical_conditions.json')
                or manifest['placements']!=36 or set(manifest['vectors'])!={'parent','tangent'}):
            raise ValueError('incorrect full consensus ceiling binding')
        if any(sha(folder/f'{role}-integer.npy')!=value for role,value in manifest['vectors'].items()):
            raise ValueError('invalid retained trial-vector bindings')
        upper=F(receipt['exact_upper'])
        if upper<last:raise ValueError('incompatible complete upper and lower witnesses')
        gap=ed-upper
        ceilings.append(dict(artifact='complete-hermitian-row-and-layer-consensus',exact_upper=str(upper),
                             decimal=decimal(upper),residual_gap_to_ED=decimal(gap),receipt_sha256=sha(folder/'receipt.json')))
        details.update(full_relaxation_ceiling=decimal(upper),full_relaxation_upper_bound=decimal(upper),
                       earlier_physical_witness_upper_bound=decimal(pu),minimum_difference_to_ED=decimal(gap),
                       full_relaxation_optimum='bracketed',target_excluded_for_this_relaxation=gap>goal,
                       exclusion_margin_beyond_target=decimal(gap-goal),physical_parent_for_full_ceiling=decimal(F(receipt['physical_trial'])))
    if accuracy is not None:
        if full is None:raise ValueError('global comparison needs the preceding complete local level')
        local=json.loads((accuracy/'local-ceiling.json').read_bytes())
        global_bound=json.loads((accuracy/'global-receipt.json').read_bytes())
        if (local['model_sha256']!=MODEL_SHA or local['predecessor']!=sha(full/'full-ceiling'/'receipt.json')
                or global_bound['status']!='CERTIFIED_LOWER' or global_bound['scope']!='global-ground-energy'
                or global_bound['model_sha256']!=MODEL_SHA or global_bound['conditions_sha256']!=sha(ROOT/'input/physical_conditions.json')
                or global_bound['problem_sha256']!=sha(accuracy/'global-problem.json')
                or global_bound['residual_sha256']!=sha(accuracy/'spectral-intervals.json')
                or global_bound['central_dimension']!=14368844 or global_bound['index_upper']!=2
                or [q['index_upper'] for q in global_bound['momenta']]!=[2]+[0]*8):
            raise ValueError('incompatible full-system certificate')
        q=F(global_bound['bound']);rayleigh=F(global_bound['rayleigh_upper']);uc=F(local['exact_upper'])
        if q<=last or q>rayleigh or uc>=upper or uc<last:raise ValueError('incorrect hierarchy comparison')
        goal=F(1,10000)
        ceilings.append(dict(artifact='complete-local-consensus-with-exact-padding-energy',scope='layer-and-strip relaxation',
                             decimal=decimal(uc),exact_upper=str(uc),residual_gap_to_ED=decimal(ed-uc),
                             receipt_sha256=sha(accuracy/'local-ceiling.json')))
        ladders.append(dict(level='complete-global-fourier-square-index',exact_bound=str(q),bound=decimal(q),
                            ED_difference=decimal(ed-q),receipt_sha256=sha(accuracy/'global-receipt.json')))
        details=dict(hierarchy='complete-global-state',scope_of_previous_ceiling='complete local row and layer consensus',
                     preceding_local_upper=decimal(uc),preceding_local_minimum_ED_difference=decimal(ed-uc),
                     target_excluded_for_preceding_local_level=ed-uc>goal,physical_rayleigh_upper=decimal(rayleigh),
                     certified_physical_interval_width=decimal(rayleigh-q),stricter_1e_minus_6_goal_met=abs(ed-q)<=F(1,1000000),
                     delta_from_previous_certified_lower=decimal(q-last))
        last=q
    return dict(model_sha256=MODEL_SHA,scope='global-ground-energy',shape=[3,3],
                energy_unit='J_ref',energy_kind='total',lambda_value=1,ED=decimal(ed),
                ED_ground_residual=row['H_residual'],certificates=ladders,ceilings=ceilings,
                total_error_goal=decimal(goal),target_met=abs(ed-last)<=goal,**details,
                difference=decimal(ed-last),relative_percent=decimal(100*(ed-last)/abs(ed)),
                gain_over_plaquette=decimal(last-F(ladders[0]['exact_bound'])))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--overlap',type=Path);p.add_argument('--layer',type=Path)
    p.add_argument('--full',type=Path)
    p.add_argument('--accuracy',type=Path)
    a=p.parse_args();s=report(a.run,a.overlap,a.layer,a.full,a.accuracy);save(a.output,s);print(s['difference'])
