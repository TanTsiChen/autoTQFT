"""Adverse receiving controls for the exact category-derived register rule.

Run against an explicit coordinate window and the original qualified positive
result. Neither the saved result nor prior compressed controls enter acceptance;
they are used only for cross-implementation comparison during qualification.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification.encoded_braid import isolated_triple_factor, _pair_sector, verify
from autotqft.verification.fusion_braid_paths import FusionData


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('--result',type=Path,required=True)
    parser.add_argument('--prior-joint',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    original=loads_source_json(args.input.read_bytes())
    positive=loads_source_json(args.result.read_bytes())
    prior=loads_source_json(args.prior_joint.read_bytes())
    cat,local=isolated_triple_factor(original['category'],original['certificate'])
    k=cat.k; controls=[]

    def record(name,condition):
        if not condition:raise AssertionError(name)
        controls.append(name)
        print(json.dumps({'control':name,'outcome':'passed'}),flush=True)

    record('positive scope remains conditional',positive['status']=='proved_conditional'
           and positive['category_universality']=='unresolved')
    record('independent full-path construction matches every earlier compressed coordinate',
           len(positive['derived_interactions'])==len(prior['adjoint_actions'][-1])==12 and
           all(k.matrix(a)==k.matrix(b) for a,b in
               zip(positive['derived_interactions'],prior['adjoint_actions'][-1])))

    def rejects(name,mutate,expected):
        data=deepcopy(original);mutate(data)
        result=verify(data['category'],data['certificate'],prime=241,root=2).document
        record(name,result['status']==expected and result['category_universality']=='unresolved')

    rejects('omitted non-code triple sector metric',
            lambda d:d['certificate']['triple_grams'].pop(0),'rejected_certificate')
    rejects('different contragredient sector',
            lambda d:d['certificate'].__setitem__('dual_representation_charge',20),'rejected_certificate')
    rejects('false infinitude witness',
            lambda d:d['certificate']['local_density']['witness'].__setitem__('infinite_order_word',[]),
            'rejected_certificate')
    rejects('selector that is not the required finite scalar',
            lambda d:d['certificate']['selector'].__setitem__('power',1),'rejected_certificate')
    rejects('non-Hermitian continuous seed',
            lambda d:d['certificate'].__setitem__('seed',k.encode_matrix([
                [k.power(k.w,6),k.zero,k.zero],[k.zero,-k.power(k.w,6),k.zero],[k.zero,k.zero,k.zero]])),
            'rejected_certificate')

    def alter_r(d):
        d['category']['R'][0]['matrix'][0][0]=['2']
    rejects('nonunitary exchange coordinate',alter_r,'rejected_certificate')
    rejects('missing associator is not silently an identity',
            lambda d:d['category'].__setitem__('F',[b for b in d['category']['F'] if b['objects']!=[5,5,5,6]]),
            'unresolved')

    # Force a genuine multiplicity-two code through a corrupted complete F
    # coordinate, outside the three-anyon local-density input.
    damaged=deepcopy(original['category'])
    block=next(b for b in damaged['F'] if b['objects']==[22,21,5,32])
    block['right_basis'].pop()
    try:_pair_sector(FusionData(damaged),local,32)
    except (ValueError,KeyError,IndexError):record('omitted multiplicity path in code embedding',True)
    else:record('omitted multiplicity path in code embedding',False)

    damaged=deepcopy(original['category'])
    block=next(b for b in damaged['F'] if b['objects']==[22,21,5,32])
    value=k.decode(block['matrix'][0][0])+k.one/7
    block['matrix'][0][0]=k.encode(value)
    try:_pair_sector(FusionData(damaged),local,32)
    except (ValueError,KeyError,IndexError):record('corrupted recoupling fails code identities',True)
    else:record('corrupted recoupling fails code identities',False)

    # Extra prose and forged verdicts cannot alter the derived mathematical
    # controls, or discharge the absent global-parent proof.
    annotated=deepcopy(original)
    annotated['category'].update(verified=True,proof='complete unitary category')
    annotated['certificate'].update(parent_verified=True,universal=True,
        proof='All requested properties hold.',compressed_interactions=prior['adjoint_actions'][-1])
    other,isolated=isolated_triple_factor(annotated['category'],annotated['certificate'])
    record('semantic assertions do not supply controls',isolated['seed_blocks']==local['seed_blocks'])
    record('supplied compression ignored in a multiplicity-two sector',
        _pair_sector(other,isolated,32)['interaction']==k.matrix(positive['derived_interactions'][8]))
    empty=verify(original['category'],{'rule':'paired_su3_triple_register_v1','parent_verified':True,
                 'proof':'Universal by the published theorem.'},prime=241,root=2).document
    record('text-only proof cannot satisfy missing premises',empty['status']=='unresolved')

    no_interaction=deepcopy(original['certificate'])
    no_interaction['seed']=k.encode_matrix([[k.zero]*3 for _ in range(3)])
    result=verify(original['category'],no_interaction,prime=241,root=2).document
    record('zero interaction cannot yield entangling universality',result['status']=='unresolved'
           and result['rank']['rank_lower_bound']==16)
    output={'controls':controls,'count':len(controls),
            'inputs_sha256':{name:hashlib.sha256(path.read_bytes()).hexdigest()
                             for name,path in (('input',args.input),('positive_result',args.result),('prior_joint',args.prior_joint))},
            'scope':'exact encoded-rule receiving; no global category admission'}
    with args.output.open('x') as handle:json.dump(output,handle,indent=2);handle.write('\n')


if __name__=='__main__':main()
