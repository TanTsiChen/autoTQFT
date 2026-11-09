"""Export all R blocks; check balancing and the certified torus S data."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import lzma
from pathlib import Path
import time

from rank26_fr_coordinates import FR, ROOT, read, require, encode, field_decode, mul, power, mm, identity, ZERO
from rank26_braiding_probe import CERT, decode, RADICAL_BASIS, W
from rank26_transport_fusion import verify_transport


def worker(task):
    a,half,paths,folder=task;f=FR(Path(half),[Path(p) for p in paths],pair_filter=lambda key:a in key)
    records=[];s_checks=[];transport_checks=[]
    modular=read(CERT/'data/modular.json.xz');root2=RADICAL_BASIS[1]
    require(hashlib.sha256((CERT/'data/modular.json.xz').read_bytes()).hexdigest()==
            read(CERT/'manifest.json')['files']['data/modular.json.xz'],'modular comparison input binding')
    total=mul(f.G,power(root2,-1));dual=f.fusion['duality']
    dims={c:decode(f.spectrum['objects'][c-1]['FPdim_coefficients']) for c in f.ids}
    twists={c:power(W,f.spectrum['objects'][c-1]['twist_exponent_mod24']) for c in f.ids}
    for b in f.ids:
        for x,y in {(a,b),(b,a)}:
            if f.pairs[x,y].get('construction')=='braiding transport':
                transport_checks.append({'pair':[x,y],'coordinates':verify_transport(f,x,y)})
        hopf=ZERO
        for c in f.ids:
            n=f.N[a-1][b-1][c-1]
            if not n:continue
            r=f.R(a,b,c);reverse=f.R(b,a,c);monodromy=mm(reverse,r)
            phase=mul(twists[c],power(mul(twists[a],twists[b]),-1))
            require(monodromy==[[mul(phase,v) for v in row] for row in identity(n)],'exact balancing equation')
            hopf+=mul(dims[c],sum((row[i] for i,row in enumerate(monodromy)),ZERO))
            records.append({'a':a,'b':b,'c':c,'matrix':[[encode(v) for v in row] for row in r]})
        hopf=mul(hopf,power(total,-1))
        expected=mul(root2,decode(modular['normalized_S'][dual[a-1]-1][b-1]))
        require(hopf==expected,'braiding trace matches oriented-torus modular data')
        s_checks.append([a,b])
        print('R and S checks',a,b,flush=True)
    path=Path(folder)/f'a{a:02d}.json.xz'
    data={'schema':'rprime4-complete-R-row-v1','half_braidings_sha256':f.source_sha256,
          'basis_sha256':f.basis_hashes,'R':records,'balancing_blocks':len(records),
          'oriented_S_checks':s_checks,'transport_coordinate_checks':transport_checks}
    path.write_bytes(lzma.compress(json.dumps(data,separators=(',',':')).encode(),preset=3))
    return {'a':a,'path':str(Path('R-symbols')/path.name),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'bytes':path.stat().st_size,'blocks':len(records),
            'scalar_coordinates':sum(len(x['matrix'])**2 for x in records),'S_checks':len(s_checks)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',required=True)
    p.add_argument('--half-braidings',type=Path,default=ROOT/'source-data/rank26-centre-all26-20261108.json')
    p.add_argument('--bases-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--workers',type=int,default=8);a=p.parse_args();started=time.perf_counter()
    paths=sorted(a.bases_dir.glob('a*.json.xz'));require(len(paths)==26,'all fusion-basis rows supplied')
    folder=a.output.parent/'R-symbols';folder.mkdir(parents=True,exist_ok=True);parts=[]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        jobs=[pool.submit(worker,(x,str(a.half_braidings),list(map(str,paths)),str(folder))) for x in a.objects]
        for future in as_completed(jobs):
            parts.append(future.result())
            data={'schema':'rprime4-complete-R-manifest-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  'parts':sorted(parts,key=lambda x:x['a']),'complete':len(parts)==26,
                  'half_braidings_sha256':hashlib.sha256(a.half_braidings.read_bytes()).hexdigest(),
                  'modular_sha256':hashlib.sha256((CERT/'data/modular.json.xz').read_bytes()).hexdigest(),
                  'S_convention':'positive double-braiding trace divided by D equals S[dual(a),b] in the stored oriented-torus convention',
                  'elapsed_seconds':time.perf_counter()-started}
            a.output.write_text(json.dumps(data,indent=2)+'\n')
    require(data['complete'] and sum(x['blocks'] for x in parts)==5336 and
            sum(x['scalar_coordinates'] for x in parts)==20912,'complete R coordinate coverage')
    print('all R coordinates and 676 oriented S entries checked exactly',flush=True)


if __name__=='__main__':main()
