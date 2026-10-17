"""Recheck saved fiber formulas and independently recover A13 rank sectors."""
import json, math, pathlib, runpy, sys
from fiber_gauntlet import check

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.set_int_max_str_digits(30000)

def main():
    rows=json.loads((ROOT/'results/fiber_gauntlet.json').read_text())
    ns=runpy.run_path(str(ROOT/'inputs/tools/verify_kill.py'))
    sectors={tuple(map(int,k)):int(v) for k,v in ns['N1'].items()}
    assert sectors[(0,0,0)]==1280
    assert all(v==1040 for k,v in sectors.items() if any(k))
    for row in rows:
        m=row['m'];family=row['family']
        if family=='A13_rotation_parity_fiber':
            r=(64**m+7*52**m)//2;g=2**(2*m+1);b=10**m;N=20;e=2
            assert row['group_order']==2*20**m
        elif family=='generalized_dihedral_common_complement':
            n=row['n'];a=n**m;t=math.gcd(n,2)**m
            r=(a*a+7*t*t)//2;g=2*t*t;b=a//t;N=math.lcm(n,2);e=2
            assert 2*t*t+4*((a*a-t*t)//2)+b*b*2*t*t==(2*a)**2
        else:
            q,p=row['q'],row['p'];a=q**m
            assert (q-1)%p==0
            r=p*p+(a*a-1)//p;g=e=p;b=a;N=p*q
            assert p+p*p*((a*a-1)//p)+a*a*(p*(p-1))==(p*a)**2
        assert (r,g,b,N,e)==(row['rank'],row['invertibles'],row['dmax'],row['N'],row['invertible_exponent'])
        expected=check(r,g,b,N,e)
        assert all(row[k]==v for k,v in expected.items())
        assert expected['B1001'] and expected['B1006']
    out=dict(saved_fiber_records=len(rows),max_power=max(r['m'] for r in rows),
             A13_commuting_triple_sectors=[dict(parity=list(k),count=v) for k,v in sorted(sectors.items())],
             all_saved_exact_checks=True,rank_formula='(64^m+7*52^m)/2 for every m>=1 follows from the independently enumerated 8 parity sectors',
             limits='Largest dimensions and invertible groups for arbitrary m use the case derivations in fiber_derivations.txt; huge groups are not enumerated.')
    path=ROOT/'results/groups.jsonl'
    if path.exists():
        actual={x['id']:x for x in map(json.loads,path.read_text().splitlines())}
        if 'Double_FiberA13_m2' in actual:
            a=actual['Double_FiberA13_m2']
            assert (a['rank'],a['invertibles'],a['dmax'],a['fs_exponent'])==(11512,32,100,20)
            out['GAP_fiber_m2']='rank=11512, g=32, b=100, N=20 independently computed'
    (ROOT/'results/fiber_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print('fiber records verified',len(rows),'max power',out['max_power'])

if __name__=='__main__':main()
