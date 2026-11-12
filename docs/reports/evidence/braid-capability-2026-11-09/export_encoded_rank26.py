"""Prepare an exact coordinate window from the original centre construction.

Claim-scoped data export, not acceptance code. The selected research source is
executed to derive coordinates; no old success flag, embedding or compressed
interaction is imported. The generic verifier takes only the exported values.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.search.braid_capability import explore, invariant_gram
from autotqft.verification.fusion_braid_paths import FusionData


def coordinates(research_root, output):
    sys.path.insert(0,str(research_root/'analysis'))
    from rank26_fr_coordinates import FR
    from rank26_centre_coordinates import encode
    root=research_root/'source-data'
    package=root/'rank26-category-data-20261108'
    fusion=json.loads((package/'bosonic-fusion-data.json').read_bytes())
    ids,N=fusion['object_ids'],fusion['N'];a,c=5,22;k=Cyclotomic(24)
    data={'conductor':24,'labels':ids,'unit':fusion['vacuum'],
          'N':[[x,y,z,N[i][j][ell]] for i,x in enumerate(ids) for j,y in enumerate(ids)
               for ell,z in enumerate(ids) if N[i][j][ell]],'F':[],'R':[]}
    cat=FusionData(data);keys=set()
    for t in ids:
        if cat.paths((a,)*3,t):keys.add((a,a,a,t))
        if not cat.n(c,c,t):continue
        for s in cat.paths((a,)*6,t):
            for bond in range(1,5):keys.add((s[2*bond-2],a,a,s[2*bond+2]))
        for s in cat.paths((c,a,a,a),t):keys.add((c,a,a,s[4]))
        for e,_,_ in cat.triple_bases(a,a,a,c)[0]:keys.add((c,e,a,t))
    pairs=set()
    for x,y,z,t in keys:
        left,right=cat.triple_bases(x,y,z,t)
        pairs.update([(x,y),(y,z)])
        pairs.update((e,z) for e,_,_ in left)
        pairs.update((x,e) for e,_,_ in right)
    manifest=json.loads((package/'fusion-bases-manifest.json').read_bytes())
    paths=[package/item['path'] for item in manifest['parts']]
    for path,item in zip(paths,manifest['parts']):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
            raise ValueError('original fusion-basis bytes differ from the selected package')
    print(json.dumps({'stage':'coordinate_source_start','F_blocks':len(keys),'needed_fusion_pairs':len(pairs)}),flush=True)
    fr=FR(root/'rank26-centre-all26-20261108.json',paths,pair_filter=lambda key:key in pairs)
    def scalar(value):
        first,second=encode(value)
        if k.decode(second):raise ValueError('selected window exceeds the cyclotomic adapter')
        return k.encode(k.decode(first))
    for key in sorted(keys):
        started=time.monotonic();left,right,f=fr.F(*key)
        block={'objects':list(key),'left_basis':[list(x) for x in left],
               'right_basis':[list(x) for x in right],'matrix':[[scalar(x) for x in row] for row in f]}
        data['F'].append(block)
        # Complete blocks are retained for diagnosis; acceptance rereads all coordinates.
        (output/('F_'+'_'.join(map(str,key))+'.json')).write_text(json.dumps(block,separators=(',',':'))+'\n')
        print(json.dumps({'stage':'F_exported','completed':len(data['F']),'count':len(keys),
                          'objects':key,'dimension':len(f),'seconds':time.monotonic()-started}),flush=True)
    for e in ids:
        if cat.n(a,a,e):
            data['R'].append({'objects':[a,a,e],'matrix':[[scalar(x) for x in row] for row in fr.R(a,a,e)]})
    return data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    inputs=parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--research-root',type=Path)
    inputs.add_argument('--coordinate-window',type=Path,help='Previously exported exact coordinates, never an assessment')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    if args.coordinate_window:
        from autotqft.evidence.exact_json import loads_source_json
        data=loads_source_json(args.coordinate_window.read_bytes())
    else:
        data=coordinates(args.research_root,args.output)
    a,c,k,ids=5,22,Cyclotomic(24),data['labels']
    complete=FusionData(data);grams=[];density=None
    for t in ids:
        if not complete.paths((a,)*3,t):continue
        _,generators=complete.triple(a,t)
        encoded=[k.encode_matrix(g) for g in generators]
        gram=invariant_gram(24,encoded)
        grams.append({'total':t,'matrix':gram})
        if t==c:
            density=explore({'conductor':24,'generators':encoded,'gram':gram})['certificate']
    seed=[[k.one,k.zero,k.zero],[k.zero,-k.one,k.zero],[k.zero,k.zero,k.zero]]
    certificate={'rule':'paired_su3_triple_register_v1','anyon':a,'code_charge':c,
                 'dual_representation_charge':39,'triple_grams':grams,'local_density':density,
                 'selector':{'word':[1,2],'power':12,'code_phase_exponent':16},
                 'seed':k.encode_matrix(seed)}
    output={'category':data,'certificate':certificate}
    (args.output/'input.json').write_text(json.dumps(output,separators=(',',':'))+'\n')
    print(json.dumps({'stage':'encoded_input_complete','F_blocks':len(data['F']),'R_blocks':len(data['R']),
                      'triple_metrics':len(grams)}),flush=True)


if __name__=='__main__':main()
