"""Full F stream in nested (a,b,c,d; e,i,j; f,k,l) order with strict units."""
from c98_tetra import *
from array import array
import sys,hashlib
maps={}
for key,mat in J.items():
    m=[[] for _ in B[key[2]]]
    for (i,j,k),val in mat.items():m[k].append((i,j,val))
    maps[key]=m
def fft():
    hcount=Counter();u=0;nb=0;ne=0
    co=[];loc={};raw=array('H')
    for a,b,c in product(sim,repeat=3):
        left=defaultdict(list);right=defaultdict(list)
        for e,i in ch[a,b]:
            for d,j in ch[e,c]:left[d].append((e,i,j))
        for f,k in ch[b,c]:
            for d,l in ch[a,f]:right[d].append((f,k,l))
        assert left.keys()==right.keys()
        for d in sorted(left):
            assert len(left[d])==len(right[d]);nb+=1
            if a*b*c:ne+=1
            terms=defaultdict(list)
            for idx,(f,k,l) in enumerate(right[d]):
                col={}
                for t,q,v in maps[a,f,d,l][0]:
                    for r,s,w0 in maps[b,c,f,k][q]:
                        acc(col,(t,r,s,B[f][q][1]),mul(v,w0))
                iv=inv(dot(col,col))
                for key,val in col.items():terms[key].append((idx,mul(iv,star(val))))
            for e,i,j in left[d]:
                vec=[0]*len(right[d])
                for q,s,v in maps[e,c,d,j][0]:
                    for t,r,w0 in maps[a,b,e,i][q]:
                        g0,X=B[a][t];g1,Y=B[b][r];g2,Z=B[c][s]
                        pre=times(v,w0,z(-W[g0][g1][g2]))
                        for out0 in fusion(Y,Z):
                            for idx,val in terms.get((t,r,s,out0),()):
                                U0=Fs(X,Y,Z,B[d][0][1],B[e][q][1],out0)
                                vec[idx]=add(vec[idx],times(pre,U0,val))
                if a*b*c:u+=len(vec)
                for val in vec:
                    hcount[val]+=1
                    if val not in loc:loc[val]=len(co);co.append(val)
                    raw.append(loc[val])
        if (b,c)==(34,34) and a%5==0:print('through',a,'entries',len(raw),'alphabet',len(co),'field cache',len(coeffs),flush=True)
    if sys.byteorder!='little':raw.byteswap()
    print('blocks with/without units',nb,ne,'entries all,nonunit,zero,alphabet',len(raw),u,hcount[0],len(co))
    assert u==2023108
    bs=raw.tobytes()
    (out/'c98_f.u16').write_bytes(bs)
    alphabet=field()
    save('c98_f',dict(coefficients=[alphabet[j] for j in co],blocks=nb,count=len(raw),sha256=hashlib.sha256(bs).hexdigest()))
fft()
