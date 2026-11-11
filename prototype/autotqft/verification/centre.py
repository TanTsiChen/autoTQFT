"""Exact admission of a tensor-closed subcategory of a unitary centre.

The compact presentation supplies all half-braidings and all fusion inclusions.
Acceptance uses the maintained complete NF predicate, a positive parent metric,
centre coherence, simple-object Hom spaces, complete tensor decompositions and
coordinate transport. Producer verdicts and prose are not premises.
"""
from copy import deepcopy
from itertools import product

from autotqft.backends.centre_coordinates import CentreCoordinates
from autotqft.backends.cyclotomic import UndecidedArithmetic
from autotqft.backends.fusion_coordinates import FusionCoordinates, require
from autotqft.evidence.exact_json import loads_source_json
from autotqft.verification import category, fusion_metric
from autotqft.verification.fusion_braid_paths import FusionData


def _observer(progress):
    def emit(stage, **values):
        if progress:
            try:progress({'stage':stage,**values})
            except Exception:pass
    return emit


def _object_coherence(centre, obj):
    parent,k=centre.parent,centre.k
    ri={key:{v:i for i,v in enumerate(obj.rows(*key))} for key in obj.gamma}
    ci={key:{v:i for i,v in enumerate(obj.cols(*key))} for key in obj.gamma}
    def entry(x,q,z,h,nu,w,l,mu):
        return obj.gamma[x,q][ri[x,q][z,h,nu]][ci[x,q][w,l,mu]]
    def associator(position,a,b,d):
        left=[];right=[];blocks=[]
        for z,h in obj.copies:
            args=((z,a,b),(a,z,b),(a,b,z))[position]+(d,)
            ll,rr,f=parent.block(*args)
            blocks.append((len(left),len(right),f,parent.inverse(*args)))
            left.extend((z,h,e,i,j) for e,i,j in ll)
            right.extend((z,h,e,i,j) for e,i,j in rr)
        f=[[k.zero for _ in right] for _ in left]
        fi=[[k.zero for _ in left] for _ in right]
        for l,r,ff,ii in blocks:
            for i,row in enumerate(ff):
                for j,v in enumerate(row):f[l+i][r+j]=v
            for i,row in enumerate(ii):
                for j,v in enumerate(row):fi[r+i][l+j]=v
        return left,right,f,fi
    for (x,q),matrix in obj.gamma.items():
        require(k.mm(k.inverse(matrix),matrix)==k.eye(len(matrix)), 'singular half-braiding')
        if x==parent.unit:
            require(obj.rows(x,q)==obj.cols(x,q) and matrix==k.eye(len(matrix)),
                    'half-braiding with the tensor unit is not the identity')
    count=coordinates=0
    # Full first- and second-input domains; this is not a sampled hexagon.
    for a,b,d in product(parent.labels,repeat=3):
        l1,r1,f1,fi1=associator(0,a,b,d)
        if not l1:continue
        l2,r2,f2,fi2=associator(1,a,b,d)
        l3,r3,f3,fi3=associator(2,a,b,d)
        ga=[[entry(a,e,z,h,mu,w,l,i) if e==f and nu==j else k.zero
             for w,l,f,i,j in l2] for z,h,e,mu,nu in l1]
        gb=[[entry(b,f,z,h,mu,w,l,i) if f==e and nu==j else k.zero
             for w,l,e,i,j in r3] for z,h,f,mu,nu in r2]
        direct=[[entry(e,d,z,h,nu,w,l,j) if e==f and mu==i else k.zero
                 for w,l,f,i,j in l3] for z,h,e,mu,nu in r1]
        actual=k.mm(k.mm(k.mm(k.mm(fi1,ga),f2),gb),fi3)
        require(actual==direct, 'half-braiding coherence fails '+str((obj.label,a,b,d)))
        count+=1;coordinates+=len(direct)**2
    return count,coordinates


def _simple_homs(centre):
    k,parent=centre.k,centre.parent;processed=0
    for a,b in product(centre.labels,repeat=2):
        target,source=centre.objects[a],centre.objects[b]
        variables=[(q,j,h) for q in parent.labels for j in target.by_parent[q] for h in source.by_parent[q]]
        # Identity gives the one-dimensional lower bound when a=b. A full
        # invertible minor supplies the upper bound; no expected fusion rank
        # or old Hom verdict is trusted.
        needed=len(variables)-int(a==b);pivots={}
        require(needed>=0,'empty endomorphism space')
        if not needed:continue
        for x in centre.generators:
            for row in centre.equations(target,source,x,variables):
                processed+=1
                while row:
                    j=min(row)
                    if j not in pivots:
                        inverse=k.inv(row[j]);pivots[j]={h:k.mul(v,inverse) for h,v in row.items()}
                        break
                    value=row[j]
                    for h,v in pivots[j].items():
                        row[h]=row.get(h,k.zero)-k.mul(value,v)
                        if not row[h]:del row[h]
                if len(pivots)==needed:break
            if len(pivots)==needed:break
        require(len(pivots)==needed,'objects are not certified simple and pairwise nonisomorphic')
    return processed


def _pair(centre,a,b):
    k,parent=centre.k,centre.parent
    for q in parent.labels:
        labels,matrix,inverse=centre.decomposition(a,b,q)
        if matrix:
            require(k.mm(inverse,matrix)==k.eye(len(matrix)), 'incomplete tensor decomposition')
    checked=0
    # Naturality on a proved generating set implies naturality on its tensor
    # products and simple summands. Object coherence was checked in full above.
    for x in centre.generators:
        for q in parent.labels:
            factors=centre.tensor_half_braiding_factors(a,b,x,q)
            if factors is None:continue
            for c in centre.labels:
                source=centre.objects[c]
                if not centre.n(a,b,c) or (x,q) not in source.gamma:continue
                for alpha in range(centre.n(a,b,c)):
                    def lift(basis,source_basis):
                        return [[centre.inclusion(a,b,c,alpha,e).get(
                            (centre.tensor_index(a,b,e)[i,j,mu],h),k.zero)
                            if e==z and nu==beta else k.zero for z,h,beta in source_basis]
                            for i,j,e,mu,nu in basis]
                    dl=lift(factors['left'],source.rows(x,q))
                    dr=lift(factors['right'],source.cols(x,q))
                    # gamma_ab = F1 Gb Fi2 Ga F3. Instead of expanding it,
                    # multiply the complete naturality identity on the left
                    # by Gb^-1 F1^-1, then evaluate both skinny-column sides.
                    left=k.mm(factors['Fi2'],k.mm(factors['Ga'],k.mm(factors['F3'],dr)))
                    right=k.mm(factors['Gbi'],k.mm(factors['Fi1'],k.mm(dl,source.gamma[x,q])))
                    require(left==right,'fusion inclusion is not a centre morphism '+str((a,b,c,x,q,alpha)))
                    checked+=len(left)*len(left[0])
    return checked


_PAIR_CENTRE=None


def _pair_worker_init(centre):
    # Private worker state, inherited once through fork, never a saved verdict.
    global _PAIR_CENTRE
    _PAIR_CENTRE=centre


def _pair_worker(pair):return _pair(_PAIR_CENTRE,*pair)


def _all_pairs(centre,workers,emit):
    pairs=list(product(centre.labels,repeat=2));total=len(pairs)
    require(type(workers) is int and workers>=1,'positive exact worker count required')
    if workers==1:
        residuals=0
        for i,(a,b) in enumerate(pairs):
            emit('centre_fusion_pair_start',objects=[a,b],completed=i,total=total)
            residuals+=_pair(centre,a,b)
            emit('centre_fusion_pair_verified',objects=[a,b],completed=i+1,total=total)
        return residuals
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor,as_completed
    if 'fork' not in multiprocessing.get_all_start_methods():
        raise UndecidedArithmetic('parallel centre check requires fork; use workers=1 on this runtime')
    emit('centre_fusion_pairs_start',workers=workers,total=total)
    pool=ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork'),
                             initializer=_pair_worker_init,initargs=(centre,))
    futures={pool.submit(_pair_worker,pair):pair for pair in pairs}
    residuals=completed=0
    try:
        for future in as_completed(futures):
            residuals+=future.result();completed+=1
            emit('centre_fusion_pair_verified',objects=list(futures[future]),completed=completed,total=total)
    finally:
        pool.shutdown(wait=True,cancel_futures=True)
    require(completed==total,'incomplete parallel tensor-pair verification')
    return residuals


def _subcategory(centre, progress=None, workers=1):
    """Internal algebra checks; this alone does NOT admit the parent category."""
    emit=_observer(progress);k,parent=centre.k,centre.parent
    unit=centre.objects[centre.unit]
    require(unit.copies==((parent.unit,0),),'centre unit does not restrict to the parent unit')
    require(all(matrix==k.eye(len(matrix)) for matrix in unit.gamma.values()), 'nontrivial centre tensor unit')
    for a,b in product(centre.labels,repeat=2):
        require(centre.n(centre.unit,a,b)==centre.n(a,centre.unit,b)==int(a==b),'unit fusion rules fail')
        require(centre.n(a,b,centre.unit)==centre.n(b,a,centre.unit),'dual channels disagree')
    for a in centre.labels:
        require(sum(centre.n(a,b,centre.unit) for b in centre.labels)==1,'dual object missing or ambiguous')
    blocks=coordinates=0
    for i,a in enumerate(centre.labels):
        emit('centre_object_start',object=a,completed=i,total=len(centre.labels))
        nb,nc=_object_coherence(centre,centre.objects[a]);blocks+=nb;coordinates+=nc
        emit('centre_object_verified',object=a,completed=i+1,total=len(centre.labels),coordinates=nc)
    emit('centre_homs_start',ordered_pairs=len(centre.labels)**2)
    hom_rows=_simple_homs(centre)
    emit('centre_homs_verified',ordered_pairs=len(centre.labels)**2,elimination_rows=hom_rows)
    residuals=_all_pairs(centre,workers,emit)
    return {'simple_objects':len(centre.labels),'half_braiding_blocks':sum(len(o.gamma) for o in centre.objects.values()),
            'coherence_blocks':blocks,'coherence_coordinates':coordinates,
            'ordered_tensor_decompositions':len(centre.labels)**2,'inclusion_residuals':residuals,
            'simple_hom_elimination_rows':hom_rows,'naturality_generators':list(centre.generators)}


def _bind_window(centre, window, progress=None):
    emit=_observer(progress);cat=FusionData(window);k=centre.k
    require(cat.labels==centre.labels and cat.unit==centre.unit and cat.k.n==k.n,
            'computational window has different labels, unit or physical field')
    require({key:n for key,n in cat.N.items() if n}=={key:n for key,n in centre.N.items() if n},
            'computational window has different fusion rules')
    scalars=0
    for i,key in enumerate(cat.fdata):
        emit('centre_F_binding_start',objects=list(key),completed=i,total=len(cat.fdata))
        left,right,matrix=centre.F(*key);ll,rr,expected,_=cat.f(*key)
        require(left==ll and right==rr,'associator bases differ from the centre decomposition')
        require([[k.base(v) for v in row] for row in matrix]==expected,'F coordinates differ from the admitted centre')
        scalars+=len(left)*len(right)
        emit('centre_F_bound',objects=list(key),completed=i+1,total=len(cat.fdata))
    for key in cat.rdata:
        actual=centre.R(*key);expected=cat.r(*key)
        require([[k.base(v) for v in row] for row in actual]==expected,'R coordinates differ from the admitted centre')
        scalars+=len(actual)**2
    return {'F_blocks':len(cat.fdata),'R_blocks':len(cat.rdata),'scalar_coordinates':scalars,
            'basis_binding':'exact supplied order; no inferred gauge equivalence'}


def verify(parent_raw, metric, data, pairs, window, *, environment=None, progress=None, workers=1,
           fermionic_structure=None, native_new_session=True):
    """Check original data, not a saved category verdict or injectable checker.

    pairs is a single-pass iterable of ordinary mathematical pair records. It
    is fully decoded before verification; no later producer is invoked.
    """
    emit=_observer(progress)
    metric,data,window=deepcopy(metric),deepcopy(data),deepcopy(window)
    fermionic_structure=deepcopy(fermionic_structure)
    emit('parent_NF_start',input_bytes=len(parent_raw))
    checked=category.verify(parent_raw,braided=False,environment=environment,progress=progress,
                            native_new_session=native_new_session)
    if checked.outcome!='PROVED':
        raise UndecidedArithmetic('complete parent NF was not proved: '+str(checked.checks[-1]))
    emit('parent_NF_verified',checks=checked.checks)
    parent=FusionCoordinates(loads_source_json(parent_raw),data['conductor'])
    emit('parent_metric_start')
    metric_result=fusion_metric.verify(parent,metric,progress=lambda event:emit(event.pop('stage'),**event))
    emit('centre_coordinates_start')
    centre=CentreCoordinates(parent,data,pairs)
    emit('centre_coordinates_loaded',objects=len(centre.labels),pairs=len(centre.pairs))
    centre_result=_subcategory(centre,progress,workers)
    binding=_bind_window(centre,window,progress)
    # scientific-ref:Galindo_unitary_centre_equivalence@1209_2022v3
    # Equivalence with the unitary centre, not equality of the two centres:
    # stored half-braidings need not be unitary in their given coordinates.
    result={'claim':'unitarizable_braided_fusion_category_with_bound_computational_coordinates',
            'parent_NF':{'checks':checked.checks,'runtime':checked.runtime},
            'positive_parent_metric':metric_result,'centre_subcategory':centre_result,
            'computational_coordinate_binding':binding,
            'unitarity':'transport along the equivalence with the unitary centre',
            'nonclaims':['nondegeneracy or modularity','classification or novelty','Euclidean-unitary supplied bases']}
    if fermionic_structure is not None:
        from autotqft.verification.fermion_encoding import check_structure
        emit('fermionic_structure_start')
        result['fermionic_structure']=check_structure(centre,fermionic_structure,progress=progress)
        result['physical_structure']='unitary modular ambient category with a specified super-modular fermion centralizer'
        result['nonclaims'].remove('nondegeneracy or modularity')
        emit('fermionic_structure_verified',rank=result['fermionic_structure']['sector_rank'])
    return result
