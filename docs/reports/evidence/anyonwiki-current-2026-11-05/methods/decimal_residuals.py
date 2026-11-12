"""Check reported coherence witnesses directly in rational boxes around source decimals.

This separate evaluator neither recognizes algebraic numbers nor calls the
category verifier. It checks selected reported counterexamples, not completeness.
"""
from pathlib import Path
from fractions import Fraction as Q
import hashlib,json,os,re,zipfile

BASE=Path(os.environ['ANYONWIKI_BASE_RUN'])
OUT=Path(os.environ['ANYONWIKI_RECHECK_RUN'])
ROOT=Path(os.environ['ANYONWIKI_DIR'])
EPS=Q(1,10**50)

def add(a,b):return a[0]+b[0],a[1]+b[1]
def neg(a):return -a[1],-a[0]
def mul(a,b):
    products=[x*y for x in a for y in b]
    return min(products),max(products)
def square(a):
    lo,hi=a
    return (Q(0) if lo<=0<=hi else min(lo*lo,hi*hi)),max(lo*lo,hi*hi)
def cinv(z):
    denominator=add(square(z[0]),square(z[1]))
    assert denominator[0]>0,'complex interval contains zero'
    reciprocal=(1/denominator[1],1/denominator[0])
    return mul(z[0],reciprocal),mul(neg(z[1]),reciprocal)
def cadd(z,w):return add(z[0],w[0]),add(z[1],w[1])
def cneg(z):return neg(z[0]),neg(z[1])
def cmul(z,w):return add(mul(z[0],w[0]),neg(mul(z[1],w[1]))),add(mul(z[0],w[1]),mul(z[1],w[0]))
ZERO=((Q(0),Q(0)),(Q(0),Q(0)))
ONE=((Q(1),Q(1)),(Q(0),Q(0)))

def bounds(row):
    re,im=map(Q,row)
    return (re-EPS,re+EPS),(im-EPS,im+EPS)

def compute(source,kind,labels):
    archive=ROOT/source['archive']
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==source['archive_sha256']
    with zipfile.ZipFile(archive) as zipped:
        support={tuple(row.split()) for row in zipped.read(source['files']['N']['archive_member']).decode().splitlines() if row.strip()}
        tables={}
        for name in ('F','R'):
            file=source['files'][name]
            if file is None:continue
            table={}
            for line in zipped.read(file['archive_member']).decode().splitlines():
                row=line.split()
                if row:table[tuple(row[:-2])]=bounds(row[-2:])
            tables[name]=table
    used={'F':set(),'R':set()}
    def F(a,b,c,d,e,f):
        if any(key not in support for key in ((a,b,e),(e,c,d),(b,c,f),(a,f,d))):return ZERO
        key=(a,b,c,d,e,f);used['F'].add(key)
        return tables['F'][key]
    def R(a,b,c):
        if (a,b,c) not in support:return ZERO
        key=(a,b,c);used['R'].add(key)
        return tables['R'][key]
    domain=list(map(str,range(1,source['rank']+1)))
    if kind in ('hexR','hexRinv'):
        a,b,c,d,e,g=labels
        def braid(x,y,z):
            if (x,y,z) not in support:return ZERO
            return R(x,y,z) if kind=='hexR' else cinv(R(y,x,z))
        lhs=cmul(cmul(braid(c,a,e),F(a,c,b,d,e,g)),braid(c,b,g))
        rhs=ZERO
        for f in domain:
            rhs=cadd(rhs,cmul(cmul(F(c,a,b,d,e,f),F(a,b,c,d,f,g)),braid(c,f,d)))
    elif kind=='pentagon':
        a,b,c,d,e,f,g,k,l=labels
        lhs=cmul(F(f,c,d,e,g,l),F(a,b,l,e,f,k));rhs=ZERO
        for h in domain:
            rhs=cadd(rhs,cmul(cmul(F(a,b,c,g,f,h),F(a,h,d,e,g,k)),F(b,c,d,k,h,l)))
    else:raise ValueError('unsupported witness orientation: '+kind)
    residual=cadd(lhs,cneg(rhs))
    distances=[lo if lo>0 else -hi if hi<0 else Q(0) for lo,hi in residual]
    bound=max(distances)
    readable=Q((bound*10**8).__floor__(),10**8)
    return {'id':source['id'],'equation':kind,'labels':labels,'source_archive_sha256':source['archive_sha256'],
            'component_input_radius':'1e-50','excludes_zero':bound>0,
            'absolute_residual_lower_bound':str(readable),
            'residual_box':[[str(x) for x in part] for part in residual],
            'used_coordinates':{name:['|'.join(key) for key in sorted(keys)] for name,keys in used.items()}}

def main():
    # Exact arithmetic controls cover a sign-changing real interval and i*i.
    assert mul((Q(-2),Q(3)),(Q(-4),Q(5)))==(Q(-12),Q(15))
    I=((Q(0),Q(0)),(Q(1),Q(1)))
    assert cmul(I,I)==cneg(ONE)
    assert cinv(I)==cneg(I)
    assert square((Q(-2),Q(3)))==(Q(0),Q(9))
    inventory=json.loads((BASE/'inventory.json').read_text())
    sources={r['id']:r for r in inventory['records']}
    control=compute(sources['FR_2_1_0_2__cat_1_1_1'],'hexR',['2','2','2','2','1','1'])
    assert not control['excludes_zero'],control
    inverse_control=compute(sources['FR_2_1_0_2__cat_1_1_1'],'hexRinv',['2','2','2','2','1','1'])
    assert not inverse_control['excludes_zero'],inverse_control
    rows=[]
    for position in json.loads((OUT/'results.json').read_text())['positions']:
        if position['outcome']!='DISPROVED':continue
        witness=next(c['detail'] for c in position['checks'] if c['outcome']=='DISPROVED')
        match=re.fullmatch(r'(hexR|hexRinv|pentagon) \(([^)]+)\)',witness)
        if match is None:raise ValueError('unhandled original witness: '+witness)
        labels=re.findall(r'\d+',match[2])
        result=compute(sources[position['id']],match[1],labels)
        assert result['excludes_zero'],result
        rows.append(result)
    output={'scope':'Selected coherence witnesses, evaluated over exact rational component boxes around the original printed source. No algebraic reconstruction or category nonexistence inference.',
            'positive_control':control,'inverse_positive_control':inverse_control,'counterexamples':rows}
    with (OUT/'decimal-witnesses.json').open('x') as stream:json.dump(output,stream,separators=(',',':'))
    print(json.dumps({'witnesses':len(rows),'all_exclude_zero':all(r['excludes_zero'] for r in rows)}),flush=True)

if __name__=='__main__':main()
