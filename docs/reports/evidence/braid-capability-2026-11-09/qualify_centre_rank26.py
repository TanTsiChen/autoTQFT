"""Actual-data adverse controls for global centre admission and exact binding.

The positive report is used for qualification assertions, never supplied to
the verifier as a mathematical premise. Local adverse checks isolate the
affected predicates without rerunning unrelated complete parent pentagons.
"""
import argparse
from copy import deepcopy
import hashlib
import json
import lzma
from pathlib import Path

from autotqft.backends.centre_coordinates import CentreCoordinates
from autotqft.backends.fusion_coordinates import FusionCoordinates
from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification import centre


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    parser.add_argument('--positive',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();base=args.directory
    def read(path):
        raw=path.read_bytes()
        return loads_source_json(lzma.decompress(raw) if path.suffix=='.xz' else raw)
    positive=read(args.positive);data=read(base/'centre.json.xz');window=read(base/'encoded.json')['category']
    parent=FusionCoordinates(read(base/'parent.spec.json.xz'),data['conductor'])
    cat=CentreCoordinates(parent,data,(pair for path in sorted((base/'pairs').glob('*.json.xz')) for pair in read(path)))
    checks=[]
    def record(name,condition):
        if not condition:raise AssertionError(name)
        checks.append(name);print(json.dumps({'control':name,'outcome':'passed'}),flush=True)
    def rejects(name,call):
        try:call()
        except (ValueError,KeyError,ZeroDivisionError):record(name,True)
        else:record(name,False)
    record('joined positive has no unverified global parent premise',positive['status']=='proved'
        and positive['category_universality']=='proved_for_declared_encoding_and_operations'
        and 'unresolved_parent_premise' not in positive)
    record('all 26 objects and 676 pairs checked',positive['global_category']['centre_subcategory']['simple_objects']==26
        and positive['global_category']['centre_subcategory']['ordered_tensor_decompositions']==676)
    record('all selected computational coordinates bound',positive['global_category']['computational_coordinate_binding']['F_blocks']==225
        and positive['global_category']['computational_coordinate_binding']['R_blocks']==4)
    record('full encoded joint control still rank 1689',positive['joint_rank']['rank_lower_bound']==1689)

    obj=cat.objects[5];key=next(key for key in obj.gamma if key[0]=='X');saved=obj.gamma[key]
    obj.gamma[key]=[row.copy() for row in saved];obj.gamma[key][0][0]+=cat.k.one
    rejects('changed non-unit half-braiding fails exact coherence',lambda:centre._object_coherence(cat,obj))
    obj.gamma[key]=saved

    saved=cat.objects[8];cat.objects[8]=cat.objects[5]
    rejects('distinct IDs cannot hide repeated central object',lambda:centre._simple_homs(cat))
    cat.objects[8]=saved

    # Changing only one parent restriction component is not a permissible
    # overall fusion-basis rescaling, and must fail naturality.
    key=next(key for key,values in cat.inclusions.items()
             if key[0:2]==(5,5) and len(cat.objects[key[2]].copies)>1 and values)
    saved=cat.inclusions[key];damaged=dict(saved);coordinate=next(iter(damaged));damaged[coordinate]+=cat.k.one
    cat.inclusions[key]=damaged;cat.decomposition.cache_clear();cat.inverse_column.cache_clear()
    rejects('changed inclusion fails a complete tensor-pair check',lambda:centre._pair(cat,5,5))
    cat.inclusions[key]=saved;cat.decomposition.cache_clear();cat.inverse_column.cache_clear()

    selected=deepcopy(window);selected['F']=[];selected['R']=selected['R'][:1]
    selected['R'][0]['matrix'][0][0]=['2']
    rejects('R window does not acquire validity from other admitted coordinates',lambda:centre._bind_window(cat,selected))
    selected=deepcopy(window);selected['F']=selected['F'][:1];selected['R']=[]
    value=parent.k.decode(selected['F'][0]['matrix'][0][0])+parent.k.one
    selected['F'][0]['matrix'][0][0]=parent.k.encode(value)
    rejects('F window is compared coordinate by coordinate',lambda:centre._bind_window(cat,selected))
    selected=deepcopy(window);selected['N'][0][-1]+=1
    rejects('different fusion rules cannot reuse admitted centre',lambda:centre._bind_window(cat,selected))
    result={'controls':checks,'count':len(checks),'positive_sha256':hashlib.sha256(args.positive.read_bytes()).hexdigest(),
            'scope':'qualification of joined actual-data acceptance and targeted adverse predicates'}
    with args.output.open('x') as handle:json.dump(result,handle,indent=2);handle.write('\n')


if __name__=='__main__':main()
