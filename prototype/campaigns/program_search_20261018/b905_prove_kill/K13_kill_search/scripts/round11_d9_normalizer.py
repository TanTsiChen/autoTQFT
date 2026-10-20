"""Construct and check signed normalizers of saved elementary images."""
from algebra import affine_solve, echelon, nullspace, pack, parity, rank, span
from round11_d9_image import multiply


def inverse(g):
    p=g['permutation'];q=[0]*40
    for i,j in enumerate(p):q[j]=i
    return dict(sign_mask=sum(((g['sign_mask']>>q[i])&1)<<i for i in range(40)),permutation=q)


class Normalizer:
    def __init__(self,engine,parent):
        self.engine=engine
        self.original=[dict(sign_mask=(1<<40)-1,permutation=list(range(40)))]+parent['nonnegation_generators']
        self.signs=[(i,g['sign_mask']) for i,g in enumerate(self.original) if g['permutation']==list(range(40))]
        self.permgens=[(i,g) for i,g in enumerate(self.original) if g['permutation']!=list(range(40))]
        self.sections={}
        for word in range(1<<len(self.permgens)):
            g=dict(sign_mask=0,permutation=list(range(40)));coefficient=0
            for k,(i,s) in enumerate(self.permgens):
                if word>>k&1:g=multiply(g,s);coefficient^=1<<i
            self.sections[tuple(g['permutation'])]=(g,coefficient)
        self.ann=nullspace([s for _,s in self.signs],40)

    def coordinates(self,g):
        h,coefficient=self.sections[tuple(g['permutation'])]
        delta=multiply(g,h)['sign_mask']
        sol=affine_solve([(pack((s>>k)&1 for i,s in self.signs),(delta>>k)&1) for k in range(40)],len(self.signs))
        assert sol['consistent'] and not sol['kernel']
        for j,(i,s) in enumerate(self.signs):
            if sol['particular']>>j&1:coefficient^=1<<i
        return coefficient

    def lift(self,p):
        e=self.engine;qi=e.inverse[p];constant=e.z @ qi;assert not (constant%2).any()
        equations=[(pack(e.z[i,k]*qi[k,j] for k in range(40)),int(constant[i,j]//2)%2)
                   for i in range(40) for j in range(40)]
        ip=[p.index(i) for i in range(40)]
        for _,g in self.permgens:
            q=g['permutation'];conjugated=[p[q[ip[i]]] for i in range(40)]
            target,_=self.sections[tuple(conjugated)]
            constant_mask=sum(((g['sign_mask']>>ip[i])&1)<<i for i in range(40))^target['sign_mask']
            for row in self.ann:
                coeff=0
                for i in range(40):
                    if row>>i&1:coeff^=(1<<ip[i])^(1<<q[ip[i]])
                equations.append((coeff,parity(row&constant_mask)))
        sol=affine_solve(equations,40);assert sol['consistent']
        g=dict(sign_mask=sol['particular'],permutation=p);ig=inverse(g)
        matrix=e.matrix(g);assert (matrix @ e.gram @ matrix.T==e.gram).all()
        action=[self.coordinates(multiply(multiply(ig,s),g)) for s in self.original]
        assert rank(action)==len(self.original)
        return dict(isometry=g,image_action=action)


def transvection_normalizer_permutations(frame,parent):
    labels=frame['coordinate_labels_F2_5'];places={labels[i]:i for i in range(32)}
    g=next(g for g in parent['nonnegation_generators'] if g['permutation']!=list(range(40)))
    image=echelon([labels[g['permutation'][i]]^labels[i] for i in range(32)])
    assert len(image)==1;u=image[0]
    functional=pack(labels[g['permutation'][places[1<<i]]]!=(1<<i) for i in range(5))
    assert functional and parity(functional&u)==0
    basis=[u]
    for x in range(1,32):
        if not parity(x&functional) and rank(basis+[x])>len(basis):basis.append(x)
    assert len(basis)==4
    basis.append(next(x for x in range(1,32) if parity(x&functional)))
    values=span(basis);coordinates={x:i for i,x in enumerate(values)}
    changes=[lambda y:(y&17)|(((y>>1)&3)<<2)|(((y>>3)&1)<<1),
             lambda y:y^(((y>>2)&1)<<1)]
    for j in (1,2,3):
        changes.append(lambda y,j=j:y^((y>>j)&1))
        changes.append(lambda y,j=j:y^(((y>>4)&1)<<j))
    result=[]
    for change in changes:
        mapping=[values[change(coordinates[x])] for x in range(32)]
        result.append([places[mapping[labels[i]]] if i<32 else i for i in range(40)])
    roots=frame['D9_root_axes']
    cycle=list(range(40));swap=cycle.copy()
    for i,j in zip(roots,roots[1:]+roots[:1]):cycle[i]=j
    swap[roots[0]],swap[roots[1]]=roots[1],roots[0]
    return result+[cycle,swap]
