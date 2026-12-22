"""A177. Exact upper bound by quadratic forms on one puncture per translate.
The contact matrices here are physical, not their kinetic lower bounds."""
from fractions import Fraction as Q
from pathlib import Path
from itertools import product
import measure,json
measure.begin()
R=json.loads(Path('results/r9_rows.json').read_bytes())
A,B,h,r=Q(17,26),Q(7,26),Q(1,2),Q(9,14)
assert A*A+B*B==2*h*h==Q(1,2)
assert 12*A-5*B==5*A+12*B==13*h
M=[]
for diag in R['lock']['diags']:
    m=[[Q(d)*int(i==j) for i in range(4)] for j,d in enumerate(diag)]
    for i,j,x in R['lock']['links']:m[i][j]=m[j][i]=Q(x)
    M.append(m)
def action(m,z):return [sum(a*b for a,b in zip(row,z)) for row in m]
def quadratic(m,z):return sum(x*y for x,y in zip(z,action(m,z)))
opened=(1,A,B,r)
blocked=(1,h,h,0)
def joint(j):
    return [(blocked if j==3 else opened)[i]*(blocked if i==3 else opened)[j] for i in range(4)]
for j in range(4):assert action(M[j],joint(j))==[0]*4
assert action(M[3],blocked)==[0]*4
lam=M[0][3][3]
assert (M[1][3][3]+M[2][3][3])/2<=lam==Q(35,234)
# Read the first four gate lists and verify each split joins consecutive
# groups or remains internal to a group. The fields in the last stage
# are complementary along three possible target axes.
assert R['program_scale']==8
for g,p in enumerate(R['program'][:4]):
    start=24+22*g
    group={18+g:0,19+g:4}
    for k in range(22):group[start+k]=1 if k<2 else 2 if k<16 else 3
    fields={}
    for i,q,V,h0 in p['fields']:fields.setdefault(i,(q,V,h0))
    for abcz in product(range(2),repeat=4):
        controls=dict(zip([11,g+5 if g else 0,g+1,g+7],abcz))
        # Scalar parts before the target projection. On the two outcomes
        # of a target splitter their squared lengths sum to the input norm.
        y={18+g:Q(1)}
        mass=[Q(0)]*3
        cost=[Q(0)]*3
        for j,row in enumerate(p['rows'][:-1]):
            dest=[x for x,w in row if x not in y]
            assert len(dest)==2
            t=group[dest[0]]
            assert all(group[x]==t for x in dest)
            inputs=[(x,Q(w)) for x,w in row if x in y]
            assert all(group[x] in (t,t-1) for x,w in inputs)
            z=-sum(y[x]*w for x,w in inputs)
            cost[t-1]+=sum(y[x]*w for x,w in inputs if group[x]==t-1)**2
            assert {fields[x][-1] for x in dest}=={-1,1}
            for x,w in row:
                if x in dest:
                    q,V,sign=fields[x]
                    if t==3:
                        assert q==g+6 and Q(w)==1
                        y[x]=z
                        mass[t-1]+=Q(1,2)*z*z
                    else:
                        assert V=='Z'
                        y[x]=z/Q(w) if sign==(-1)**controls[q] else Q(0)
                        mass[t-1]+=y[x]**2
        assert cost==[1,1,1] and mass==[1,Q(41,16),1]
        assert all(group[x]==3 or (x==19+g and abs(Q(w))==1) for x,w in p['rows'][-1])
# Condition on the other sites of the ring except the one with inward
# direction 0. Its holding to free weight ratio before adding the center
# is at least r^2. This blocks the fourth crossing and all later motion.
q=r*r
resistance=[(1+q if j>=4 else 1)/(lam*q**j) for j in range(1,7)]+[(1+q)/(8*q**6)]*16
f=[sum(resistance[k:])/sum(resistance) for k in range(23)]
assert f[0]==1 and f[-1]==0
for j in range(6):
    u,v=f[j:j+2]
    cost=[quadratic(M[b],[a*(v if k==3 else u) for k,a in enumerate(joint(b))]) for b in range(4)]
    assert cost[0]==lam*q*(v-u)**2 and cost[3]==0 and cost[1]+cost[2]<=cost[0]/2
C=[];W=[]
for k in range(7):
    mass=Q(3,2)*sum(q**j*f[j]**2 for j in range(min(6,k+1)))
    cost=lam*sum(q**j*(f[j]-f[j-1])**2 for j in range(1,k+1))
    if k==6:
        mass+=q**6*sum(w*f[6+4*j+a]**2 for j in range(4) for a,w in enumerate((1,1,Q(41,16),1)))
        cost+=8*q**6*sum((f[j]-f[j-1])**2 for j in range(7,23))
    C.append(cost);W.append(mass)
ratios=[C[j]/W[j] if j<=3 else (C[j]+q*C[3])/(W[j]+q*W[3]) for j in range(7)]
assert max(ratios)==ratios[6]
assert sum(sum(w)!=1 for w in product((0,1),repeat=3))==5
den=1//max(ratios)
print('inward hold ratio lower bound',q,'diagonal upper bound',lam)
print('four stage costs, three private masses, 64 sectors checked')
print('inverse ratio floors', [1//v if v else 'infinite' for v in ratios])
print('A177 gap <= J /',den)
Path('results/r9_upper.json').write_text(json.dumps(dict(diagonal=lam,profile=f,
    costs=C,masses=W,ratios=ratios,denominator=den),indent=1,default=str)+'\n')
