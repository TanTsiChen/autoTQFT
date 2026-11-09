"""Recover selected bulk half-braidings and exact three-anyon operations.

No Hamiltonian is introduced. The parent UFC and its previously certified
central idempotents are inputs. Derived half-braidings are independently checked
against all parent fusion objects, with every multiplicity retained.
"""
import argparse
from functools import lru_cache
import hashlib
import itertools
import json
import lzma
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
CERT = ROOT/'certificates/rprime4-topological'
sys.path.insert(0,str(CERT))
from centre import mm, matrix, identity
from ufc.verify import (Category, Metric, LABELS, ZERO, ONE, W, RADICAL_BASIS,
                        decode, encode, mul, power, conjugate, inverse_matrix,
                        positive_lower_bound, require, CertificateError,
                        transport, GALOIS_POWERS)


def read(path):
    raw=path.read_bytes()
    return json.loads(lzma.decompress(raw) if path.suffix=='.xz' else raw)


def scale(m,s):
    return [[mul(x,s) for x in row] for row in m]


def minus(a,b):
    return [[x-y for x,y in zip(r,s)] for r,s in zip(a,b)]


def trace(m):
    return sum((row[i] for i,row in enumerate(m)),ZERO)


def mpow(m,n):
    out=identity(len(m))
    while n:
        if n%2: out=mm(out,m)
        m=mm(m,m); n//=2
    return out


def enc(m):
    return [[encode(x) for x in row] for row in m]


def galois(x,k):
    return sum((x[j]*power(W,k*j) for j in range(len(x))),ZERO)


def commutant_dimension(a,b):
    d=len(a); rows=[]
    for m in (a,b):
        for i,j in itertools.product(range(d),repeat=2):
            row=[ZERO for _ in range(d*d)]
            for k in range(d):
                row[i*d+k]+=m[k][j]
                row[k*d+j]-=m[i][k]
            rows.append(row)
    pivot=0
    for col in range(d*d):
        match=next((i for i in range(pivot,len(rows)) if rows[i][col]),None)
        if match is None: continue
        rows[pivot],rows[match]=rows[match],rows[pivot]
        inv=power(rows[pivot][col],-1)
        rows[pivot]=[mul(x,inv) for x in rows[pivot]]
        for i in range(pivot+1,len(rows)):
            if rows[i][col]:
                factor=rows[i][col]
                rows[i]=[x-mul(factor,y) for x,y in zip(rows[i],rows[pivot])]
        pivot+=1
    return d*d-pivot


def infinite_order_witness(a,b):
    ai,bi=inverse_matrix(a),inverse_matrix(b)
    words={'A B^-1':mm(a,bi), 'A B A^-1 B^-1':mm(mm(mm(a,b),ai),bi)}
    result=[]
    for name,m in words.items():
        found=False
        for exponent in (1,2,3,4):
            t=trace(mpow(m,exponent))
            for k in (5,7,11,13,17,19,23):
                conjugated=galois(t,k)
                excess=mul(conjugated,conjugate(conjugated))-len(m)**2*ONE
                try: lower=positive_lower_bound(excess)
                except CertificateError: continue
                result.append({'word':name,'word_power':exponent,'trace':encode(t),'galois_power':k,
                               'conjugate_trace_squared_minus_dimension_squared':encode(excess),
                               'strict_positive_lower_bound':str(lower),
                               'reason':'finite-order eigenvalues and all Galois conjugates have modulus one',
                               'projective_scope':'word determinant is one because A and B are conjugate'})
                found=True;break
            if found:break
    return result


def fusion_measurements(a,b,oid,target,fusion,spectrum):
    n=fusion['fusion_rules'];groups={}
    for c in fusion['bosonic_indices']:
        count=n[oid-1][oid-1][c-1]*n[c-1][oid-1][target-1]
        if count:
            phase=(spectrum[c-1]['twist_exponent_mod24']-2*spectrum[oid-1]['twist_exponent_mod24'])%24
            group=groups.setdefault(phase,{'centre_ids':[],'rank':0})
            group['centre_ids'].append(c);group['rank']+=count
    phases=sorted(groups);ident=identity(len(a));m=mm(a,a)
    projectors=[]
    for phase in phases:
        p=ident
        for other in phases:
            if other!=phase:
                p=mm(p,scale(minus(m,scale(ident,power(W,other))),
                             power(power(W,phase)-power(W,other),-1)))
        require(mm(p,p)==p and trace(p)==groups[phase]['rank']*ONE,'fusion spectral projector')
        projectors.append(p)
    require([[sum((p[i][j] for p in projectors),ZERO) for j in range(len(a))]
             for i in range(len(a))]==ident,'complete fusion spectral projectors')
    bi=inverse_matrix(b);probabilities=[]
    for phase,p in zip(phases,projectors):
        moved=mm(mm(b,p),bi)
        row=[trace(mm(q,moved))/groups[phase]['rank'] for q in projectors]
        require(sum(row,ZERO)==ONE,'normalized conditional probabilities')
        for probability in row:
            require(conjugate(probability)==probability,'real probability')
            if probability!=ZERO:positive_lower_bound(probability)
            if probability!=ONE:positive_lower_bound(ONE-probability)
        probabilities.append([encode(x) for x in row])
    return {'protocol':'prepare a definite first-pair fusion outcome, exchange second and third anyons, measure first-pair fusion outcome',
            'groups':[dict(monodromy_exponent_mod24=phase,**groups[phase]) for phase in phases],
            'probabilities_rows_initial_columns_final':probabilities,
            'preparation':'pure state when rank=1; normalized projector mixture otherwise',
            'resolution':'coincident twists are grouped; singleton groups resolve individual anyon fusion outcomes'}


class Probe:
    def __init__(self):
        manifest=read(CERT/'manifest.json')
        names=['ufc/category.spec.json.xz','ufc/unitary-witness.json',
               'data/kernel.json.xz','data/splitting.json.xz','data/spectrum.json',
               'data/fusion.json.xz','data/central-lifts.json']
        self.hashes={}
        for name in names:
            digest=hashlib.sha256((CERT/name).read_bytes()).hexdigest()
            require(digest==manifest['files'][name], 'certificate input binding: '+name)
            self.hashes[name]=digest
        self.cat=Category(read(CERT/names[0]));self.cat.check_domain()
        self.metric=Metric(self.cat,read(CERT/names[1]))
        self.kernel,self.split,self.spectrum,self.fusion=(read(CERT/name) for name in names[2:6])
        self.K=matrix(self.kernel['kernel'])
        self.G=72*ONE+48*RADICAL_BASIS[1]
        self.dims={a:ONE if i<4 else 4*ONE+3*RADICAL_BASIS[1] for i,a in enumerate(LABELS)}
        lifts=read(CERT/'data/central-lifts.json')
        self.invertible_lifts={item['label']:{a:transport(decode(v),GALOIS_POWERS)
                                            for a,v in zip(LABELS,item['half_braiding'])}
                               for item in lifts['lifts']}

    @lru_cache(None)
    def inverse_F(self,a,b,c,d):
        f=self.cat.block(a,b,c,d)[2]
        return inverse_matrix(f)

    def half_braiding(self,oid):
        obj=self.spectrum['objects'][oid-1]
        require(obj['tube_module_dimension']==1,'single parent simple required')
        z=LABELS[obj['restriction'].index(1)]
        column=[row[oid-1] for row in self.split['primitive_idempotents_in_kernel_coordinates']]
        require(not any(decode(x[1]) for x in column),'base-field central lift')
        element=mm(self.K,[[decode(x[0])] for x in column])
        gamma={(a,q):[[ZERO for _ in range(self.cat.n(a,z,q))]
                      for _ in range(self.cat.n(z,a,q))]
               for a,q in itertools.product(LABELS,repeat=2) if self.cat.n(a,z,q)}
        for basis,entry in zip(self.kernel['diagonal_tube_basis'],element):
            i,j,a,q,mu,nu=basis
            if LABELS[i-1]!=z:
                require(entry[0]==ZERO,'central support outside restriction')
                continue
            a,q=LABELS[a-1],LABELS[q-1]
            gamma[a,q][nu-1][mu-1]=mul(mul(self.G,power(self.dims[a],-1)),entry[0])
        return z,gamma

    def check_identification(self,oid,z,gamma):
        obj=self.spectrum['objects'][oid-1]
        twist=mul(sum((mul(self.dims[q],trace(g)) for (a,q),g in gamma.items() if a==z),ZERO),
                  power(self.dims[z],-1))
        require(twist==power(W,obj['twist_exponent_mod24']),'ribbon twist identifies chosen central lift')
        for a in ('g','h'):
            q=next(q for q in LABELS if self.cat.n(a,z,q))
            require(mul(gamma[a,q][0][0],self.invertible_lifts[a][z])==obj[a+'_monodromy']*ONE,
                    'monodromy identifies bosonic/fermionic sector')
        return {'twist_exponent_mod24':obj['twist_exponent_mod24'],
                'g_monodromy':obj['g_monodromy'],'h_monodromy':obj['h_monodromy']}

    def check_half_braiding(self,z,gamma):
        require(gamma['1',z]==[[ONE]],'half-braiding unit')
        metric_coordinates=0
        for (a,q),g in gamma.items():
            hs=self.metric.gram[a,z,q]; ht=self.metric.gram[z,a,q]
            for i,j in itertools.product(range(len(hs)),repeat=2):
                residual=[ZERO]*4
                for k,(coef,exponent) in enumerate(ht):
                    residual[exponent]+=mul(mul(conjugate(g[k][i]),coef),g[k][j])
                if i==j:
                    coef,exponent=hs[i];residual[exponent]-=coef
                require(not any(residual),'half-braiding metric isometry')
                metric_coordinates+=1
        blocks=coordinates=0
        for a,b,d in itertools.product(LABELS,repeat=3):
            l1,r1,f1=self.cat.block(z,a,b,d)
            if not l1: continue
            l2,r2,f2=self.cat.block(a,z,b,d)
            l3,r3,f3=self.cat.block(a,b,z,d)
            ga=[[gamma[a,e][mu-1][i-1] if e==f and nu==j else ZERO
                 for f,i,j in l2] for e,mu,nu in l1]
            gb=[[gamma[b,f][mu-1][i-1] if f==e and nu==j else ZERO
                 for e,i,j in r3] for f,mu,nu in r2]
            direct=[[gamma[e,d][nu-1][j-1] if e==f and mu==i else ZERO
                     for f,i,j in l3] for e,mu,nu in r1]
            composed=mm(mm(mm(mm(self.inverse_F(z,a,b,d),ga),f2),gb),self.inverse_F(a,b,z,d))
            require(composed==direct,'half-braiding coherence '+str((z,a,b,d)))
            blocks+=1;coordinates+=len(direct)**2
        return {'coherence_blocks':blocks,'coherence_coordinates':coordinates,
                'exact_metric_coordinates':metric_coordinates}

    def braid(self,oid,z,gamma,total):
        left,right,f=self.cat.block(z,z,z,total)
        a=[[gamma[z,e][mu-1][i-1] if e==q and nu==j else ZERO
            for q,i,j in left] for e,mu,nu in left]
        middle=[[gamma[z,e][mu-1][i-1] if e==q and nu==j else ZERO
                 for q,i,j in right] for e,mu,nu in right]
        b=mm(mm(f,middle),self.inverse_F(z,z,z,total))
        require(mm(mm(a,b),a)==mm(mm(b,a),b),'exact braid relation')
        require(mpow(a,48)==identity(len(a)) and mpow(b,48)==identity(len(b)),
                'exchange eigenvalues are 48th roots')
        n=self.fusion['fusion_rules'];ids=self.fusion['bosonic_indices']
        constituents=[]
        for c in ids:
            multiplicity=sum(n[oid-1][oid-1][e-1]*n[e-1][oid-1][c-1] for e in ids)
            restriction=self.spectrum['objects'][c-1]['restriction'][LABELS.index(total)]
            if multiplicity*restriction:
                constituents.append({'bulk_total_id':c,'fusion_space_dimension':multiplicity,
                                     'parent_restriction_multiplicity':restriction})
        require(sum(x['fusion_space_dimension']*x['parent_restriction_multiplicity']
                    for x in constituents)==len(a),'bulk-to-parent fusion space dimension')
        if len(constituents)==1:
            target=constituents[0]['bulk_total_id']
            exponent=(self.spectrum['objects'][target-1]['twist_exponent_mod24']-
                      3*self.spectrum['objects'][oid-1]['twist_exponent_mod24'])%24
            require(mpow(mm(a,b),3)==scale(identity(len(a)),power(W,exponent)),
                    'full twist on fixed bulk total')
        result={'parent_total':total,'dimension':len(a),'bulk_constituents':constituents,
                'A':enc(a),'B':enc(b),'fusion_path_basis':left,
                'commutant_dimension':commutant_dimension(a,b),
                'infinite_order_witnesses':infinite_order_witness(a,b)}
        if len(constituents)==1 and constituents[0]['parent_restriction_multiplicity']==1:
            result['fusion_measurement']=fusion_measurements(a,b,oid,constituents[0]['bulk_total_id'],
                                                            self.fusion,self.spectrum['objects'])
        return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--objects',type=int,nargs='+',default=[5,8,10,11,31,33])
    args=parser.parse_args();started=time.perf_counter();p=Probe()
    record={'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'input_sha256':p.hashes,'arithmetic':'exact rational arithmetic in Q(zeta_24)',
            'dependencies':['existing parent unitary category certificate',
                            'existing primitive-central-idempotent certificate'],
            'objects':[],'scope':'selected exact half-braidings and B3 representations, not full centre F,R export'}
    calibrations=0
    for obj in p.spectrum['objects']:
        if obj['FPdim_pair_1_d']!=[1,0]:continue
        z,g=p.half_braiding(obj['id'])
        for (a,q),block in g.items():
            require(block==[[p.invertible_lifts[z][a]]],'known invertible half-braiding calibration')
            calibrations+=1
    record['invertible_calibration_coordinates']=calibrations
    for oid in args.objects:
        z,gamma=p.half_braiding(oid)
        print('reconstructed',oid,z,flush=True)
        checks=p.check_half_braiding(z,gamma)
        identification=p.check_identification(oid,z,gamma)
        print('verified half-braiding',oid,checks,flush=True)
        item={'centre_object_id':oid,'parent_object':z,'checks':checks,'identification':identification,
              'half_braidings':{'|'.join(key):enc(g) for key,g in gamma.items()},'braid_sectors':[]}
        for total in LABELS[:4]:
            answer=p.braid(oid,z,gamma,total)
            item['braid_sectors'].append(answer)
            print('B3',oid,total,'commutant',answer['commutant_dimension'],
                  'infinite witnesses',len(answer['infinite_order_witnesses']),flush=True)
        record['objects'].append(item)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(record,indent=2)+'\n')
    record['elapsed_seconds']=time.perf_counter()-started
    args.output.write_text(json.dumps(record,indent=2)+'\n')
    print('completed',record['elapsed_seconds'],flush=True)


if __name__=='__main__':main()
