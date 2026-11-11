"""Actual rank-26 fermion/readout receiving and corrupt-witness controls.

This finite qualification exercises new predicates on original data. The
separate joined run rechecks the global category and register theorem. No
positive report is passed as a premise to either verification operation.
"""
import argparse
from copy import deepcopy
import json
import lzma
from pathlib import Path
import time

from autotqft.backends.centre_coordinates import CentreCoordinates
from autotqft.backends.fusion_coordinates import FusionCoordinates
from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification import fermion_encoding, fusion_readout


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path);p.add_argument('physics',type=Path)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    def read(path):
        raw=path.read_bytes()
        return loads_source_json(lzma.decompress(raw) if path.suffix=='.xz' else raw)
    def event(value):print(json.dumps(value),flush=True)
    event({'stage':'load_original_compact_coordinates'})
    base=args.directory;data=read(base/'centre.json.xz');encoded=read(base/'encoded.json');request=read(args.physics)
    parent=FusionCoordinates(read(base/'parent.spec.json.xz'),data['conductor'])
    cat=CentreCoordinates(parent,data,(pair for path in sorted((base/'pairs').glob('*.json.xz')) for pair in read(path)))
    times=[];results=[]
    for repeat in range(2):
        start=time.monotonic()
        structure=fermion_encoding.check_structure(cat,request['fermionic_structure'],progress=event)
        binding=fermion_encoding.check_encoding(encoded['category'],encoded['certificate'],structure,request['fermionic_encoding'])
        probabilities=fusion_readout.check(encoded['category'],encoded['certificate'],request['readout'])
        result={'structure':structure,'binding':binding,'readout':probabilities}
        results.append(result);times.append(time.monotonic()-start)
        event({'stage':'finite_physics_checks_complete','repeat':repeat+1,'seconds':times[-1]})
    if results[0]!=results[1]:raise AssertionError('repeat mathematical output changed')
    if structure['sector_rank']!=16 or structure['splitting']['split']:
        raise AssertionError('unexpected fermion centralizer structure')
    if len(structure['splitting']['excluded_sections'])!=128:
        raise AssertionError('the nonsplit proof did not exhaust every section')
    if binding['readout_orbits']!=[[21,46],[22,49],[20,45]] or not binding['generates_entire_fermionic_sector']:
        raise AssertionError('unexpected physical readout or generating subcategory')
    controls=[]
    def rejects(name,call):
        try:call()
        except (ValueError,KeyError,ZeroDivisionError) as error:
            controls.append({'control':name,'rejected':True,'reason':str(error)});event(controls[-1])
        else:raise AssertionError('accepted adverse control: '+name)
    def structure_change(key,value):
        r=deepcopy(request['fermionic_structure']);r[key]=value
        return lambda:fermion_encoding.check_structure(cat,r)
    rejects('vacuum cannot substitute for fermion',structure_change('fermion',7))
    rejects('noninvertible anyon cannot substitute for fermion',structure_change('fermion',5))
    rejects('a generator confined to F cannot prove B modular',structure_change('ambient_generators',[5]))
    rejects('omitted centralizer object',structure_change('sector_labels',structure['sector_labels'][:-1]))
    rejects('objects outside the centralizer cannot generate F',structure_change('sector_generators',[4]))
    def encoding_change(key,value):
        r=deepcopy(request['fermionic_encoding']);r[key]=value
        return lambda:fermion_encoding.check_encoding(encoded['category'],encoded['certificate'],structure,r)
    rejects('unverified coherent total parity',encoding_change('total_parity','coherent_even_odd'))
    rejects('unavailable preparation channel',encoding_change('initial_intermediate',30))
    wrong=deepcopy(encoded['certificate']);wrong['anyon']=4
    rejects('computational anyon outside F',lambda:fermion_encoding.check_encoding(encoded['category'],wrong,structure,request['fermionic_encoding']))
    collided=deepcopy(structure);collided['local_fermion_orbits']=[[21,22],[45,20]]
    rejects('unresolvable readout modulo local fermion',lambda:fermion_encoding.check_encoding(encoded['category'],encoded['certificate'],collided,request['fermionic_encoding']))
    false=deepcopy(request['readout']);false['expected_transition_probabilities'][2][0][0]=['1']
    rejects('corrupted physical prediction',lambda:fusion_readout.check(encoded['category'],encoded['certificate'],false))
    bad=deepcopy(encoded['certificate'])
    gram=next(g for g in bad['triple_grams'] if g['total']==22)
    gram['matrix']=[[['1'] if i==j else [] for j in range(3)] for i in range(3)]
    rejects('Euclidean norm in nonorthonormal coordinates',lambda:fusion_readout.check(encoded['category'],bad,request['readout']))
    bad_window=deepcopy(encoded['category'])
    bad_window['F']=[f for f in bad_window['F'] if f['objects']!=[5,5,5,22]]
    rejects('missing computational F block',lambda:fusion_readout.check(bad_window,encoded['certificate'],request['readout']))
    # A nonunitary vertex rescaling changes F, R and the Gram consistently.
    # It must leave the measured probabilities invariant.
    from autotqft.verification.fusion_braid_paths import FusionData
    k=FusionData(encoded['category']).k
    changed=deepcopy(encoded['category']);cert=deepcopy(encoded['certificate'])
    scales={21:1,22:2,45:3}
    def scale(a,b,c):return k.one*scales.get(c,1) if a==b==5 else k.one
    for f in changed['F']:
        a,b,c,d=f['objects'];m=k.matrix(f['matrix'])
        ls=[k.mul(scale(a,b,e),scale(e,c,d)) for e,_,_ in f['left_basis']]
        rs=[k.mul(scale(b,c,e),scale(a,e,d)) for e,_,_ in f['right_basis']]
        f['matrix']=k.encode_matrix([[k.mul(k.mul(k.inv(ls[i]),v),rs[j]) for j,v in enumerate(row)] for i,row in enumerate(m)])
    for r in changed['R']:
        a,b,c=r['objects'];r['matrix']=k.encode_matrix(k.scale(k.matrix(r['matrix']),k.mul(scale(a,b,c),k.inv(scale(b,a,c)))))
    gram=next(g for g in cert['triple_grams'] if g['total']==22);q=k.matrix(gram['matrix']);ss=[k.one,k.one*2,k.one*3]
    gram['matrix']=k.encode_matrix([[k.mul(k.mul(ss[i],v),ss[j]) for j,v in enumerate(row)] for i,row in enumerate(q)])
    gauged=fusion_readout.check(changed,cert,request['readout'])
    if gauged['words']!=probabilities['words']:raise AssertionError('readout changes under vertex gauge')
    controls.append({'control':'nonorthonormal vertex gauge with transported Gram','passed':True})
    output={'scope':'finite physics predicates; complete category and register premises are checked by the joined run',
            'rounds':2,'seconds':times,'actual_result':result,'controls':controls}
    with args.output.open('x') as handle:json.dump(output,handle,indent=2);handle.write('\n')
    event({'stage':'physics_qualification_complete','controls':len(controls)})


if __name__=='__main__':main()
