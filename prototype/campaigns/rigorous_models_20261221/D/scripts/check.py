"""Independent verifier of results/cell.json. Never imports the builder."""
import budget
import json
from collections import defaultdict,Counter
from itertools import product
from identity import L, N, F, I, O, D, d, dual, mul, add, out, total

cell = json.load(open('results/cell.json'))
blocks = {}
tests = defaultdict(list)
for kind,t,*op in cell['path']:
    if kind=='block':
        block = op[0]
        blocks[block] = []
    if kind in ('controlled','frame'):
        blocks[block].append([kind,*op])
    if kind=='test': tests[block].append(op)

# Independently derive the gate matrices: digits 0..2 are rho colours,
# 3 is the invertible in the 4x4. For T=1, input has already been +1 shifted.
four = [3,4,5,0]
mix = {'F4':[[F[3,3,3,3,x,y] for y in four] for x in four],
       'F3':[[F[3,3,3,4,3+(x-1)%3,3+y] if max(x,y)<3 else
              (I if x==y else O) for y in range(4)] for x in range(4)]}
for rows in mix.values():
    for i,j in product(range(4),repeat=2):
        assert rows[i][j]==rows[j][i]
        assert total(mul(rows[i][k],rows[k][j]) for k in range(4))==(I if i==j else O)

def perm(desc):
    p = list(range(4))
    for swap in desc.split():
        i,j = map(int,swap)
        p[i],p[j] = p[j],p[i]
    assert all(p[p[i]]==i for i in range(4))
    return p

def apply(circuit,row):
    states = [(row.copy(),I)]
    for step in circuit:
        if step[0]=='frame':
            _,w,rot = step
            for r,_ in states: r[w] = perm_cache[rot][r[w]]
            continue
        _,c,cond,w,rot = step
        new = []
        for r,a in states:
            if str(r[c]) not in cond:
                new.append((r,a))
            elif rot in mix:
                for k,f in enumerate(mix[rot][r[w]]):
                    if f!=O:
                        new.append((dict(r,**{w:k}),mul(a,f)))
            else:
                r[w] = perm_cache[rot][r[w]]
                new.append((r,a))
        states = new
    return states

perm_cache = {step[-1]:perm(step[-1]) for gates in blocks.values()
              for step in gates if step[-1] not in mix}
for gates in blocks.values():
    for op in gates:
        assert op[-2][0]=='b'
        if op[0]=='controlled':
            assert op[1]!=op[-2]
            if op[1][0]=='a':
                predicate = set(map(int,op[2]))
                read = [int(x in predicate) for x in range(4)]
                if op[1][-1]=='c': assert read[0]==read[3]
                else: assert read[0:2]==read[2:4]

def put(r,w,label):
    r[w+'c'],r[w+'f'] = label%3,label//3

def get(r,w):
    c,l = r[w+'c'],r[w+'f']
    assert c<3 and l<2, (r,w)
    return c+3*l

def resid(a,b,x):
    return 3*(x//3)+(x-a+(b if a>=3 else -b))%3

def corner():
    assert set(map(tuple,tests['anchor'])) == {
        (f'b{i}'+wire,ok) for i in L for wire,ok in [('c','012'),('f','01')]}
    assert tests['corner']==[['b0f','02']]
    ops = blocks['corner']
    when = next(v[1] for v in cell['path'] if v[0]=='test' and v[2:] == ['b0f','02'])
    cut = 0
    for op in cell['path']:
        if op[0]=='test' and op[1]==when: break
        cut += op[0] in ('controlled','frame')
    n = 0
    for h,b,e in product(L,repeat=3):
        r = {}
        for w,label in zip(['b5','a0','b0'],[h,b,dual[e]]): put(r,w,label)
        [(at,amp)] = apply(ops[:cut],r)
        assert amp==I and (at['b0f'] in (0,2)) == ((h,b,e) in N)
        [(end,amp)] = apply(ops,r)
        put(r,'b0',resid(h,b,e))
        assert amp==I and end==r
        n += (h,b,e) in N
    print('corner: 216, accepted',n,'rejected',216-n)

def moves():
    for j in range(4):
        key = f'move{j}'
        ops = blocks[key]
        bw = f'b{j-1}' if j else 'a0'
        cw,xw,zw = f'a{j+1}',f'b{j}',f'b{j+1}'
        n = good = entries = 0
        for a,b,c,z,e in product(L,repeat=5):
            r = {}
            put(r,'b5',a)
            put(r,bw,b)
            put(r,cw,c if j%2 else dual[c])
            put(r,xw,resid(a,b,e))
            put(r,zw,dual[z] if j%2 else z)
            checked = defaultdict(lambda:O)
            for end,value in apply(ops,r):
                f = get(end,xw)
                assert get(end,zw)==resid(a,f,z), (j,a,b,c,z,e,f,end)
                exp = r.copy()
                if j: put(exp,bw,3*(b//3)+(b+(c if b<3 else -c))%3)
                put(exp,xw,f)
                put(exp,zw,resid(a,f,z))
                assert exp==end
                checked[f] = add(checked[f],value)
            n += 1
            if (a,b,e) in N and (e,c,z) in N:
                good += 1
                for f in L:
                    assert checked[f] == F.get((a,b,c,z,e,f),O), (j,a,b,c,z,e,f,checked[f])
                    entries += checked[f]!=O
            else:
                assert all(not ((b,c,f) in N and (a,f,z) in N) or v==O for f,v in checked.items())
        print(key,'clean columns',n,'good',good,'F entries',entries)

def digon():
    assert tests['digon']==[[w,'0'] for w in ('b3c','b3f','b4c','b4f')]+[
        ['b5c','uniform'],['b5f','dim']]
    ops = blocks['digon'][::-1]
    for c in L:
        coeff = defaultdict(lambda:O)
        for h in L:
            r = {}
            for w,label in zip(['b5','a5','b3','b4'],[h,dual[c],0,0]): put(r,w,label)
            for end,amp in apply(ops,r):
                assert get(end,'b5')==h and get(end,'a5')==dual[c]
                b = get(end,'b3')
                x = next(x for x in L if resid(h,b,x)==get(end,'b4'))
                coeff[h,b,x] = add(coeff[h,b,x],mul(amp,D[h]))
        for h,b,x in product(L,repeat=3):
            want = mul(D[h],F.get((h,b,c,h,x,0),O))
            assert coeff[h,b,x]==want, (c,h,b,x,coeff[h,b,x],want)
            if want!=O:
                assert b==dual[c] and h in out[x,c]
                assert mul(mul(want,want),D[c])==mul(D[h],D[x])
        print('inverse digon',c,'clean, nonzero',sum(v!=O for v in coeff.values()))

if __name__=='__main__':
    corner()
    moves()
    digon()
