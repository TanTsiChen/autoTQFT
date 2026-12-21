"""Offline cross-check of exports, independent cut sums, coverage, handoff and resources."""
import measure
measure.begin()
import json,csv,re
from collections import Counter
from fractions import Fraction as F
from itertools import product,combinations,zip_longest
from math import prod,ceil
from pathlib import Path
out=Path('results')
def data(name):
    return json.loads((out/f'r4_{name}.json').read_bytes())
def log(name):
    return (out/f'r4_{name}.log').read_text()
def audit_docs():
    message=Path('final_message.md').read_text()
    cards=Path('CARDS.md').read_text()
    assertions=re.findall(r'^A(\d\d) (ALIVE|DEAD|KNOWN) ',message,re.M)
    nums=[int(n) for n,v in assertions]
    assert len(nums)>=79 and nums==list(range(1,len(nums)+1))
    assert set(nums)=={16}|{int(n) for n in re.findall(r'^\| A(\d\d) \|',cards,re.M)}
    assert len(message)<4000
    for n,v in assertions:
        if n=='16':
            assert '**'+v in cards.split('## A16.')[1]
        else:
            rows=[l for l in cards.splitlines() if l.startswith('| A'+n+' |')]
            assert len(rows)==1 and '**'+v in rows[0],n
    for title in ('MODEL','CARDS','FLAGSHIP_A23','FLAGSHIP_A21','WALK_STABILITY','NOVELTY_A23','THEOREMS'):
        src=Path(title+'.md').read_text()
        for a,b in [(r'\(',r'\)'),(r'\[',r'\]')]:assert src.count(a)==src.count(b),title
        for path in re.findall(r'\]\(([^)]+)\)',src):
            if path.startswith(('http:', 'https:', '#')):continue
            assert Path(path.split('#')[0]).is_file(),(title,path)
        if title.startswith(('FLAGSHIP','WALK','NOVELTY')):
            previous=None
            for row in src.splitlines():
                if not row.startswith('|'):
                    previous=None
                    continue
                assert row.endswith('|') and previous in (None,row.count('|')),(title,row)
                previous=row.count('|')
    for val in (2971184,39456,69335,9486,70866371,1119353):
        assert str(val) in message and str(val) in Path('MODEL.md').read_text()
    for val in (64155915,127649184,70866371):
        for file in ['FLAGSHIP_A23','MODEL']:
            assert str(val) in Path(file+'.md').read_text()
    print('verified links,',len(assertions),'cards and',len(message),'handoff characters')
def sources():
    status={'arxiv':Counter(),'alex':Counter()}
    for s in ('search','more','last','supplement','focus'):
        rows=log(s).splitlines()
        for left,right in zip(rows,rows[1:]):
            kind='arxiv' if ' https://export.arxiv.org/api/query?' in left else 'alex' if ' https://api.openalex.org/works?' in left else ''
            if not kind:continue
            event='ok' if right.startswith('total ') else '429' if '429' in right else 'timeout' if 'timed out' in right else 'unknown'
            status[kind][event]+=1
    assert status['arxiv']=={'429':16,'timeout':7,'ok':16},status
    assert len(re.findall('^http://arxiv.org/abs/',log('supplement'),re.M))==5
    assert len(re.findall('^http://arxiv.org/abs/',log('focus'),re.M))==3
    assert status['alex']=={'429':6,'ok':9},status
    print('query coverage',status)
def tree_check(entry,parent,w,locks,readouts,a,W,cost,bound,resist=None):
    # Cut each edge once. Sum the mass on the side away from the readout.
    z=[weight**2 for weight in w]
    n=len(z)
    assert n==entry['n']==len(parent)
    assert parent[0]==-1 and all(0<=parent[j]<j for j in range(1,n))
    mass=z[:]
    for j in reversed(range(1,n)):
        mass[parent[j]]+=mass[j]
    m=mass[0]
    if resist is None:resist=[F(1)]*n
    else:assert list(map(F,entry['R']))==resist
    c=sum(mass[j]*resist[j]/z[j] for j in range(1,n))
    def load(y):
        v=c
        while y:
            v+=(m-2*mass[y])*resist[y]/z[y]
            y=parent[y]
        return v
    d=[load(k)+m/z[k] if type(k)==int else 2*load(k[0])+2*load(k[1])+m/z[k[0]] for k in readouts]
    t=[sum(z[j:]) for j in locks]
    beta=2*sum(t)/m
    assert beta<1 and m<2 and list(map(F,entry['d']))==d
    D=cost(d)
    h=prod(1+sum(t)-v for v in t)
    B=c*m/(2-m)
    G=c/(1-beta)
    X=h*D
    Y=6*(h-1)*W*B
    for k,val in dict(c=c,beta=beta,rho=m-1,B=B,G=G,D=D,W=W,a=a,X=X,Y=Y,inv_availability=h).items():
        assert F(entry[k])==val,(k,entry[k],val)
    r=(F(entry['C'])-X-Y)/2
    assert r.denominator==1 and (r-1)**2<X*Y<=r*r
    v=G+a*(X+Y+2*r)
    assert v==F(entry['inverse']) and ceil(v)==bound==entry['bound']
def gaps():
    def weights(n,inv):
        w=[F(1)]
        for k in inv:w.append(w[-1]/k)
        return w+[w[-1]]*(n-len(w))
    def tree(n,starts=()):
        return [4 if k in starts else k-1 for k in range(n)]
    def fibcost(d):return max(d[:2])+sum(d[2:])
    for label,n,old,new in (('A23',63,792620,256074),('A43',57,11550824,2971184),
                ('A54x2',60,12285354,3274767),('A54x4',63,13029269,3597845)):
        for suffix,h,den in (('',3,old),('+A46',1,new)):
            guard=label=='A23'
            tree_check(data('gap')[label+suffix],tree(n,(9,) if guard else ()),weights(n,(3,3,3,h)),
                       (1,2,4),[4,n-1]+([8] if guard else []),1 if guard else 18,2 if guard else 1,fibcost,den)
    assert 2000*2971184<6198584664
    tree_check(data('small_gap')['(3, 3, 2, 1)'],tree(33,(6,)),weights(33,(3,3,2,1)),
               (1,2,4),[4,32,5],1,2,fibcost,69335)
    for label,n,old,new in (('A53',39,4904028,1119353),('A21',45,4704524,1426186)):
        for suffix,stem,den in (('',(3,3,3,3),old),('_fast',(3,3,2,1),new)):
            tree_check(data('tetra_gap')[label+suffix],tree(n,(30,39)),weights(n,stem),(1,2,4),
                     [29,29,(4,38)]+([(4,44)] if n==45 else []),4 if n==45 else F(16,3),10 if n==45 else 6,sum,den)
    p=tree(6)
    for i in range(34):p.extend(6+8*i+j for j in (-1,0,1,1,1,4,4,3))
    p.extend((277,278,278))
    m=data('wall')
    tree_check(m,p,weights(281,(3,)*4),(1,3,5),[5,280],18,1,fibcost,46784883)
    assert 3*m['bound']==m['physical_bound']==140354649 and 6*m['bound']==280709298
    assert 2*sum(map(F,m['tail']))==F(3316,6561)
    # Weight the tree edges by identifying their child states, without
    # materializing any paths or using the original rate generator.
    for label,N,den in [('A64',35,64155915),('A70',35,127649184),('A74',31,70866371)]:
        ratios=(4,4,3,1,1) if N==31 else (3,3,3,3,1)
        M=8*N+1
        par=tree(M)
        w=weights(M,ratios)
        resistance=[F(1)]+[F(1,1)+(w[j]/w[j-1])**2 if label!='A64' else F(1) for j in range(1,M)]
        for j in range(6,M):
            i,v=divmod(j-6,8)
            last=(i+1==N)
            word=('axb' if last else 'uaxbcxbl')[v]
            if word in 'xb':
                par[j]=j-(1 if word=='x' else 2)
                mul=F(1,2) if label=='A64' else F(1)
                special=N==31 and i in (3,10,17,24)
                resistance[j]=mul*((32 if special else 8) if word=='x' else (10 if special else 5))
            if word=='c':par[j]=j-3
            if word=='l':par[j]=j-4
        m=data('weighted')[label]
        tree_check(m,par,w,(1,3,5),[5,M-1],18,1,fibcost,den,resistance)
        print(label,'edge cut bound',den,'raw',2*sum(map(F,m['tail'])))
    print('independent edge-cut sums passed for 17 gap estimates')
def labels(loc):
    return ['c'+str(j) for j in dict.fromkeys(i//3 for i in loc)]
def compare_program(spec,base):
    """Compare each emitted data contact with the original unphased A43/A53.

    Undo the signed A44 phase by coefficientwise rational arithmetic, without
    loading a conversion routine or any of the intermediate 23/18-site files.
    """
    ref=json.loads((out/f'r3_{base}_terms.json').read_bytes())
    assert spec['dimensions']==ref['dimensions'] and spec['clock']==ref['clock']
    def active(h):
        return [r for r in h['entries'] if r['kind'] in
                ('ends','forward','hop','test','single','return')]
    before,after=active(ref),active(spec)
    assert len(before)==len(after)
    n=0
    for u,v in zip(before,after):
        if u['kind']!='hop':
            assert u==v
            continue
        assert v['kind']=='forward' and v['support']==u['support'] and v['uv']==u['uv']
        assert v['matrix'].keys()==u['D'].keys()
        for k,(re0,im0) in u['D'].items():
            re,im=v['matrix'][k]
            for a,b,c,d in zip_longest(re0,im0,re,im,fillvalue='0'):
                # D = (-1 + i) times the stored forward coefficient.
                assert F(a)==-F(c)-F(d) and F(b)==F(c)-F(d)
        n+=1
    assert n==(70 if base=='a43' else 34)
    return n
def export(name,clock,order,pairs,inv):
    spec=data(name)
    tet=name.startswith('tetra')
    coords=spec['triangle_offsets']
    assert coords==[[0,0],[1,0],[1,1] if tet else [0,1]]
    levels=spec['clock']
    assert levels==[list(range(3*j,3*j+3)) for j in range(clock)]
    assert max(spec['dimensions'].values())<=4
    contacts=set()
    mesh=Counter()
    transitions={}
    read=Counter()
    keys=Counter()
    charge=Counter()
    guard=[]
    def decode(j):
        return (j[2:],*coords[int(j[1])]) if j.startswith('R') else (j,0,0)
    for t in spec['entries']:
        sites=t['support']
        kind=t['kind']
        assert len(sites)==len(set(sites))<=order
        if len(sites)==2:
            (a,x,y),(b,u,v)=map(decode,sites)
            contacts.add(min((a,b,x-u,y-v),(b,a,u-x,v-y)))
        if kind=='scalar':
            if F(t['factor'])==3:guard.append(t)
            else:charge[()]+=F(t['factor'])
        elif kind=='blocked_hop' or any(s.startswith('R') for s in sites):
            assert all(s.startswith('R') for s in sites)
            guard.append(t)
        elif kind=='density':
            ids=tuple(sorted(int(s[1:]) for s in sites))
            assert t['levels']==[levels[int(s[1:])] for s in sites]
            charge[ids]+=F(t['factor'])
        elif kind=='test':
            loc=t.get('level',t.get('location'))
            assert sites[0]==labels((loc,))[0]
            read[loc]+=1
        elif kind=='forward':
            a,b=t['uv']
            assert sites[:len(labels((a,b)))]==labels((a,b))
            mesh[a,b]+=1
        elif kind in ('transfer','return'):
            (a,empty),(blank,b)=t['joint']
            assert sites==labels((a,b)) and empty==blank==-1
            if kind=='return':
                assert tet and (a,b)==(38,4)
                continue
            assert F(t['ratio'])==F(1,inv[2] if b==3 else 1)
            assert b not in transitions
            transitions[b]=a
        else:
            assert kind in ('ends','single')
            a,b=t['levels'] if kind=='ends' else t['uv']
            assert sites[:len(labels((a,b)))]==labels((a,b))
            if kind=='ends':keys[a,b]=2
            assert b not in transitions
            transitions[b]=a
        for attr in ('matrix','failure'):
            if attr not in t:continue
            dim=prod(spec['dimensions'][j] for j in sites if j in spec['dimensions'])
            for xy,poly in t[attr].items():
                assert all(0<=int(k)<dim for k in xy.split(','))
                assert len(poly)==2 and all(len(p)<=(1 if tet else 4) for p in poly)
                for row in poly:list(map(F,row))
    assert keys==mesh
    assert read==({29:2} if tet else {4:6,5:1,32:3} if clock==11 else {4:6,56:3})
    if clock!=11:
        count=compare_program(spec,'a53' if tet else 'a43')
        print(name,count,'signed matrices and all readouts match the unphased program after undoing A44')
    fork=[30] if tet else [6] if clock==11 else []
    assert transitions=={j:4 if j in fork else j-1 for j in range(1,clock*3) if j not in (1,2,4)}
    if pairs:assert len(contacts)==pairs,(name,len(contacts))
    else:assert sum(len(t['support'])==3 for t in spec['entries'])==27
    sparse='sparse' in name
    assert charge[()]==(F(1,48) if sparse else 1)
    assert all(charge[j,]==-charge[()] for j in range(clock))
    marks=(0,1,3,6,9,12,15,18)
    sparse_pairs=set(combinations(marks,2))
    for a,b in zip((2,5,8,11,14,17),(5,8,11,14,17,19)):
        sparse_pairs.update(combinations(range(a,b),2))
    assert len(sparse_pairs)==44
    for j in combinations(range(clock),2):
        assert charge[j]==(int(j in sparse_pairs) if sparse else 2)
    # Verify the expanded blocking polynomial even for multiple occupation.
    for vals in product(range(2),repeat=4):
        selected=dict(zip(('R0c0','R1c0','R2c0','R2c1'),vals))
        outcomes={'R0c0':[0],'R1c0':[0,1],'R2c0':[0,1,2],'R2c1':[3]}
        diag=0
        coeff=Counter()
        for row in guard:
            move=row['kind']=='blocked_hop'
            sites=row['support'][int(move):]
            assert row['levels']==[outcomes[k] for k in sites]
            if not all(selected[k] for k in sites):continue
            if move:
                j=int(row['support'][0][1])
                b=(1,2,4)[j]
                assert row['uv']==[b-1,b] and row['support'][0]=='R'+str(j)+'c'+str(b//3)
                assert F(row['ratio'])==F(1,inv[b-1])
                coeff[j]+=F(row['factor'])
            else:diag+=F(row['factor'])
        counts=(vals[0],vals[1],vals[2]+vals[3])
        D=[2-sum(vals)+n for n in counts]
        assert all(coeff[j]==1-D[j] for j in range(3))
        assert diag==sum(3*r*(r-1)//2 for r in D)
        assert diag+sum(min(F(0),(1-r)*(1+F(1,inv[j]**2))) for r,j in zip(D,(0,1,3)))>=D.count(2)
    print(name,clock,'clock sites,',len(contacts),'distinct pairs, body order',order,'all prefix counts checked')
def resources():
    stats={}
    for r in csv.DictReader((out/'r4_replay.tsv').read_text().splitlines(),delimiter='\t'):
        name=r['script']
        if name=='r4_audit':continue
        assert r['python_status']==(out/(name+'.exit')).read_text().strip()=='0'
        status=(out/(name+'.time')).read_text()
        assert r['timer_status']=='0' or 'kern.clockrate: Operation not permitted' in status
        stat=json.loads(next(s for s in status.splitlines() if s.startswith('{"script":')))
        assert stat['script']==['scripts/'+name+'.py']
        assert stat['wall_seconds']<900
        assert stat['self_peak_rss_bytes']+stat['child_peak_rss_bytes']<1500000000
        stats[name]=stat
    for name in ('index weights data gap lock route patch small wall pairs tetra affine resist '
                 'perm planes switch decode weighted rigid_explore angles sweep supplement article focus').split():
        assert 'r4_'+name in stats
    size=sum(p.stat().st_size for p in Path('.').rglob('*') if p.is_file())
    assert size<2_000_000_000
    print('previous measured jobs',len(stats),'max RSS sum',max(b['self_peak_rss_bytes']+b['child_peak_rss_bytes'] for b in stats.values()),'longest seconds',max(b['wall_seconds'] for b in stats.values()),'workspace bytes',size)
if __name__=='__main__':
    audit_docs()
    sources()
    gaps()
    export('fib22',19,2,239,[3,3,3,1])
    export('fib22_sparse',19,2,118,[3,3,3,1])
    export('fib14',11,3,None,[3,3,2,1])
    export('tetra17',13,2,113,[3,3,3,3])
    export('tetra17_fast',13,2,113,[3,3,2,1])
    m=data('fib110')
    assert Counter(r['strength'] for r in m['entries'])=={'1':152,'2':208,'10/9':4}
    assert len({tuple(sorted(r['support'])) for r in m['entries'] if len(r['support'])==2})==220
    for r in m['entries']:
        assert 1<=len(r['support'])<=2
        for coord,parts in r['factor'].items():
            i,j=map(int,coord.split(','))
            assert 0<=i<r['rows'] and 0<=j<4**len(r['support']) and not parts[1]
    m=data('fib98')
    assert len([x for x in m['basis'] if x[0] in 'kpqs'])==94
    assert Counter(r['strength'] for r in m['entries'])=={'1':136,'2':185,'10/9':1,'17/16':2}
    assert len({tuple(sorted(r['support'])) for r in m['entries'] if len(r['support'])==2})==196
    assert '249 wall positions' in log('switch')
    checks=log('decode').splitlines()
    assert 'read and checked all 324 projectors, including nine correct readouts' in checks
    assert 'all 253 wall projectors match the specification, six irrational projectors on five pairs' in checks
    assert '31 independent 32-column eliminations, 992 invertible pivots, 62 unitary arms' in checks
    assert 'all 31 decoded gates agree including each matched phase pair' in checks
    assert 'error forms checked for 27 ordinary forks and four identical special forks' in checks
    dets=next(row for row in checks if row.startswith('determinants after subtracting the two rates '))
    assert dict(re.findall(r"'(\d+/\d+)': (\d+)",dets))=={'11/64':'1','3/640':'2','3/16':'2','13/640':'4'}
    print('A74 independent decoder, phase pairs and nine joint sectors passed')
    assert '172 total' in log('rigid_explore') and 'additional row implications Counter({2: 60})' in log('rigid_explore')
    assert 'All path identities' in log('sweep') and '15 projections, 18 triangle' in log('sweep')
    for s in ('small','pairs','switch'):assert all(n in log(s) for n in ('1836','1221','322'))
    assert '13824' in log('affine') and '20736' in log('affine') and '14' in log('affine')
    assert '64' in log('data') and '1221' in log('data')
    resources()
    print('PASS')
