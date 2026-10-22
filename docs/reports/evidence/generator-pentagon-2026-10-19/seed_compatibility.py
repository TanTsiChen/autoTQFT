"""Necessary generator-seed pentagons, not category acceptance.

For P(a,b,c,d), first-a, first-b and first-f F suffice whenever f is the
unit or an already supplied generator. A nonzero exact residual rules out
extensions preserving those values; vanishing selected rows proves no existence.
Use ordinary full pentagon contractions, without a propagation/inverse theorem.
"""
import argparse
from collections.abc import Mapping
from functools import cache
from itertools import product
import json
from math import prod
from pathlib import Path
import resource
import sys
import time

from autotqft.completion.pentagon import pentagon_coordinates, pentagon_terms
from obstruction_audit import Radicals, require, selected
from sympy.polys.matrices import DomainMatrix


# This experiment's selected original inputs, not a maintained input contract.
SOURCES = [f"data/rank11-generator-one-isometry-source{peer}-v1.json.gz"
           for peer in (16, 15, 20)]
FIELD = dict(conductor=35, embedding="z=exp(2*pi*i/35)",
             coordinates="ascending rational coefficient pairs")


def key_text(key):
    return "|".join(map(str, key))


def block_checks(K, N, recovered):
    """Account for every coordinate and invertibility of each recovered block."""
    labels, records = range(len(N)), []
    for a,b,c,d in sorted({k[:4] for k in recovered}):
        left = [(e,i,j) for e in labels for i in range(1, N[a][b][e]+1)
                for j in range(1, N[e][c][d]+1)]
        right = [(f,k,ell) for f in labels for k in range(1, N[b][c][f]+1)
                 for ell in range(1, N[a][f][d]+1)]
        require(len(left) == len(right), "non-square recovered block")
        keys = {(a,b,c,d,e,f,i,j,k,ell) for e,i,j in left for f,k,ell in right}
        require(keys == {key for key in recovered if key[:4] == (a,b,c,d)},
                "recovered block has missing or extra coordinates")
        matrix = DomainMatrix([[recovered[(a,b,c,d,e,f,i,j,k,ell)]
                                for f,k,ell in right] for e,i,j in left],
                              (len(left), len(right)), K)
        determinant = matrix.det()
        records.append(dict(block=(a,b,c,d), dimension=len(left),
                            invertible=bool(determinant), determinant=determinant))
    return records


def evaluate(K, terms, read):
    result = K.zero
    for sign, keys in terms:
        # Read every factor, including explicit zeros. Missing is never zero.
        values = [read(key) for key in keys]
        result += K.convert(sign) * prod(values, start=K.one)
    return result


def unit_value(K, unit, key):
    a,b,c,d,e,f,i,j,k,l = key
    if a == unit:
        return K.convert(int(e == b and f == d and j == k))
    if b == unit:
        return K.convert(int(e == a and f == c and j == l))
    if c == unit:
        return K.convert(int(e == d and f == b and i == l))
    raise KeyError(key)


def tree_residual(K, labels, unit, fusion, read, coordinate):
    """Independent row-vector fusion-tree rotations, no pentagon_terms call."""
    from matrix_controls import Trees

    a,b,c,d,e,f,g,k,l,m1,m2,m3,n1,r1,r2 = coordinate
    # The existing tree owner uses string leaves; its arithmetic is replaced
    # with the supplied exact field, not its known-example coefficient parser.
    text = {label:str(i) for i,label in enumerate(labels)}
    original = {v:k for k,v in text.items()}

    class Supplied(Trees):
        def __init__(self):
            self.K, self.labels, self.unit = K, tuple(text.values()), text[unit]
            self.N = {tuple(text[a] for a in key):n for key,n in fusion.items()}
            self.states = cache(self.states)

        def f(self, *key):
            return read(tuple(original[x] for x in key[:6]) + key[6:])

    calc = Supplied()
    a,b,c,d,e,f,g,k,l = (text[x] for x in (a,b,c,d,e,f,g,k,l))
    start = (((a,b),c),d)
    end = (a,(b,(c,d)))
    row = (e,m3,(g,m2,(f,m1,(a,),(b,)),(c,)),(d,))
    col = (e,r2,(a,),(k,r1,(b,),(l,n1,(c,),(d,))))
    require(row in calc.states(start,e) and col in calc.states(end,e),
            "inadmissible independent tree boundary")

    def path(trees):
        vector = {row:K.one}
        for before,after in zip(trees,trees[1:]):
            next_vector = {}
            for target in calc.states(after,e):
                value = sum((v*calc.coefficient(before,after,source,target)
                             for source,v in vector.items()),K.zero)
                if value:
                    next_vector[target] = value
            vector = next_vector
        return vector.get(col,K.zero)

    return (path([start,((a,b),(c,d)),end]) -
            path([start,((a,(b,c)),d),(a,((b,c),d)),end]))


def source(archives):
    name = "data/nrw-rank11-13-1-v1.json"
    dense = selected(archives/"member-19.tar.gz",[name])[name]["N"]
    labels = tuple(range(len(dense)))
    N = {(a,b,c):n for a,p in enumerate(dense) for b,row in enumerate(p)
         for c,n in enumerate(row) if n}
    require(len(labels) == 11 and max(N.values()) == 4, "wrong research input")
    require(all(dense[0][a][b] == dense[a][0][b] == int(a == b)
                for a,b in product(labels,repeat=2)), "strict units disagree")
    originals = selected(archives/"member-13.tar.gz",SOURCES)
    for raw in originals.values():
        require(raw["N"] == dense and raw["field"] == FIELD,
                "source fusion/field mismatch")
    Q, used = Radicals([]), {}
    K = Q.K

    @cache
    def read(key):
        if 0 in key[:3]:
            return unit_value(K,0,key)
        require(key[0] == 1, "not a seed-only query")
        found = [(name,raw["F"][key_text(key)]) for name,raw in originals.items()
                 if key_text(key) in raw["F"]]
        require(bool(found), f"missing original seed coordinate {key}")
        value = Q.dec(found[0][1])
        require(all(Q.dec(raw) == value for _,raw in found[1:]),
                "conflicting original seed values")
        used[key] = dict(coordinate=key,coefficient=Q.enc(value),
                         sources=[name for name,_ in found])
        return value

    class Seed(Mapping):
        def __init__(self):
            self.coordinates = {tuple(map(int,key.split("|")))
                                for raw in originals.values() for key in raw["F"]}
        def __iter__(self):
            return iter(self.coordinates)
        def __len__(self):
            return len(self.coordinates)
        def __getitem__(self,key):
            if key not in self.coordinates:
                raise KeyError(key)
            return read(key)

    return Q,labels,N,read,used,Seed()


def audit(archives, tail):
    start = time.monotonic()
    Q,labels,N,read,used,_ = source(archives)
    K = Q.K
    inputs = (1,1,*tail)
    coordinates = [c for c in pentagon_coordinates(labels,N,inputs=inputs)
                   if c[5] in (0,1)]
    require(bool(coordinates), "empty selected domain")
    checked, witness, block = 0, None, None
    for coordinate in coordinates:
        if coordinate[4] != block:
            block = coordinate[4]
            print(f"seed pentagon {inputs}, output {block}, checked {checked}/{len(coordinates)}",
                  file=sys.stderr,flush=True)
        terms = list(pentagon_terms(labels,N,coordinate))
        value = evaluate(K,terms,read)
        checked += 1
        if value:
            witness = dict(coordinate=coordinate,residual=Q.enc(value),
                           terms=len(terms),factor_occurrences=sum(len(keys) for _,keys in terms))
            required = {key for _,keys in terms for key in keys}
            witness["original_values"] = [used[key] for key in sorted(required) if key in used]
            witness["unit_coordinates"] = [key for key in sorted(required) if 0 in key[:3]]
            independent = tree_residual(K,labels,0,N,read,coordinate)
            require(independent == value, "independent tree residual differs")
            witness["independent_tree_equal"] = True
            break
    return dict(scope="Fixed original first-label1 seed; necessary selected pentagons, not ring exclusion",
        field=FIELD, inputs=inputs, source_first_product_labels=[0,1],
        selected_denominator=len(coordinates),checked=checked,
        status="fixed_seed_obstruction" if witness else "selected_equations_vanish",
        witness=witness,decoded_source_values=len(used),
        seconds=time.monotonic()-start,originals_read_only=True,full_F_constructed=False,
        category_verified=False,novelty_assessed=False,
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=="darwin" else 1024))


def descent(archives):
    """All P(1,b,1,1) rows on a single consistently forced partial table.

    This tests alternate generating paths and spectator copies, not only the
    entries used to propagate. It is still not all pentagons or an F extension.
    """
    from propagation import reconstruct

    started = time.monotonic()
    Q,labels,N,read,used,seed = source(archives)
    K = Q.K
    n = lambda a,b,c:N.get((a,b,c),0)
    targets = [(a,1,1,d,e,f,i,j,k,l)
        for a,d,e,f in product(labels[1:],labels,labels,labels)
        for i,j,k,l in product(*(range(1,m+1) for m in
            (n(a,1,e),n(e,1,d),n(1,1,f),n(a,f,d))))]
    print(f"propagate {len(targets)} selected coordinates, not the full table",file=sys.stderr,flush=True)
    def progress(phase,done,total):
        if ((phase != "coordinates" and total >= 16) or
                (phase == "coordinates" and (done % 500 == 0 or done == total))):
            print(phase,done,total,file=sys.stderr,flush=True)
    begin = time.monotonic()
    values,steps = reconstruct(labels,0,N,[1],seed,K,targets=targets,observe=progress)
    propagation_seconds = time.monotonic()-begin
    # The same query must work without unrelated generator coordinates.
    limited_seed = {key:read(key) for key in tuple(used)}
    begin = time.monotonic()
    limited,_ = reconstruct(labels,0,N,[1],limited_seed,K,targets=targets)
    require(limited == values, "selected query depends on unrelated generator data")
    partial_intake = dict(supplied_coordinates=len(limited_seed),whole_seed_coordinates=len(seed),
                         all_selected_values_equal=True,seconds=time.monotonic()-begin)
    del limited,limited_seed
    def supplied(key):
        return read(key) if key[0] == 1 or 0 in key[:3] else values[key]
    blocks,checked,witness = [],0,None
    for b in labels[1:]:
        inputs = (1,b,1,1)
        coordinates = list(pentagon_coordinates(labels,N,inputs=inputs))
        count,block,begin = 0,None,time.monotonic()
        for coordinate in coordinates:
            if coordinate[4] != block:
                block = coordinate[4]
                print(f"descent {inputs}, output {block}, checked {count}/{len(coordinates)}",
                      file=sys.stderr,flush=True)
            residual = evaluate(K,pentagon_terms(labels,N,coordinate),supplied)
            count += 1
            if residual:
                require(tree_residual(K,labels,0,N,supplied,coordinate) == residual,
                        "independent tree residual differs")
                witness = dict(coordinate=coordinate,residual=Q.enc(residual),independent_tree_equal=True)
                break
        checked += count
        blocks.append(dict(inputs=inputs,selected_denominator=len(coordinates),checked=count,
                           seconds=time.monotonic()-begin))
        if witness:
            break
    # Independently check an actual alternate path with spectator copy two,
    # and perturb a forced value that has nonzero linear coefficient there.
    control = next(c for c in pentagon_coordinates(labels,N,inputs=(1,8,1,1)) if c[9] == 2)
    terms = list(pentagon_terms(labels,N,control))
    coefficients = {}
    for sign,keys in terms:
        variables = [key for key in keys if key[0] != 1 and 0 not in key[:3]]
        require(len(variables) <= 1, "selected original control is not linear")
        if variables:
            key = variables[0]
            factor = K.convert(sign)*prod((supplied(k) for k in keys if k != key),start=K.one)
            coefficients[key] = coefficients.get(key,K.zero)+factor
    changed,coefficient = next((k,v) for k,v in coefficients.items() if v)
    def adverse(key):
        return supplied(key)+(K.one if key == changed else K.zero)
    positive = evaluate(K,terms,supplied)
    require(tree_residual(K,labels,0,N,supplied,control) == positive,
            "original multiplicity-copy tree check differs")
    bad = evaluate(K,terms,adverse)
    require(bad-positive == coefficient and coefficient and
            tree_residual(K,labels,0,N,adverse,control) == bad,
            "original multiplicity-copy adverse check failed")
    dense = [[[n(a,b,c) for c in labels] for b in labels] for a in labels]
    invertibility = block_checks(K,dense,values)
    return dict(scope="All P(1,b,1,1), b=1..10, on generator-forced partial F; not full coherence",
        field=FIELD,selected_F_coordinates=len(values),
        supplied_target_coordinates=sum(k[0] == 1 for k in values),
        forced_target_coordinates=sum(k[0] != 1 for k in values),
        generation_steps=steps,blocks=blocks,partial_seed_intake=partial_intake,
        checked=checked,status="propagated_partial_conflict" if witness else "selected_descent_equations_vanish",
        witness=witness,decoded_source_values=len(used),propagation_seconds=propagation_seconds,
        independent_control=dict(coordinate=control,positive_residual=Q.enc(positive),
            changed_coordinate=changed,adverse_residual=Q.enc(bad),
            linear_coefficient=Q.enc(coefficient),independent_tree_equal=True),
        selected_F_blocks=len(invertibility),
        all_selected_F_blocks_invertible=all(row["invertible"] for row in invertibility),
        largest_selected_F_dimension=max(row["dimension"] for row in invertibility),
        seconds=time.monotonic()-started,originals_read_only=True,full_F_constructed=False,
        category_verified=False,novelty_assessed=False,
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=="darwin" else 1024))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archives",type=Path,required=True)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--tail",type=int,nargs=2)
    operation.add_argument("--descent",action="store_true")
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = descent(args.archives) if args.descent else audit(args.archives,args.tail)
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write("\n")
    print(json.dumps({k:v for k,v in result.items() if k != "witness"},allow_nan=False))
