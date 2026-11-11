"""Repeat complete-data receiving on retained UMTCs, with exact adverse controls.

Run from a frozen checkout. All results go to a separate supplied output root.
This is a finite qualification corpus, not an exhaustive UMTC classification.
"""
import argparse
from copy import deepcopy
import hashlib
import json
import lzma
from pathlib import Path
import time

from autotqft.backends.fusion_coordinates import FusionCoordinates
from autotqft.search.category_braid import explore
from autotqft.verification.category_braid import verify
from autotqft.verification.category_braid_test import FIXTURES,transformed_fibonacci


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--rounds',type=int,default=2);p.add_argument('--only',nargs='*')
    p.add_argument('--max-projective-elements',type=int,default=64)
    p.add_argument('--adverse',action='store_true');args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    cases=[]
    choices=[('fibonacci.json',[('tau','tau')]),('a1-level-1.json',[('1','1')]),
        ('a1-level-2.json',[('1','1')]),('a1-level-3.json',[('2','2')]),
        ('a1-level-4.json',[('1','1'),('2','2')]),('toric-code.json',[('e1','e1')]),
        ('a2-level5-neutral.json.xz',[('0,3','2,2'),('1,1','1,1')])]
    for name,selected in choices:
        raw=(FIXTURES/name).read_bytes();raw=lzma.decompress(raw) if name.endswith('.xz') else raw
        cases.append((name.split('.')[0],raw,{'max_conductor':48,
            'sectors':[{'anyon':a,'total':t} for a,t in selected]}))
    for name,options in [('fibonacci-mirror',{'mirror':True}),('fibonacci-renamed',{'rename':True}),
                         ('fibonacci-vertex-gauge',{'gauge':True})]:
        raw,request=transformed_fibonacci(**options);cases.append((name,raw,request))
    outcomes={}
    def record(path,data):
        path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    def event(data):
        print(json.dumps(data,sort_keys=True),flush=True)
    for name,raw,request in cases:
        if args.only and name not in args.only:continue
        directory=args.output/name;directory.mkdir(exist_ok=True)
        (directory/'input.json').write_bytes(raw);record(directory/'request.json',request)
        event({'case':name,'stage':'start'})
        start=time.monotonic()
        spec=json.loads(raw)
        try:
            FusionCoordinates(spec,24)
            baseline='old coordinate view loads, but has no ordinary complete-NFR capability receiving entry'
        except ValueError as error:
            baseline=str(error)
        proposal=explore(raw,request,max_projective_elements=args.max_projective_elements,progress=event)
        record(directory/'proposal.json',proposal)
        cert=proposal['certificate'];results=[]
        for repeat in range(args.rounds):
            event({'case':name,'stage':'complete_receiving','round':repeat+1})
            result=verify(raw,request,cert,progress=event,native_new_session=False).document
            record(directory/f'verified-{repeat+1}.json',result);results.append(result)
            assert result['status'] in ('proved','assessed'),result
            assert result['parent_structure']=='unitarizable_nondegenerate_braided_fusion_category',result
            if 'fibonacci' in name or name=='a1-level-3':
                assert result['category_universality']=='proved_for_declared_encoding_and_operations',result
            elif name in ('a1-level-1','toric-code'):
                assert result['category_universality']=='excluded_for_declared_encoding_and_operations',result
            else:
                assert result['category_universality']=='unresolved',result
            if name=='a1-level-2':
                assert result['sectors'][0]['assessment']['projective_group_order']==24,result
            if name=='a1-level-4' and args.max_projective_elements>=54:
                assert [s['assessment']['projective_group_order'] for s in result['sectors']]==[12,54],result
            if name=='a2-level5-neutral':
                assert max(n for a,b,c,n in spec['N'])==2
                assert result['sectors'][1]['dimension']==8
                assert len(result['sectors'][1]['basis'])==8
        assert all(r==results[0] for r in results),'repeated deterministic outcomes differ'
        outcomes[name]={'input_sha256':hashlib.sha256(raw).hexdigest(),'rank':len(spec['labels']),
            'M':max(n for a,b,c,n in spec['N']),'before':baseline,'rounds':len(results),
            'status':results[0]['status'],'category_universality':results[0]['category_universality'],
            'sectors':[{k:row[k] for k in ('anyon','total','dimension','assessment')} for row in results[0]['sectors']],
            'elapsed_seconds':time.monotonic()-start}
        record(args.output/'summary.json',outcomes);event({'case':name,'stage':'complete','seconds':time.monotonic()-start})
    if args.adverse:
        adverse(args.output,record,event)


def adverse(root,record,event):
    raw=(root/'fibonacci/input.json').read_bytes()
    request=json.loads((root/'fibonacci/request.json').read_bytes())
    cert=json.loads((root/'fibonacci/proposal.json').read_bytes())['certificate']
    iraw=(root/'a1-level-2/input.json').read_bytes()
    ireq=json.loads((root/'a1-level-2/request.json').read_bytes())
    icert=json.loads((root/'a1-level-2/proposal.json').read_bytes())['certificate']
    cases=[]
    def changed(change):
        spec=json.loads(raw);change(spec);return json.dumps(spec).encode()
    cases.append(('wrong_F',changed(lambda s:s['F'].__setitem__('tau|tau|tau|tau|1|1',{'rat':[2,1]})),request,cert))
    cases.append(('missing_F',changed(lambda s:s['F'].pop('tau|tau|tau|tau|1|1')),request,cert))
    cases.append(('wrong_R',changed(lambda s:s['R'].__setitem__('tau|tau|1',{'rat':[1,1]})),request,cert))
    cases.append(('saved_success',b'{"verified":true,"universal":true}',request,cert))
    bad=deepcopy(request);bad['gram']={'1|1|1':[[{'rat':[-1,1]}]]}
    cases.append(('negative_metric',raw,bad,cert))
    bad=deepcopy(cert);bad['sectors'][0]['certificate']['witness']['infinite_order_word']=[]
    cases.append(('false_density_word',raw,request,bad))
    bad=deepcopy(icert);bad['global_rule']='fibonacci_subcategory';bad['anyon']='1'
    cases.append(('ising_not_fibonacci',iraw,ireq,bad))
    bad=deepcopy(icert);bad['global_rule']='pointed_obstruction'
    cases.append(('ising_not_pointed',iraw,ireq,bad))
    bad=deepcopy(icert);bad['sectors'][0]['certificate']['witness']['representative_words'].pop()
    cases.append(('incomplete_finite_closure',iraw,ireq,bad))
    bad=deepcopy(cert);bad['sectors'][0]['total']='1'
    cases.append(('wrong_sector_binding',raw,request,bad))
    records={}
    for name,source,req,witness in cases:
        event({'adverse':name,'stage':'start'})
        answer=verify(source,req,witness,progress=event,native_new_session=False).document
        assert answer['category_universality']=='unresolved',answer
        assert answer['status'] not in ('proved','assessed'),answer
        records[name]=answer;record(root/'adverse.json',records)
    capped=deepcopy(ireq)
    proposal=explore(iraw,capped,max_projective_elements=3,progress=event)
    answer=verify(iraw,capped,proposal['certificate'],progress=event,native_new_session=False).document
    assert answer['status']=='assessed' and answer['category_universality']=='unresolved'
    assert answer['sectors'][0]['assessment']['status']=='unresolved'
    records['bounded_finite_search']=answer
    capped=deepcopy(request);capped['max_conductor']=1
    proposal=explore(raw,capped,max_projective_elements=3,progress=event)
    proposal['certificate']['global_rule']=None
    answer=verify(raw,capped,proposal['certificate'],progress=event,native_new_session=False).document
    assert answer['status']=='assessed' and answer['category_universality']=='unresolved'
    assert answer['sectors'][0]['status']=='unsupported_coefficient_field'
    records['bounded_field_search']=answer;record(root/'adverse.json',records)
    # Same fusion rules and a valid Galois-conjugate N/F/R are insufficient:
    # the physical positive-metric premise must still be checked.
    import sympy as sp
    from autotqft.backends.exact_algebraic import serialize
    spec=json.loads(raw);p=-(1+sp.sqrt(5))/2;q=sp.I*sp.sqrt((1+sp.sqrt(5))/2)
    for e,f,value in [('1','1',p),('1','tau',q),('tau','1',q),('tau','tau',-p)]:
        spec['F'][f'tau|tau|tau|tau|{e}|{f}']=serialize(value)
    spec['R']['tau|tau|1']=serialize(sp.exp(sp.Rational(8,5)*sp.pi*sp.I))
    spec['R']['tau|tau|tau']=serialize(sp.exp(sp.Rational(9,5)*sp.pi*sp.I))
    answer=verify(json.dumps(spec).encode(),request,cert,progress=event,native_new_session=False).document
    assert answer['category_checks'][-1]['outcome']=='PROVED',answer
    assert answer['property_checks']['metric']['outcome']=='DISPROVED',answer
    assert answer['category_universality']=='unresolved' and answer['status']=='unresolved',answer
    records['coherent_galois_conjugate_without_positive_metric']=answer
    record(root/'adverse.json',records)


if __name__=='__main__':
    main()
