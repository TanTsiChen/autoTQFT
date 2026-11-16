"""Physical singlet comparison with both low reference singlets of A and the full B(00) singlet space."""
from fractions import Fraction as F
import json
import numpy as np
from bilayer import ROOT
from certificate import save,sha
from four_row_bound import downward
from strip_index import orbit_frame,expand_frame
from strip_schur_count import audit_dense


def b_transition(act,parts,ham,tag,initial,total):
    geo=orbit_frame(act.states,2,12,3,4);x,y=map(int,tag)
    dst=((total[0]-x)%3,(total[1]-y)%4);kid=f'{dst[0]}{dst[1]}'
    frames=expand_frame(geo,total,initial);q=parts[kid][1][0]
    h=ham[kid][0];v,u=np.linalg.eigh(q.conj().T @ h @ q);f=expand_frame(geo,dst,q @ u)
    digits=(act.states[:,None]//(2**np.arange(11,-1,-1)))%2
    ph=np.exp(-2j*np.pi*np.array([x*(i%3)/3+y*(i//3)/4 for i in range(12)]))
    z=frames*(((.5-digits) @ ph)/np.sqrt(12))[:,None]
    return v,f.conj().T @ z


def calculate(folder,base,rc,trial,vc,matA,angles,ea,bh,bd,bf,parts,ham,act,shift,d,model,build,bindings,total,second_level=False):
    import scalar_krylov
    if build:folder.mkdir(exist_ok=False);save(folder/'model.json',model)
    if base['model']!=sha(folder/'model.json') or base['conditions']!=sha(ROOT/'input/physical_conditions.json'):
        raise ValueError('different product-space model')
    n=bf.shape[1];I=np.eye(n);eye=np.eye(2*n);bvals,bu=np.linalg.eigh(bf.conj().T @ bh @ bf)
    tx=bf @ bu;bb=tx.conj().T @ bd @ tx
    # Every B(00) singlet is retained. Its scalar self-energy stays in P.
    t=np.kron(matA,I)+np.kron(np.eye(2),bb)-float(shift+d)*eye
    p0=np.diag(np.repeat(np.array(list(map(float,ea))),n)+np.tile(bvals,2)+float(shift+d)-1e-6)
    hq=[]
    for ka,byspin in rc.items():
        kx,ky=map(int,ka);kb=f'{(total[0]-kx)%3}{(total[1]-ky)%4}'
        for s,(_,_,eb) in parts[kb].items():
            af=F(byspin[str(s)][2 if (ka=='00' and s==0) else 0])
            hq.append(af+eb+shift+d)
    ef=float(min(hq));scalar_floor=F(rc['00']['0'][2])
    ch=[]
    for tag,mult,sec in vc:
        ener,bmat=b_transition(act,parts,ham,tag,tx,total)
        if max(abs(ener-sec.bvals))>1e-7:raise ValueError('different B vector output ordering')
        ch.append((tag,mult,sec,bmat))
    tag_total=''.join(map(str,total));eta=.0004;eps=np.linalg.norm(angles)+2*parts[tag_total][0][1]+3e-8
    terr=2*(9+5)*eps+3e-6
    lo=min(base['sectors'].values(),key=lambda u:F(u));lo=float(F(lo))-1e-5;hi=ef
    for _ in range(40):
        z=(lo+hi)/2
        if z>=ef-1e-7:hi=z;continue
        weight=np.zeros_like(t,dtype=complex)
        for j,eb in enumerate(bvals):
            off=float(shift+d)+eb-1e-6;floor=float(scalar_floor)+off
            ids=[j,j+n]
            weight[np.ix_(ids,ids)]+=scalar_krylov.upper(z,off,floor,trial)
        gap=ef-z-1e-7
        for tag,mult,sec,bmat in ch:
            # Evaluate the two-column A resolvent once for each outgoing B
            # eigenline. The positive outer product acts in the retained B
            # space. Keeping the full B bra and ket retains coherent mixing.
            g=sec.unweighted(z,float(shift+d))
            for gram,row in zip(g,bmat):
                weight+=(1+eta)*3*mult*np.kron(gram,np.outer(row.conj(),row))
        weight+=((1+1/eta)*(45*eps)**2+2e-5)*eye/gap
        pred=t+weight
        x=np.linalg.solve(pred,t)
        val=p0-z*eye+t @ x+x.conj().T @ t-x.conj().T @ pred @ x
        ev,er=audit_dense((val+val.conj().T)/2)
        # The input error multiplies the operator norm of X. A complete
        # audited Gram spectrum gives a small certified norm even when
        # the number of retained columns is large.
        xx=x.conj().T @ x;vv,xe=audit_dense((xx+xx.conj().T)/2)
        nx=np.sqrt(max(0.,vv[-1]+xe+1e-9))
        slack=terr*(2*nx+nx**2)+3e-6*(1+nx**2/gap)+er
        if ev[int(second_level)]>=slack:lo=z
        else:hi=z
    lower=downward(lo,9);sectors=dict(base['sectors']);key=tag_total+':0';sectors[key]=str(max(F(sectors[key]),lower))
    rec=dict(model=base['model'],conditions=base['conditions'],scope='global-ground-energy',units='total/J_ref',shape=[3,4],
             lower=str(min(map(F,sectors.values()))),sectors=sectors,singlet=str(lower),B_dimension=n,complement=ef,
             bindings=bindings,spin_count=bindings['spin'],sector=key)
    if second_level:
        rec=dict(model=base['model'],conditions=base['conditions'],scope='physical-sector-eigenvalue-count',
                 units='total/J_ref',shape=[3,4],sector=key,at_most_one_below=str(lower),
                 B_dimension=n,complement=ef,bindings=bindings)
    if build:save(folder/'construction.json',rec)
    else:
        if rec!=json.loads((folder/'construction.json').read_bytes()):raise ValueError('full B-singlet shorting changed')
        save(folder/'receipt.json',rec)
    if second_level:
        print('physical second level >=',float(lower),'complement',ef,flush=True)
        return
    print('full B singlets with two low A singlets',n,'physical singlet',float(lower),'global',float(F(rec['lower'])),flush=True)
