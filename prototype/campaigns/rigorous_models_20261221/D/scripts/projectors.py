"""D17. Re-express D14 as real, individually minimized pair projectors.
Check the exact circuit substitutions and the comparison tree constants.
"""
import budget
import json
from collections import Counter
from itertools import product
from fractions import Fraction as Q
from math import prod, isqrt

path = json.load(open('results/cell.json'))['path']
ops = [[kind,*args] for kind,_,*args in path if kind in ('controlled','frame','test')]
gates = []
tests = []
program = []

def decode(s):
    p = list(range(4))
    for a,b in (map(int,u) for u in s.split()):
        p[a],p[b] = p[b],p[a]
    return p

def gate(c,p,k,U):
    assert c!=k
    if isinstance(U,list): assert sorted(U)==list(range(4))
    gates.append((c,p,k,U))
    program.append(['gate',len(gates),c,p,k,U])

substitutions = 0
j = 0
while j<len(ops):
    kind,*args = ops[j]
    j += 1
    if kind=='test':
        tests.append((len(gates),*args))
        program.append(['test',len(gates),*args])
    elif kind=='controlled':
        c,p,k,b = args
        gate(c,p,k,b if b in ('F3','F4') else decode(b))
    else:
        k,s = args
        triple = ops[j:j+3]
        if len(triple)==3 and all(r[0]=='controlled' for r in triple) and (
                [r[2] for r in triple]==['03','1','2']
                and all(r[3]==k and r[1]==triple[0][1] for r in triple)):
            perms = [[decode(r[4])[a] for a in decode(s)] for r in triple]
            assert perms[0]==list(range(4))
            for r,u in zip(triple[1:],perms[1:]):
                gate(r[1],r[2],k,u)
            # Replay on every digit pair, including both spare digits.
            for control,x in product(range(4),repeat=2):
                old,new = decode(s)[x],x
                for _,_,mask,_,p in triple:
                    if str(control) in mask: old=decode(p)[old]
                for _,mask,_,p in gates[-2:]:
                    if str(control) in mask: new=p[new]
                assert old==new
            substitutions += 1
            j += 3
        else:
            program.append(['frame',len(gates),k,s])

n = len(gates)
print('gates',n,'ternary substitutions',substitutions,'tests after',Counter(i for i,*_ in tests))
assert sum(u in ('F4','F3') for *_,u in gates)==9
with open('results/projectors.json','w') as f: json.dump(program,f,indent=1)

def s(j): return f's{j}'
def p(j): return f'p{j}'
def q(j): return f'q{j}'
def marker(j): return f'm{j}'
def position(i):
    return marker(2) if i==0 else s(n) if i==n else q(i)
pairs=set()
def edge(a,b): pairs.add(tuple(sorted([a,b])))
for j in range(3):
    edge(marker(j),f'owner{j}')
    edge(marker(j),marker(j+1) if j<2 else p(1))
for i,(c,_,k,_) in enumerate(gates,1):
    edge(s(i),c)
    edge(s(i),k)
    if i<n:
        edge(p(i),q(i))
        edge(p(i),s(i))
        edge(q(i),s(i))
        edge(q(i),s(n) if i+1==n else p(i+1))
for j,w,_ in tests: edge(position(j),w)
print('sites',3*n+8,'distinct pairs',len(pairs))

# Verify the local code including the empty-flag obstruction on two successive
# triples. No growing Cartesian product of cells or diagonalization.
def local(t):
    a,b,y = t
    return (a+b in ['RR','UR','LR','FF','LU','LL'] and
            (('F' not in (a,b)) if y=='0' else (a in 'LF' and b in 'RF')))
words = [''.join(t) for t in product('LRUF','LRUF','0axb') if local(t)]
assert set(words)=={'RR0','UR0','LR0','LU0','LL0'}|{r+y for r in ('LR','FF') for y in 'axb'}
assert not local('FF0')
valid = [t for t in words if t!='LR0']
blocks = [(t,r) for t in valid for r in valid if t[1]+r[0] in ('RR','FR','UR','LU','LL','LF')]
assert set(blocks)=={(t,'RR0') for t in valid if t!='LL0'}|{('LL0',r) for r in valid if r!='RR0'}
print('diagonal words',words,'two-triple legal blocks',len(blocks))

# Parent list of a spanning tree. The first element is the root.
parent = [-1,0,1,2,3,4]
at = {0:5}
for i in range(1,n):
    t = len(parent)
    parent.extend(t+j for j in (-1,0,1,1,1,4,4,3))
    at[i] = t+7
parent.extend([len(parent)-1,len(parent),len(parent)])
at[n] = len(parent)-1
M = len(parent)
z = [Q(1,9**min(i,5)) for i in range(M)]
rho = sum(z)-1
T = [sum(z[l:]) for l in (1,3,5)]
beta = 2*sum(T)/(1+rho)
assert rho<1 and beta<1
h = prod(1+sum(T)-x for x in T)
adj = [[] for _ in parent]
for i in range(1,M):
    assert 0<=parent[i]<i
    adj[parent[i]].append(i)
    adj[i].append(parent[i])
def cost(t,read=True):
    total = Q(0)
    stack = [(t,None,Q(1)/z[t] if read else Q(0))]
    while stack:
        x,prev,r = stack.pop()
        total += z[x]*r
        for y in adj[x]:
            if y!=prev:
                stack.append((y,x,r+1/z[max(x,y)]))
    return total
c = cost(0,False)
dests = sorted({at[i] for i,_,_ in tests})
costs = [cost(t) for t in dests]
D0 = max(costs[0],costs[2])+costs[1]
G,B = c/(1-beta),c/(1-2*rho/(1+rho))
X,Y = h*D0,12*(h-1)*B
def ceil(x): return -(-x.numerator//x.denominator)
k = isqrt(ceil(X*Y))
k += k*k<X*Y
bound = 6*(G+X+Y+2*k)
for var in 'M rho T beta c h dests costs D0 G B X Y k bound'.split():
    print(var,globals()[var])
print('uniform gap >= J /',ceil(bound))
