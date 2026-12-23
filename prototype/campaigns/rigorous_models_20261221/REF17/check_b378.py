"""Independent local and rational checks for B378, B379, B381 and B382."""
import resource
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import factorial

resource.setrlimit(resource.RLIMIT_CPU, (600, 610))
signs = (-1, 1)


def arrows():
    # Tuples (moved-marker indices, input, output) plus their reverses.
    direct = [('J',(0,1),('e',0),(0,'e')), ('J',(2,),('f',),(0,))]
    for h in signs:
        direct.extend([('J',(0,),(h,),('e',)), ('J',(1,),('e',),(h,)),
                       ('J',(2,),(0,),(h,)), ('t',(0,2),(0,0),(h,'f'))])
        for k in signs:
            direct.append(('t',(1,2),(0,0),(h,k)))
    return direct + [(s,m,b,a) for s,m,a,b in direct]


def square_graph():
    minima = Counter()
    template = None
    for a,b,c in product(signs,repeat=3):
        def violated(word):
            A,B,C = word
            pairs = [(bool(A and B),(0,1)), (C=='f' and A==0,(2,0)),
                     (C in signs and B==0,(2,1)), (A in signs and A!=a,(0,)),
                     (B in signs and B!=c,(1,)), (C in signs and C!=a*b,(2,))]
            return {pair for cond,pair in pairs if cond}

        halves = [(a,0,0),('e',0,0),(a,0,'f'),('e',0,'f'),
                  (0,c,0),(0,'e',0),(0,c,a*b),(0,'e',a*b)]
        vac = (0,0,0)
        graph = [[0]*8 for _ in range(8)]
        for word in product((0,'e',-1,1),(0,'e',-1,1),(0,'f',-1,1)):
            bad = violated(word)
            cost = sum(w for w,level in zip((3,3,1),word) if level)
            assert (not bad) == (word in [vac]+halves)
            adj = {'J':[], 't':[]}
            for scale,sites,x,y in arrows():
                if tuple(word[i] for i in sites) != x:
                    continue
                dest = list(word)
                for i,value in zip(sites,y):
                    dest[i] = value
                if any(set(sites).intersection(pair) for pair in bad | violated(dest)):
                    continue
                assert bad == violated(dest)
                adj[scale].append(tuple(dest))
            if bad:
                assert not adj['t']
                minima[cost-len(adj['J'])] += 1
            elif word == vac:
                assert not adj['J'] and set(adj['t']) == {halves[2],halves[6]}
            else:
                i = halves.index(word)
                graph[i][i] = cost
                for dest in adj['J']:
                    graph[i][halves.index(dest)] -= 1
                assert adj['t'] == ([vac] if i in (2,6) else [])
        if template is None:
            template = graph
        assert graph == template
    assert sum(minima.values()) == 440 and min(minima) >= 1
    print('illegal square: cost minus allowed J degree, counts',sorted(minima.items()))
    return template


def inverse(M,z=0):
    # Positive leading pivots are also a definiteness test for symmetric M+zI.
    n = len(M)
    a = [[Q(M[i][j])+z*(i==j) for j in range(n)] +
         [Q(i==j) for j in range(n)] for i in range(n)]
    pivots = []
    for i in range(n):
        p = a[i][i]
        assert p > 0
        pivots.append(p)
        a[i] = [v/p for v in a[i]]
        for j in range(n):
            if j != i and a[j][i]:
                a[j] = [v-a[j][i]*w for v,w in zip(a[j],a[i])]
    return [row[n:] for row in a], pivots


def moments(M,sources,z):
    R,_ = inverse(M,z)
    ans = [Q(0)]*3
    for u in sources:  # real and imaginary parts contribute separately
        v = u
        for j in range(3):
            v = [sum(a*b for a,b in zip(row,v)) for row in R]
            ans[j] += factorial(j)*sum(a*b for a,b in zip(u,v))
    return ans


def ratio_bounds(m0,m1,m2):
    pairs = (m1+m2, m0+m1)
    assert all(0 <= a < Q(9,10) for a in pairs)
    print('continuation ceilings /1000', *(-((-1000*a.numerator)//a.denominator) for a in pairs))


def square_bounds(W):
    # Rescale the middle coordinate by 1/sqrt(2). Endpoints are unchanged.
    G = [[3,-2,0],[-1,3,-1],[0,-2,3]]
    uW,uG = [0,0,1,0,0,0,1,0], [1,0,1]
    for delta in (-1,1):
        half = [row[:4] for row in W[:4]]
        half[1][1] += delta
        print('pivots',delta,*inverse(half,-Q(1,2))[1])
    a,b = moments(W,[uW],0), moments(G,[uG],0)
    print('moments W',*a,'G',*b)
    assert a[:2] == [Q(17,27),Q(73,243)] and b[:2] == [Q(6,5),Q(26,25)]
    assert inverse(W)[0][2][6] == Q(49,7344) and inverse(G)[0][0][2] == Q(2,15)
    p = 1-(8*a[1]+6*b[1])/25
    assert p == Q(99367,151875) > Q(13,20)
    assert Q(13,20)*Q(299,300) > Q(4,5)**2 and Q(1,300) < Q(3,50)**2
    assert (Q(4,5)-Q(3,50))**2 > Q(1,2)
    print('p >=',p)
    aw,bg = moments(W,[uW],-Q(1,40)), moments(G,[uG],-Q(1,40))
    for nw,ng in ((5,4),(4,1),(4,5)):
        z = (nw*a[0]+ng*b[0])/25
        c = inverse(W,z)[0][2][6] if nw == 5 else inverse(G,z)[0][0][2]
        assert c > Q(1,320)
        print('W,G counts',nw,ng,'shift',z,'conductance',c,'excess',c-Q(1,320))
        ratio_bounds(*[(nw*u+ng*v)/25 for u,v in zip(aw,bg)])
    assert Q(1,320)*Q(5,4)/2 == Q(1,512) and Q(1,512*25) == Q(1,12800)


def triangular_bounds():
    # Work directly in the eight sorted satellite labels before Walsh transform.
    costs = [1,2]+[1,3,3,5]*2
    block = [[costs[i] if i == j else -Q(1,8) if (i<2)!=(j<2) else 0
              for j in range(10)] for i in range(10)]
    inv, pivots = inverse(block,-Q(3,4))
    print('satellite pivots at -3/4',*pivots)

    def kernel(i,flux,z):
        real = [0]*10
        real[i] = 2
        imag = [0,0] + [1,-1,-1,1] + [flux,-flux,-flux,flux]
        return moments(block,[real,imag],z)

    m = kernel(0,1,0)
    lam,nu = [13*v/400 for v in m[:2]]
    print('triangular lambda, nu',lam,nu)
    assert lam < Q(4,15) and nu < Q(1,4)
    ratio_bounds(*[13*v/400 for v in kernel(0,1,-Q(1,40))])
    for z in (Q(0),Q(4,15)):
        s = 1/(1+z)+2/(3+z)+1/(5+z)
        alpha = (1/(1+z)-2/(3+z)+1/(5+z))/8
        assert alpha == 1/((1+z)*(3+z)*(5+z))
        beta = s/32
        reduced = inverse([[1-beta,-beta],[-beta,2-beta]],z)[0]
        good = kernel(0,1,z)[0]
        star = good-kernel(1,1,z)[0]
        flux = good-kernel(0,-1,z)[0]
        assert star == 4*(reduced[0][0]-reduced[1][1])
        assert flux == 4*alpha**2*sum(map(sum,reduced))
        assert good-kernel(1,-1,z)[0] == star+flux
        assert good == 2*s + 4*reduced[0][0] + flux
        print('z',z,'star, flux',star,flux)
        if z:
            assert Q(3,4)*min(star,flux)>Q(1,128)
            print('final excess',Q(3,4)*min(star,flux)-Q(1,128))
    assert Q(1,128*400) == Q(1,51200)


if __name__ == '__main__':
    square_bounds(square_graph())
    triangular_bounds()
