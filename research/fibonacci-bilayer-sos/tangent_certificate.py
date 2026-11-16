"""Verified primal ceiling for arbitrary Hermitian layer and shared-row multipliers.

The stored integral trial vectors use the divided-power spin basis. All
objectives and Frobenius residuals are recovered by exact integer contractions.
"""
from fractions import Fraction as F
from hashlib import sha256
from math import isqrt,lcm,prod
from itertools import product
from pathlib import Path
import argparse,json,time
import numpy as np

from bilayer import matrix,physical,cluster,transform,MODEL_SHA,ROOT
from rotated import split
from tangent import spatial_codes

def digest(path):
    with path.open('rb') as stream:return sha256(stream.read()).hexdigest()

def root_up(x,bits=96):
    if x<0:raise ValueError('negative squared norm')
    den=1<<bits
    n=isqrt((x.numerator*den**2)//x.denominator)
    return F(n+(n*n*x.denominator!=x.numerator*den**2),den)

def isum(x):
    """Sum int64 entries with a per-chunk overflow proof."""
    if x.dtype!=np.int64:raise TypeError('expected int64 summands')
    a=x.ravel()
    if not a.size:return 0
    bound=max(abs(int(a.min())),abs(int(a.max())))
    width=min(65536,(2**62-1)//max(1,bound))
    if not width:raise ValueError('oversize summand')
    mult=len(a)//width
    parts=a[:mult*width].reshape(mult,width).sum(axis=1,dtype=np.int64)
    return sum(map(int,parts))+int(a[mult*width:].sum(dtype=np.int64))

class Space:
    def __init__(self):
        self.blocks={};self.maps=[{},{}];start=0
        self.layers=[]
        for l,d in enumerate((4,2)):
            dims,h,_=cluster(range(l,18,2),{k:c for k,c in physical().items() if all(i%2==l for i in k)},False)
            self.layers.append({m:matrix(dims,h,m) for m in range(-9,10,2)})
        for m in range(-9,10,2):
            a,b=self.layers[0][m],self.layers[1][-m]
            ds=[np.array(np.unravel_index(s.states,s.dims)).T for s in (a,b)]
            sh=(len(a.states),len(b.states));sl=slice(start,start+prod(sh));start=sl.stop
            self.blocks[m]=(sl,sh,a,b,ds)
        self.size=start
        self.metric=np.empty(start,np.int64)
        self.lookup=np.full(4**9*512,-1,np.int32)
        for sl,sh,a,b,ds in self.blocks.values():
            self.metric[sl]=np.broadcast_to(a.norm[:,None]*b.norm,sh).ravel()
            self.lookup[a.states.astype(np.int32)[:,None]*512+b.states]=np.arange(sl.start,sl.stop,dtype=np.int32).reshape(sh)
        self.sqrt=np.sqrt(self.metric)
        self.hcross={}
        for k,v in physical().items():
            if len(k)==2 and k[0]%2!=k[1]%2:
                i,j=sorted(k,key=lambda s:s%2);self.hcross[i//2,j//2]=v
    def cross_map(self,theta):
        loc=split([F(0)]*7+[F(theta)])[0][2][1];c={}
        for k,v in loc.items():
            if len(k)==2 and k[0]%2!=k[1]%2:
                i,j=sorted(k,key=lambda s:s%2);c[i//2,j//2]=v
        return c
    def inner(self,v,w):
        # Both arrays have a common dyadic scale implicit in their integer coordinates.
        rr=ii=0;lim=32768
        for d in np.unique(self.metric):
            a=v[self.metric==d].astype(np.int64);b=w[self.metric==d]
            top=int(abs(a).max())*int(abs(b).max())*2
            def terms(B):
                return (isum(a[:,0]*B[:,0])+isum(a[:,1]*B[:,1]),
                        isum(a[:,0]*B[:,1])-isum(a[:,1]*B[:,0]))
            if top<2**61:
                re,im=terms(b)
            else:
                low=b%lim;high=(b-low)//lim
                if int(abs(a).max())*max(int(abs(low).max()),int(abs(high).max()))>=2**61:raise ValueError('limb dot overflow')
                l,k=terms(low);h,j=terms(high);re,im=l+lim*h,k+lim*j
            rr+=int(d)*re;ii+=int(d)*im
        return rr,ii
    def action(self,v,c,intra):
        den=lcm(1,*(4*z.denominator for z in c.values()),
                *(self.layers[l][1].scale for l in range(2)) if intra else ())
        y=np.zeros(v.shape,np.int64)
        for m,(sl,sh,a,b,ds) in self.blocks.items():
            A,B=ds;x=v[sl].reshape(sh+(2,)).astype(np.int64);u=y[sl].reshape(sh+(2,))
            if intra:
                for axis,d in enumerate((a,b)):
                    multi=den//d.scale
                    for k in (0,1):
                        xk=x[:,:,k];xj=x[:,:,1-k]
                        val=(d.kr @ xk+(1 if k else -1)*(d.ki @ xj)) if axis==0 else (
                             d.kr @ xk.T+(1 if k else -1)*(d.ki @ xj.T)).T
                        u[:,:,k]+=multi*val
            for (i,j),z in c.items():
                v0=int(den*z/4)
                diag=(3-2*A[:,i])[:,None]*(1-2*B[:,j])
                u+=v0*diag[:,:,None]*x
                if m==9:continue
                ns,nsz,aa,bb,_=self.blocks[m+2]
                hi=y[ns].reshape(nsz+(2,));xh=v[ns].reshape(nsz+(2,))
                ia=np.flatnonzero(A[:,i]>0);ib=np.flatnonzero(B[:,j]<1)
                ha=np.searchsorted(aa.states,a.states[ia]-4**(8-i))
                hb=np.searchsorted(bb.states,b.states[ib]+2**(8-j))
                if not np.array_equal(aa.states[ha],a.states[ia]-4**(8-i)) or not np.array_equal(bb.states[hb],b.states[ib]+2**(8-j)):
                    raise ValueError('invalid ladder placement')
                ix=np.ix_(ia,ib);dest=np.ix_(ha,hb)
                hi[dest]+=(2*v0*(4-A[ia,i]))[:,None,None]*x[ix]
                u[ix]+=(2*v0*A[ia,i])[:,None,None]*xh[dest]
        return y,den
    def orbit_average(self,c):
        ans={}
        for t in product(range(3),repeat=2):
            for a in range(4):
                for (i,j),z in c.items():
                    k=(transform(2*i,t,a)//2,transform(2*j+1,t,a)//2)
                    ans[k]=ans.get(k,F(0))+z/36
        return {k:z for k,z in ans.items() if z}

def integer_product(x,v):
    """Recover X V^T exactly with binary limbs and proved binary64 exact dots."""
    lim=8192;cap=2**42
    n,k=x.shape
    def limbs(a):
        lo=np.remainder(a,lim).astype(np.int64)
        hi=(a.astype(np.int64)-lo)//lim
        return lo,hi
    def dot(a,b):
        p=int(abs(a).max(initial=0))*int(abs(b).max(initial=0))
        if p*k>=2**60:raise ValueError('partial limb product overflows int64')
        width=min(k,cap//max(1,p))
        if width<1:raise ValueError('dot cannot be recovered exactly')
        out=np.zeros((n,n),dtype=np.int64)
        for l in range(0,k,width):
            prod0=a[:,l:l+width].astype(np.float64) @ b[:,l:l+width].astype(np.float64).T
            if np.any(prod0!=np.rint(prod0)):raise ValueError('nonintegral partial dot')
            out+=prod0.astype(np.int64)
        return out
    # Use only one GEMM if the absolute dot bound is already exact.
    mag=int(abs(x).max(initial=0))*int(abs(v).max(initial=0))*k
    if mag<2**52:return (x.astype(float) @ v.astype(float).T).astype(np.int64)
    a,b=limbs(x);c,d=limbs(v)
    ac=dot(a,c);mid=dot(a,d)+dot(b,c);hi=dot(b,d)
    if int(abs(ac).max(initial=0))+lim*int(abs(mid).max(initial=0))+lim**2*int(abs(hi).max(initial=0))>=2**60:
        return ac.astype(object)+lim*mid.astype(object)+lim**2*hi.astype(object)
    return ac+lim*mid+lim**2*hi

def marginal_frob(s,ids,v,w):
    dims=[4]*9+[2]*9
    rest=[j for j in range(18) if j not in ids]
    lc,m=spatial_codes(dims,ids);ec,n=spatial_codes(dims,rest)
    local_dims=tuple(dims[i] for i in ids);env_dims=tuple(dims[i] for i in rest)
    def weights(dd):
        factors=[np.array((1,3,3,1) if d==4 else (1,1),np.int64) for d in dd]
        return np.prod(np.array(np.broadcast_arrays(*np.ix_(*factors))),axis=0).ravel()
    lm=weights(local_dims);em=weights(env_dims);out=0
    for z in np.unique(m):
        sel=m==z;keep=n==-z;idx=s.lookup[lc[sel,None]+ec[keep]]
        if np.any(idx<0):raise ValueError('bad full Schmidt coordinates')
        p=v[idx].astype(np.int64);q=w[idx].astype(np.int64);me=em[keep]
        pp=p*me[None,:,None]
        r=integer_product(q[:,:,0],pp[:,:,0])+integer_product(q[:,:,1],pp[:,:,1])
        j=integer_product(q[:,:,1],pp[:,:,0])-integer_product(q[:,:,0],pp[:,:,1])
        r=r+r.T;j=j-j.T
        # These are exact transition entries multiplied on both sides by sqrt(local metric).
        # Python-integer squares on surviving entries avoid a squaring overflow.
        mask=(r!=0)|(j!=0)
        z0,z1=np.nonzero(mask);weight=lm[sel][z0]*lm[sel][z1]
        out+=sum((int(x)**2+int(y)**2)*int(weight0) for x,y,weight0 in zip(r[mask],j[mask],weight))
    return out

def check_symmetry(s,v):
    """Check both primitive translations and a quarter turn on the integer ket."""
    grid=np.arange(9).reshape(3,3)
    permutations=[np.roll(grid,1,axis=a).ravel() for a in (0,1)]+[np.rot90(grid).ravel()]
    for sl,sh,a,b,digits in s.blocks.values():
        x=v[sl].reshape(sh+(2,))
        for k,p in enumerate(permutations):
            ia=np.searchsorted(a.states,digits[0][:,p] @ (4**np.arange(8,-1,-1)))
            ib=np.searchsorted(b.states,digits[1][:,p] @ (2**np.arange(8,-1,-1)))
            target=x if k<2 else np.stack((-x[:,:,1],x[:,:,0]),axis=-1)
            if not np.array_equal(x[np.ix_(ia,ib)],target):raise ValueError('parent density lacks exact space-group invariance')

def operator_caps():
    """Triangle bound from the physical site spins, and the chosen axial neutralizer."""
    H=F(0)
    for sites,c in physical().items():
        spins=[F(3 if i%2==0 else 1,2) for i in sites]
        if len(sites)==2:
            small,large=sorted(spins);bound=small*(large+1)
        elif len(sites)==3:bound=6*prod(spins)
        else:raise ValueError('cannot bound physical term')
        H+=abs(c)*bound
    return H

def finish(folder,meta,EH,cross,axial,trace,ratio,step,f):
    # Linear maps correct the four full matrices before positivity is repaired.
    # See journal/full-hermitian-proof.md for the signed decomposition and its
    # physical product-state domination, including the scalar axial repair.
    sizes=(4096,64,512,512)
    err=[root_up(d*z) for d,z in zip(sizes,f)]
    layer=err[0]+err[1]+abs(trace)
    row=err[2]+err[3]
    # Layer correction has zero cross expectation. The shared-row correction
    # also has zero cross and axial expectations because the two end blocks
    # have identical intrarow coupling. We verify that symmetry below.
    # The axial neutralizer is a signed difference of two density matrices,
    # with expectation magnitude at least 1/4 per unit trace norm.
    fix=layer+row+4*abs(axial)
    # On the representative strip the repair is a sum of signed Hermitians.
    # Directly pinching a general Q on the entire strip costs trace <=
    # ||Q||_1; embedding |Q| into a global parent always gives positive padding.
    # To attain the correction everywhere, translate and C4-average the
    # positive repair, paying at most 36 times its trace per representative.
    mu=36*step*fix
    pad=6*step**2*ratio
    cap=operator_caps();crosscap=F(5,4)
    # Corrections to the raw strip are trace-neutral as a sum. Only the
    # separated axial adjustment can change its energy (use a norm bound).
    repair_energy=9*crosscap*4*abs(axial)
    U=(EH-9*step*cross+step*repair_energy+cap*(pad+mu))/(1+pad+mu)
    units=-((-U.numerator*10**12)//U.denominator)
    decimal_up=f"{'-' if units<0 else ''}{abs(units)//10**12}.{abs(units)%10**12:012d}"
    proof=dict(schema='full-hermitian-consensus-ceiling-receipt-v1',
            status='CERTIFIED_COMPLETE_RELAXATION_CEILING',scope='total-energy, lambda=1, periodic 3x3, full spin bilayer',
            model_sha256=MODEL_SHA,manifest_sha256=digest(folder/'manifest.json'),
            dimensions=[512,4096,64],matrix_constraints='All entries, all placements, both strip orientations',
            exact_upper=str(U),upper_rounded_up=decimal_up,
            physical_trial=str(EH),oriented_transition=str(cross),axial_transition=str(axial),
            trace_transition=str(trace),tangent_norm_ratio=str(ratio),step=str(step),
            marginal_frobenius_squared=list(map(str,f)),trace_norm_upper=list(map(str,err)),
            signed_repair_trace_norm_upper=str(fix),quadratic_padding=str(pad),linear_padding=str(mu),
            physical_hamiltonian_norm_upper=str(cap))
    return proof

def verify(folder):
    started=time.monotonic();s=Space();print('integral global space',s.size,flush=True)
    meta=json.loads((folder/'manifest.json').read_text())
    if (meta['schema']!='full-hermitian-tangent-v1' or meta['model']!=MODEL_SHA or meta['conditions']!=digest(ROOT/'input/physical_conditions.json')
        or meta['placements']!=36):raise ValueError('certificate scope mismatch')
    v,w=[np.load(folder/f'{p}-integer.npy',allow_pickle=False) for p in ('parent','tangent')]
    for p,u in zip(('parent','tangent'),(v,w)):
        if digest(folder/f'{p}-integer.npy')!=meta['vectors'][p] or u.dtype!=np.int32 or u.shape!=(s.size,2) or max(abs(int(u.min())),abs(int(u.max())))>=2**30:raise ValueError('invalid integer factor')
    check_symmetry(s,v)
    nv,z=s.inner(v,v);nw,_=s.inner(w,w)
    if z or nv<=0 or nw<=0:raise ValueError('invalid norm')
    step=F(meta['step'])
    if not 0<step<=1:raise ValueError('invalid step')
    # The layer and cross coefficients have small denominator and row sums.
    # Generic bound on the integral action uses the induced absolute row norm.
    def check_action(c,intra):
        den=lcm(1,*(4*z.denominator for z in c.values()),*(s.layers[l][1].scale for l in range(2)) if intra else ())
        rows=sum((int(np.max(np.asarray((abs(s.layers[l][m].kr)+abs(s.layers[l][m].ki)).sum(axis=1))))*den//s.layers[l][m].scale
                  for l in range(2) for m in s.layers[l]),0) if intra else 0
        rows+=sum(abs(int(den*z/4))*19 for z in c.values())
        if rows*int(np.max(abs(v)))>=2**61:raise ValueError('action overflows')
    check_action(s.hcross,True)
    hv,den=s.action(v,s.hcross,True);EH=F(s.inner(v,hv)[0],den*nv);del hv
    local=s.cross_map(0);turn=s.cross_map(1);ax={k:turn.get(k,0)-local.get(k,0) for k in set(turn)|set(local)};ax={k:c for k,c in ax.items() if c}
    # Paired rows have identical same-row coefficients. Lifting a row
    # correction with opposite signs on the two endpoints therefore cancels.
    for c in (local,ax):
        if any(c.get((i,j),0)!=c.get((i+3,j+3),0) for i,j in product(range(3),repeat=2)):
            raise ValueError('intrarow coefficients differ')
    neutral=F(3,4)*ax.get((0,3),0)
    if abs(neutral)<F(1,4):raise ValueError('axial neutralizer too small')
    av=s.orbit_average(ax)
    if av:raise ValueError('axial twirl of physical parent does not vanish')
    if sum(map(abs,local.values()))!=1:raise ValueError('incorrect strip cross norm bound')
    if s.orbit_average(local)!={k:z/9 for k,z in s.hcross.items()}:raise ValueError('cross distribution differs from the physical model')
    def transition(c):
        check_action(c,False)
        h,scale=s.action(v,c,False)
        return F(2*s.inner(w,h)[0],nv*scale)
    cross=transition(local);axial=transition(ax)
    trace=F(2*s.inner(v,w)[0],nv)
    print('physical and oriented matrix elements',float(EH),float(cross),float(axial),'seconds',time.monotonic()-started,flush=True)
    ids=(list(range(6)),list(range(9,15)),[0,1,2,9,10,11],[3,4,5,12,13,14])
    f=[]
    for coord in ids:
        f.append(F(marginal_frob(s,coord,v,w),nv**2))
        print('squared marginal residual',len(f),float(f[-1]),'seconds',time.monotonic()-started,flush=True)
    proof=finish(folder,meta,EH,cross,axial,trace,F(nw,nv),step,f)
    file=folder/'receipt.json'
    if file.exists():
        if json.loads(file.read_bytes())!=proof:raise ValueError('retained certificate replay differs')
    else:file.write_text(json.dumps(proof,indent=2)+'\n')
    print('CERTIFIED FULL HERMITIAN CEILING',proof['upper_rounded_up'],'seconds',time.monotonic()-started,flush=True)
    return proof

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('folder',type=Path)
    verify(cli.parse_args().folder)
