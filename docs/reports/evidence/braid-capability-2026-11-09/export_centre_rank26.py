"""Export ordinary compact mathematical inputs, dropping producer verdicts.

This case-specific adapter does no acceptance and imports no producer code.
Supply a retained draft-root layout and the qualified encoded coordinate window.
"""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import shutil


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('encoded',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args();out=args.output;out.mkdir();(out/'pairs').mkdir()
    hashes={}
    def read(name):
        path=args.source/name;raw=path.read_bytes();hashes[name]=hashlib.sha256(raw).hexdigest()
        return json.loads(lzma.decompress(raw) if path.suffix=='.xz' else raw)
    def write(name,data):
        raw=(json.dumps(data,separators=(',',':'))+'\n').encode();path=out/name
        path.write_bytes(lzma.compress(raw) if path.suffix=='.xz' else raw)
    parent='certificates/rprime4-topological/ufc/category.spec.json.xz'
    write('parent.spec.json.xz',read(parent))
    witness=read('certificates/rprime4-topological/ufc/unitary-witness.json')
    def coefficients(v):return [x.replace('//','/') for x in v]
    metric={'positive_root_power':4,'positive_root_value':coefficients(witness['a_fourth_power_coefficients']),
            'vertex_grams':[{'objects':key.split('|'),'diagonal':[
                {'coefficient':coefficients(x['coefficient']),'exponent':x['power_of_positive_a']} for x in entries]}
                for key,entries in witness['vertex_gram_diagonals'].items()]}
    write('metric.json',metric)
    half=read('source-data/rank26-centre-all26-20261108.json')
    prefix='source-data/rank26-category-data-20261108/'
    fusion=read(prefix+'bosonic-fusion-data.json');ids=fusion['object_ids']
    data={'conductor':24,'quadratic_parameter':half['quadratic_splitting_discriminant'],
          'labels':ids,'unit':fusion['vacuum'],'parent_generators':['X'],
          'N':[[a,b,c,fusion['N'][i][j][h]] for i,a in enumerate(ids) for j,b in enumerate(ids)
               for h,c in enumerate(ids) if fusion['N'][i][j][h]],
          'objects':[{'label':o['centre_id'],'copies':o['restriction_copies'],
                      'half_braiding':[{key:block[key] for key in ('with','outcome','rows','columns','matrix')}
                                       for block in o['half_braiding']]} for o in half['objects']]}
    write('centre.json.xz',data)
    for a in ids:
        original=read(prefix+f'fusion-bases/a{a:02d}.json.xz')
        pairs=[{'a':p['a'],'b':p['b'],'spaces':[
            {key:s[key] for key in ('c','variables','basis')} for s in p['spaces']]} for p in original['pairs']]
        write(f'pairs/a{a:02d}.json.xz',pairs)
        print(json.dumps({'exported_left_object':a}),flush=True)
    shutil.copyfile(args.encoded,out/'encoded.json')
    hashes['encoded_window']=hashlib.sha256(args.encoded.read_bytes()).hexdigest()
    write('source-hashes.json',hashes)


if __name__=='__main__':main()
