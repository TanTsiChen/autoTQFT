"""Export N or any exact F/R block of the bosonic or fermionic category.

Object labels are the stable centre IDs in the source certificate, not positions
in a reordered list. The fermionic view retains all 16 objects, including h.
"""
import argparse
import hashlib
import json
from pathlib import Path

from rank26_fr_coordinates import FR, ROOT, read, require, encode

BUNDLE=ROOT/'source-data/rank26-category-data-20261108'
HALF=ROOT/'source-data/rank26-centre-all26-20261108.json'


def load_bundle(bundle=BUNDLE,half=HALF,pairs=None):
    manifest=read(bundle/'fusion-bases-manifest.json')
    require(manifest['complete'],'complete fusion-basis manifest')
    require(hashlib.sha256(half.read_bytes()).hexdigest()==manifest['half_braidings_sha256'],
            'half-braiding file binding')
    paths=[]
    for item in manifest['parts']:
        path=bundle/item['path']
        require(hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],'fusion-basis file binding')
        if pairs is None or any(a==item['a'] for a,b in pairs):paths.append(path)
    category=FR(half,paths,pair_filter=None if pairs is None else lambda key:key in pairs)
    expected={(a,b) for a in category.ids for b in category.ids} if pairs is None else pairs
    require(set(category.pairs)==expected,'requested tensor decompositions are complete')
    return category,manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sector',choices=['bosonic','fermionic'],default='bosonic')
    g=p.add_mutually_exclusive_group();g.add_argument('--F',type=int,nargs=4,metavar=('A','B','C','D'))
    g.add_argument('--R',type=int,nargs=3,metavar=('A','B','C'));g.add_argument('--N',action='store_true')
    p.add_argument('--bundle',type=Path,default=BUNDLE);p.add_argument('--half-braidings',type=Path,default=HALF)
    p.add_argument('--output',type=Path);a=p.parse_args()
    header=read(a.bundle/'fusion-bases-manifest.json')
    selected=header['bosonic_indices'] if a.sector=='bosonic' else header['fermionic_indices']
    require(all(x in selected for x in (a.F or a.R or [])),'labels belong to selected sector')
    pairs=set()
    if a.R:
        x,y,_=a.R;pairs={(x,y),(y,x)}
    if a.F:
        x,y,z,_=a.F
        n=read(ROOT/'certificates/rprime4-topological/data/fusion.json.xz')['fusion_rules']
        pairs={(x,y),(y,z)}|{(e,z) for e in selected if n[x-1][y-1][e-1]}|{(x,e) for e in selected if n[y-1][z-1][e-1]}
    f,manifest=load_bundle(a.bundle,a.half_braidings,pairs=pairs)
    ids=f.ids if a.sector=='bosonic' else f.fusion['super_modular_indices']
    result={'schema':'rprime4-category-coordinate-export-v1','sector':a.sector,'object_ids':ids,
            'fusion_channel_indices':'zero-based',
            'gauge':'exact fusion inclusion bases; not asserted orthonormal',
            'vacuum':f.fusion['unit'],'fermion':f.fusion['fermion'] if a.sector=='fermionic' else None,
            'duality':{str(x):f.fusion['duality'][x-1] for x in ids},
            'twist_exponents_mod24':{str(x):f.spectrum['objects'][x-1]['twist_exponent_mod24'] for x in ids},
            'field':'Q(w)[v]/(w^8-w^4+1,v^2-Delta), w=zeta_24',
            'field_encoding':'each scalar is [a,b], each a,b is eight rational coefficients in powers of w',
            'quadratic_splitting_discriminant':read(a.half_braidings)['quadratic_splitting_discriminant'],
            'half_braidings_sha256':f.source_sha256,
            'fusion_bases_manifest_sha256':hashlib.sha256((a.bundle/'fusion-bases-manifest.json').read_bytes()).hexdigest(),
            'exporter_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'generator_sha256':hashlib.sha256(Path(__file__).with_name('rank26_fr_coordinates.py').read_bytes()).hexdigest(),
            'minimal_modular_extension':'rank-26 bosonic category in this bundle' if a.sector=='fermionic' else None}
    if a.F:
        require(all(x in ids for x in a.F),'F labels belong to selected sector')
        left,right,matrix=f.F(*a.F)
        require(all(x[0] in ids for x in left+right),'sector fusion closure')
        result.update(kind='F',labels=a.F,left_basis=left,right_basis=right,
                      convention='left-tree rows, right-tree columns',matrix=[[encode(v) for v in row] for row in matrix])
    elif a.R:
        require(all(x in ids for x in a.R),'R labels belong to selected sector')
        matrix=f.R(*a.R)
        result.update(kind='R',labels=a.R,convention='rows in Hom(c,b tensor a), columns in Hom(c,a tensor b)',
                      matrix=[[encode(v) for v in row] for row in matrix])
    else:
        result.update(rank=len(ids),maximum_multiplicity=max(f.N[x-1][y-1][z-1] for x in ids for y in ids for z in ids))
        if a.N:result['N']=[[[f.N[x-1][y-1][z-1] for z in ids] for y in ids] for x in ids]
    text=json.dumps(result,indent=2)+'\n'
    if a.output:
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(text)
    else:print(text,end='')


if __name__=='__main__':main()
