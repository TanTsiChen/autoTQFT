"""D14. Emit an exact symbolic Hamiltonian (one primitive cell)."""
import budget
import json
from collections import Counter

# A wire is b0,...,b5 (boundary) or a0,...,a5 (external), followed by
# c (colour) or f (flag). Read exterior colours 3 as 0; spare bits ignored.
ops = []
def mark(name):
    ops.append(['block',name])

def step(control,levels,target,action):
    assert target != control and target.startswith('b')
    ops.append(['controlled',control,levels,target,action])

def test(w,ok):
    ops.append(['test',w,ok])

def bit(w,control,v=1):
    step(control,'13' if v else '02',w,'01 23')

def sign(w,control,v=1):
    step(control,'13' if v else '02',w,'12')

def add(w,src,s=1):
    # Fixed coordinate relabel, then one of three reflections.
    ops.append(['frame',w,'12'])
    for k in range(3):
        step(src,['03','1','2'][k],w,['12','01','02'][s*k%3])

def copy(w,src):
    step(src,'13',w,'02 13')

def pack(x,l,back=False):
    pair = [(l,'02',x,'03'), (x,'3',l,'01 23')]
    for spec in (pair[::-1] if back else pair):
        step(*spec)

H,h = 'b5f','b5c'
mark('anchor')
for j in range(6):
    test(f'b{j}c','012')
    test(f'b{j}f','01')

mark('corner')
# All physical arrows point from odd to even vertices. First input e is dual.
sign('b0c','b0f',0)
add('b0c',h,-1)
sign('b0c',H)
add('b0c','a0c',-1)
sign('b0c',H)
branch = [( 'a0f','13',H,'02 13'),(H,'12','b0f','01 23'),
          (H,'3','b0f','12'),('b0c','12','b0f','03')]
for gate in branch: step(*gate)
test('b0f','02')
for gate in reversed(branch): step(*gate)

for j in range(4):
    mark(f'move{j}')
    b,c,x,z = ('b'+str(j-1) if j else 'a0'),'a'+str(j+1),'b'+str(j),'b'+str(j+1)
    B,C,X,Z = [k+'f' for k in (b,c,x,z)]
    b,c,x,z = [k+'c' for k in (b,c,x,z)]
    def plus_signed_c(w,s):
        sign(w,B)
        if j%2==0: sign(w,C,0)
        add(w,c,s)
        if j%2==0: sign(w,C,0)
        sign(w,B)
    # x already holds E. Compute T, leaving past spectator b shifted.
    if j%2: sign(z,Z,0)
    if j: plus_signed_c(b,1)
    add(z,h,-1)
    sign(z,H)
    add(z,b,-1)
    if j==0: plus_signed_c(z,-1)
    sign(z,H)
    # Conditional ternary addition by reflection echo. On legal triples
    # odd parity means rrr. No colour sentinel on an illegal triple.
    if j%2==0: sign(x,C,0)
    add(x,c,-1)
    for s in (B,H,X): sign(x,s)
    add(x,c)
    # When parity is even the original value was zero on legal inputs.
    ops.append(['frame',x,'12'])
    if j%2: sign(x,C,0)
    add(x,z,-1)
    sign(x,B)
    add(x,z)
    ops.append(['frame',x,'12'])
    # The scalar G <-> R switches; two opposite flag pairs.
    copy(H,C)
    copy(Z,B)
    step(H,'12',X,'02 13')
    step(Z,'12',X,'23')
    step(H,'12',X,'02 13')
    pack(x,X)
    guard = [(H,'3',X,'12'),(Z,'3',X,'23'),(B,'13',Z,'02 13'),
             (X,'3',Z,'02 13'),(z,'12',Z,'23')]
    for gate in guard: step(*gate)
    step(Z,'3',x,'F4')
    step(Z,'2',x,'F3')
    for gate in reversed(guard): step(*gate)
    pack(x,X,True)
    copy(Z,B)
    copy(H,C)
    # x=F, z=T. Convert to the next E and the actual merged colour.
    sign(x,H)
    add(z,x,-1)
    sign(x,H)
    add(x,b)
    if j==0: plus_signed_c(x,1)

mark('digon')
copy(H,'b3f')
step(H,'12','b4f','01 23')
pack('b4c','b4f')
step(H,'3','b4c','F4')
pack('b4c','b4f',True)
copy(H,'b3f')
# c=a5 is dual in these coordinates, so compare b to the physical digit.
bit('b3f','a5f')
add('b3c','a5c',-1)
for w in ('b3c','b3f','b4c','b4f'): test(w,'0')
test(h,'uniform')
test(H,'dim')

def compile_cell(k=4):
    # Separators (left and right vacancy) alternate with bounded runs of
    # ordinary sites (a single vacancy). The first three are consecutive.
    gates = sum(o[0]=='controlled' for o in ops)
    left = gates
    slots = [2]*3
    sep = [0,1,2]
    while left:
        for _ in range(k):
            slots.append(1+min(2,left))
            left -= min(2,left)
            if not left: break
        if left:
            sep.append(len(slots))
            slots.append(2)
            left -= 1
    loc = [j for j,count in enumerate(slots) for _ in range(count)]
    pairs = set()
    def bond(a,b):
        pairs.add(tuple(sorted((a,b))))
    def pulse(j):
        return 'p'+str(j)
    windows = []
    for i,j in zip(sep,sep[1:]+[len(slots)]):
        windows.append([i,j])
        for u in range(i,min(j+1,len(slots))):
            for v in range(u+1,min(j+1,len(slots))):
                bond(pulse(u),pulse(v))
    # Initial empty window is automatic. Reservation pairs counted by role.
    path = []
    for j in range(1,6):
        if j%2:
            bond(pulse(j//2),'owner'+str(j//2))
            path.append(['reserve',j,j//2])
        else:
            path.append(['transfer',j])
    t = 5
    blocks = Counter()
    for op in ops:
        kind,*args = op
        if kind=='block': block = args[0]
        if kind=='controlled':
            if loc[t+1]!=loc[t]:
                t += 1
                path.append(['transfer',t])
            assert loc[t+1]==loc[t]
            t += 1
            blocks[block] += 1
            for w in (args[0],args[2]):
                bond(pulse(loc[t]),w)
        if kind=='test':
            bond(pulse(loc[t]),args[0])
        path.append([kind,t,*args])
    assert t==len(loc)-1
    sizes = dict(gates=gates,by_block=blocks,clock_sites=len(slots),positions=len(loc),
                 total_sites=7+len(slots),tests=sum(op[0]=='test' for op in ops),
                 transfers=len(slots)-1,pairs=len(pairs),
                 pair_types=dict(sorted(Counter(''.join(s[0] for s in p) for p in pairs).items())))
    return dict(sizes=sizes,slots=slots,separators=sep,windows=windows,
                charges=dict(forbid=[0,'R'],right_R=1,claim_levels=[1,3,5],
                             owner_triangle=[[0,0],[1,0],[0,1]]),
                ratios=['1/3']*4+['1']*(len(loc)-5),path=path,pairs=sorted(pairs))

if __name__=='__main__':
    cell = compile_cell()
    print(json.dumps(cell['sizes'],indent=2))
    print('tests:',[op for op in cell['path'] if op[0]=='test'])
    with open('results/cell.json','w') as f:
        json.dump(cell,f,indent=1)
