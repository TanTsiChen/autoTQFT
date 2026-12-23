"""Exact fusion paths and local braid actions from explicit N/F/R coordinates.

These operations derive matrices, not category validity. A global unitary
braided-category premise must be discharged separately. No caller-supplied
path list, embedding or compressed action is used as mathematical authority.
"""
from collections import defaultdict
from copy import deepcopy
from functools import lru_cache

from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.verification.braid_capability import require


class FusionRules:
    """Validated indices and multiplicities shared by full and local braid inputs."""

    def __init__(self, data):
        self.labels = tuple(data['labels'])
        require(self.labels and all(type(x) in (str, int) for x in self.labels), 'opaque category labels required')
        require(len(set(self.labels)) == len(self.labels), 'duplicate category label')
        self.unit = data['unit']
        require(type(self.unit) in (str, int) and self.unit in self.labels, 'missing tensor unit')
        self.N = {}
        for a, b, c, count in data['N']:
            require(all(type(x) in (str, int) and x in self.labels for x in (a,b,c)), 'unknown fusion label')
            require(type(count) is int and count >= 0, 'exact nonnegative fusion multiplicity required')
            require((a,b,c) not in self.N, 'duplicate fusion coefficient')
            self.N[a,b,c] = count
        for a in self.labels:
            for b in self.labels:
                require(self.n(self.unit,a,b) == self.n(a,self.unit,b) == int(a==b), 'tensor-unit fusion rules fail')

    def n(self, a, b, c):
        return self.N.get((a,b,c), 0)


class FusionData(FusionRules):
    def __init__(self, data):
        data = deepcopy(data)
        self.k = Cyclotomic(data['conductor'])
        super().__init__(data)
        self.fdata, self.rdata = {}, {}
        for block in data['F']:
            key = tuple(block['objects'])
            require(len(key)==4 and all(type(x) in (str,int) and x in self.labels for x in key) and key not in self.fdata,
                    'duplicate or invalid F block')
            self.fdata[key] = block
        for block in data['R']:
            key = tuple(block['objects'])
            require(len(key)==3 and all(type(x) in (str,int) and x in self.labels for x in key) and key not in self.rdata,
                    'duplicate or invalid R block')
            self.rdata[key] = block
        # Caches belong to this invocation, not to global method decorators
        # retaining every previously checked category and ambient path space.
        for name in ('f','r','paths','exchange_block','action_blocks'):
            setattr(self,name,lru_cache(maxsize=None)(getattr(self,name)))

    def triple_bases(self, a, b, c, d):
        left = [(e,i,j) for e in self.labels for i in range(self.n(a,b,e)) for j in range(self.n(e,c,d))]
        right = [(e,i,j) for e in self.labels for i in range(self.n(b,c,e)) for j in range(self.n(a,e,d))]
        require(left and len(left)==len(right), 'nonempty equal fusion-tree dimensions required')
        return left, right

    def f(self, a, b, c, d):
        k = self.k
        left, right = self.triple_bases(a,b,c,d)
        block = self.fdata[a,b,c,d]
        for name in ('left_basis','right_basis'):
            require(all(isinstance(v,list) and len(v)==3 and type(v[0]) in (str,int)
                        and type(v[1]) is int and type(v[2]) is int for v in block[name]),
                    'fusion basis indices must be exact integers, not Boolean aliases')
        require(block['left_basis']==[list(x) for x in left] and block['right_basis']==[list(x) for x in right],
                'F basis does not enumerate every fusion channel in the declared order')
        matrix = k.matrix(block['matrix'])
        require(len(matrix)==len(left) and len(matrix[0])==len(right), 'F matrix dimension disagrees with N')
        return left, right, matrix, k.inverse(matrix)

    def r(self, a, b, c):
        k = self.k
        require(self.n(a,b,c)==self.n(b,a,c)>0, 'braided fusion dimensions disagree')
        matrix = k.matrix(self.rdata[a,b,c]['matrix'])
        require(len(matrix)==len(matrix[0])==self.n(a,b,c), 'R matrix dimension disagrees with N')
        k.inverse(matrix)
        return matrix

    def triple(self, a, c):
        k = self.k
        left, right, f, fi = self.f(a,a,a,c)
        def exchange(basis):
            return [[self.r(a,a,e)[i][j] if e==g and alpha==beta else k.zero
                     for g,j,beta in basis] for e,i,alpha in basis]
        return left, [exchange(left), k.mm(k.mm(f,exchange(right)),fi)]

    def paths(self, leaves, total):
        require(bool(leaves) and all(x in self.labels for x in leaves) and total in self.labels,
                'invalid path leaves or total')
        states = [(leaves[0],0)]
        for i, a in enumerate(leaves[1:],1):
            allowed = (total,) if i==len(leaves)-1 else self.labels
            states = [s+(b,mu) for s in states for b in allowed for mu in range(self.n(s[-2],a,b))]
        return tuple(s for s in states if s[-2]==total)

    def exchange_block(self, prefix, a, total, inverse):
        k = self.k
        left, right, f, fi = self.f(prefix,a,a,total)
        middle = [[self.r(a,a,e)[i][j] if e==g and alpha==beta else k.zero
                   for g,j,beta in right] for e,i,alpha in right]
        if inverse:
            middle = k.inverse(middle)
        return left, k.mm(k.mm(f,middle),fi)

    def action_blocks(self, leaves, total, bond, inverse=False):
        require(type(bond) is int and 0 <= bond < len(leaves)-1, 'unavailable adjacent exchange')
        require(leaves[bond]==leaves[bond+1], 'this path action requires equal exchanged anyon types')
        a, states = leaves[bond], self.paths(leaves,total)
        require(bool(states), 'empty ambient fusion space')
        groups = defaultdict(list)
        for i,s in enumerate(states):
            key = (s[2],s[4:]) if bond==0 else s[:2*bond]+(s[2*bond+2],)+s[2*bond+4:]
            groups[key].append(i)
        result = []
        for rows in groups.values():
            s = states[rows[0]]
            if bond==0:
                matrix = self.r(a,a,s[2])
                if inverse:
                    matrix = self.k.inverse(matrix)
                index = {s[3]:i for i in rows for s in (states[i],)}
                order = [index[j] for j in range(len(matrix))]
            else:
                basis,matrix = self.exchange_block(s[2*bond-2],a,s[2*bond+2],inverse)
                index = {(states[i][2*bond],states[i][2*bond+1],states[i][2*bond+3]):i for i in rows}
                order = [index[x] for x in basis]
            require(len(order)==len(rows) and set(order)==set(rows), 'incomplete local path block')
            result.append((tuple(order),matrix))
        return result

    def act(self, leaves, total, bond, columns, *, inverse=False):
        states = self.paths(leaves,total)
        require(len(columns)==len(states) and columns and columns[0], 'ambient column dimensions disagree')
        width = len(columns[0])
        require(all(len(row)==width for row in columns), 'ragged ambient columns')
        out = [[self.k.zero]*width for _ in states]
        for order,matrix in self.action_blocks(leaves,total,bond,inverse):
            image = self.k.mm(matrix,[columns[i] for i in order])
            for i,row in zip(order,image):
                out[i] = row
        return out

    def act_word(self, leaves, total, word, columns):
        require(isinstance(word,list) and all(type(x) is int and 1<=abs(x)<len(leaves) for x in word),
                'word must use available signed braid generators')
        # Same matrix-product convention as Cyclotomic.word.
        for letter in reversed(word):
            columns = self.act(leaves,total,abs(letter)-1,columns,inverse=letter<0)
        return columns

    def two_triples(self, a, c, total):
        """Derive right-triple inclusion and inverse projection through two F moves."""
        k, n = self.k, self.n
        triple,_ = self.triple_bases(a,a,a,c)
        states = self.paths((c,a,a,a),total)
        columns = [v+(mu,) for v in triple for mu in range(n(c,c,total))]
        require(columns, 'empty pair-charge code sector')
        v = [[k.zero]*len(columns) for _ in states]
        projection = [[k.zero]*len(states) for _ in columns]
        for col,(e,alpha,beta,mu) in enumerate(columns):
            ll2,rr2,f2,i2 = self.f(c,e,a,total)
            r2 = rr2.index((c,beta,mu))
            for row,s in enumerate(states):
                _,_,u,i,t,j,_,ell = s
                ll1,rr1,f1,i1 = self.f(c,a,a,t)
                l1 = ll1.index((u,i,j))
                for eta in range(n(c,e,t)):
                    r1,l2 = rr1.index((e,alpha,eta)),ll2.index((t,eta,ell))
                    v[row][col] += k.mul(f1[l1][r1],f2[l2][r2])
                    projection[col][row] += k.mul(i2[r2][l2],i1[r1][l1])
        require(k.mm(projection,v)==k.eye(len(columns)), 'derived fusion-tree embedding fails inverse identity')
        return states,columns,v,projection

    def full_code_maps(self, a, c, total):
        k = self.k
        suffix,_,v,projection = self.two_triples(a,c,total)
        triple,_ = self.triple_bases(a,a,a,c)
        ambient = self.paths((a,)*6,total)
        lookup = {s[2:]:j for j,s in enumerate(suffix)}
        prefix = {t:i for i,t in enumerate(triple)}
        right_dim = len(v[0]); code_dim = len(triple)*right_dim
        inclusion = [[k.zero]*code_dim for _ in ambient]
        inverse = [[k.zero]*len(ambient) for _ in range(code_dim)]
        for row,s in enumerate(ambient):
            if s[4] != c:
                continue
            i,j = prefix[s[2],s[3],s[5]],lookup[s[6:]]
            for col in range(right_dim):
                inclusion[row][i*right_dim+col] = v[j][col]
                inverse[i*right_dim+col][row] = projection[col][j]
        require(k.mm(inverse,inclusion)==k.eye(code_dim), 'full fusion-path inclusion fails inverse identity')
        return inclusion,inverse

    def prefix_action(self, a, total, blocks, columns):
        """Apply a derived triple operator on every suffix and multiplicity copy."""
        k = self.k
        states = self.paths((a,)*6,total)
        require(len(states)==len(columns), 'prefix action dimension mismatch')
        groups = defaultdict(list)
        for i,s in enumerate(states):
            groups[s[4],s[6:]].append(i)
        out = [[k.zero]*len(columns[0]) for _ in states]
        for (charge,_),rows in groups.items():
            basis,_ = self.triple_bases(a,a,a,charge)
            index = {(states[i][2],states[i][3],states[i][5]):i for i in rows}
            order = [index[v] for v in basis]
            require(len(order)==len(rows), 'incomplete triple-prefix basis')
            image = k.mm(blocks[charge],[columns[i] for i in order])
            for row,values in zip(order,image):
                out[row] = values
        return out
