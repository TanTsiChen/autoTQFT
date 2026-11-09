"""Independent coordinate checks, sector checks and corruption controls."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import time

from rank26_fr_coordinates import FR, ROOT, LABELS, ZERO, ONE, read, require, encode, field_decode, mm, identity, mul, power
from rank26_centre_coordinates import Coordinates, W
from rank26_braiding_probe import CertificateError


def rejected(label,operation):
    try:operation()
    except CertificateError as error:return {'name':label,'rejected':True,'reason':str(error)}
    raise CertificateError('negative control accepted: '+label)


def main():
    p=argparse.ArgumentParser();p.add_argument('--objects',type=int,nargs='+',default=[5])
    p.add_argument('--bases-dir',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();started=time.perf_counter()
    half=ROOT/'source-data/rank26-centre-all26-20261108.json'
    f=FR(half,sorted(a.bases_dir.glob('a*.json.xz')))
    require(set(f.pairs)=={(x,y) for x in f.ids for y in f.ids},'complete ordered fusion-pair coverage')
    sector=f.fusion['super_modular_indices'];unit=f.fusion['unit'];h=f.fusion['fermion']
    require(len(sector)==16 and unit in sector and h in sector,'rank-16 sector retains the local fermion')
    require(all(c in sector or not f.N[x-1][y-1][c-1] for x in sector for y in sector for c in f.ids),
            'fermionic sector is fusion closed')
    for x in f.ids:
        for a0,b0 in [(unit,x),(x,unit)]:
            for q in LABELS:
                expected={}
                for k in f.objects[x].by_parent[q]:
                    j=f.object_index(x)[q,k]
                    key=(0,j,1) if a0==unit else (j,0,1)
                    expected[f.tensor_index(a0,b0,q)[key],k]=ONE
                require(f.inclusion(a0,b0,x,0,q)==expected,'strict unit inclusion basis')
    half_checks=[]
    for oid,z in f.objects.items():
        trace=ZERO
        for x,k in z.labels:
            for q in LABELS:
                for mu in range(1,f.cat.n(x,x,q)+1):
                    ri=z.rows(x,q).index((x,k,mu));ci=z.cols(x,q).index((x,k,mu))
                    trace+=mul(f.dims[q],z.gamma[x,q][ri][ci])
        dimension=sum((f.dims[x] for x,_ in z.labels),ZERO)
        require(trace==mul(dimension,power(W,f.spectrum['objects'][oid-1]['twist_exponent_mod24'])),
                'half-braiding ribbon trace matches the certified twist')
        for invertible in ['g','h']:
            sign=ONE if invertible=='g' or oid in sector else -ONE
            for (i,q),matrix in z.gamma.items():
                if i!=invertible:continue
                parent=z.rows(i,q)[0][0]
                require(all(v[0]==parent for v in z.rows(i,q)+z.cols(i,q)),'invertible strand support')
                value=[[mul(f.invertible_lifts[i][parent],v) for v in row] for row in matrix]
                require(value==[[mul(sign,v) for v in row] for row in identity(len(matrix))],
                        'half-braiding monodromy identifies both sectors')
        half_checks.append(oid)
    require(f.R(h,h,unit)==[[-ONE]],'fermion self-exchange')
    for x in f.ids:
        c=next(c for c in f.ids if f.N[h-1][x-1][c-1])
        value=mm(f.R(x,h,c),f.R(h,x,c))
        sign=ONE if x in sector else -ONE
        require(value==[[sign]],'fermion monodromy identifies the rank-16 sector')
    negatives=[]
    z=f.objects[12]
    # Copy matrix containers, then replace the selected scalar. python-flint
    # scalars need not support pickle/deepcopy and are not mutated here.
    gamma={key:[row.copy() for row in matrix] for key,matrix in z.gamma.items()}
    key=next(k for k in gamma if k[0]=='X')
    gamma[key][0][0]=gamma[key][0][0]+ONE
    rows={k:z.rows(*k) for k in gamma};cols={k:z.cols(*k) for k in gamma}
    negatives.append(rejected('changed half-braiding entry',lambda:
        Coordinates.coherence(f,z.labels,gamma,rows,cols,['X'])))
    original=f.pairs[5,5];bad=copy.deepcopy(original)
    vector=next(v for s in bad['spaces'] for v in s['basis'] if len(v)>1)
    vector[0][1]=encode(field_decode(vector[0][1])+ONE);f.pairs[5,5]=bad
    negatives.append(rejected('changed fusion inclusion entry',lambda:f.verify_pair(5,5)))
    f.pairs[5,5]=original
    original_F=f.F;key=(5,5,5,8);ll,rr,m=original_F(*key);bad=[row.copy() for row in m];bad[0][0]+=ONE
    f.F=lambda *args:(ll,rr,bad) if args==key else original_F(*args)
    negatives.append(rejected('changed derived F entry',lambda:f.pentagon(5,5,5,5,unit)))
    f.F=original_F
    print('all three corruption controls rejected',flush=True)
    cases=[(5,5,5,6),(12,12,12,5),(26,26,26,10),(4,4,5,5)]
    blocks=[];hexagons=[]
    for key in cases:
        stamp=time.perf_counter();ll,rr,m=f.F(*key)
        blocks.append({'labels':key,'dimension':len(m),'left_basis':ll,'right_basis':rr,
                       'matrix':[[encode(v) for v in row] for row in m]})
        hexagons.append(f.hexagons(*key))
        print('F and both hexagons verified',key,'dimension',len(m),'seconds',time.perf_counter()-stamp,flush=True)
    pentagon=f.pentagon(5,5,5,5,unit)
    braid=f.check_braid(5,6)
    rmax=f.R(4,4,6);require(len(rmax)==9,'maximum multiplicity-nine R block')
    result={'schema':'rprime4-category-package-checks-v1','script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'generator_sha256':{name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                               for name in ['rank26_fr_coordinates.py','rank26_fusion_coordinates.py','rank26_centre_coordinates.py']},
            'half_braidings_sha256':f.source_sha256,'basis_sha256':f.basis_hashes,
            'ordered_fusion_pairs':len(f.pairs),'nonzero_fusion_spaces':sum(len(p['spaces']) for p in f.pairs.values()),
            'half_braiding_twist_and_sector_checks':half_checks,
            'strict_unit_inclusions':52,
            'fermionic_indices':sector,'fermion':h,'F_blocks':blocks,'hexagons':hexagons,
            'pentagon':pentagon,'braid_check':braid,'multiplicity_nine_R':[[encode(v) for v in row] for row in rmax],
            'negative_controls':negatives,'elapsed_seconds':time.perf_counter()-started,
            'scope':'Complete compact presentation; sampled explicit pentagon/hexagon checks. Global coherence follows from verified fusion inclusions and inherited parent associator/centre braiding, not enumeration of every derived pentagon.'}
    a.output.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print('category package checks and negative controls passed',flush=True)


if __name__=='__main__':main()
