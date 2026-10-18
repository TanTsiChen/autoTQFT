"""Replay the stopped campaign's selected cup identities, not a category proof.

Input: the original selected F entries, native vertex Gram matrices,
diagonal self-braidings and dimensions in Q(zeta_35). No chart constructor,
research history, success flag, previous receipt or verifier is consulted.

This checks the finite column-convention identities M = G^(-T), the two
triangle scalars, column norms and column curls against supplied T. It does
not prove positive metrics/dimensions, ribbon axioms, full F isometry,
pentagon/hexagon coherence, modularity or novelty. This is a claim-scoped
receiving audit, not a maintained mathematical tool or a new input contract.

Pass an ordinary JSON file, or --member to read just that file from a retained
tar archive without extracting it. --controls exercises adverse inputs and a
second unchanged consumption. Python 3.10+ and SymPy suffice.
"""
import argparse
import copy
import json
import resource
import sys
import tarfile
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import sympy as S
from sympy.polys.matrices import DomainMatrix


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"duplicate JSON key: {key}")
        out[key] = value
    return out


def read_input(path, member=None):
    if member is None:
        with path.open("rb") as stream:
            return json.load(stream, object_pairs_hook=unique_object), path.stat().st_size
    # The archive is a local retention container, not the mathematics contract.
    # Stream only to the selected original; never unpack unrelated research.
    with tarfile.open(path, "r|*") as archive:
        for entry in archive:
            if entry.name == member:
                require(entry.isfile(), "selected input must be an ordinary file")
                with archive.extractfile(entry) as stream:
                    return json.load(stream, object_pairs_hook=unique_object), entry.size
    raise ValueError("selected original input is absent from archive")


def audit(data):
    require(all(data["field"].get(key) == value for key, value in {
        "conductor": 35, "embedding": "z=exp(2*pi*i/35)",
        "coordinates": "ascending rational coefficient pairs",
    }.items()), "this finite audit requires the declared Q(zeta35) convention")
    x = S.Symbol("x")
    K = S.QQ.alg_field_from_poly(S.Poly(S.cyclotomic_poly(35, x), x), alias="z")
    zero, one, z = K.zero, K.one, K.unit
    conjugate_powers = [z ** (-i) for i in range(24)]

    def dec(coefficients):
        values = []
        for pair in coefficients:
            require(isinstance(pair, list) and len(pair) == 2 and
                    all(type(v) is int for v in pair) and pair[1] != 0,
                    "expected exact rational coefficient pair")
            values.append(S.QQ(*pair))
        # ANP construction alone does not reduce high-degree representatives.
        # Field multiplication performs the exact reduction modulo Phi_35.
        return K.new(list(reversed(values))) * one

    def conjugate(value):
        return sum((c * conjugate_powers[i]
                    for i, c in enumerate(reversed(value.to_list()))), zero)

    def code(indices):
        return "|".join(map(str, indices))

    N = data["N"]
    n = len(N)
    require(n > 0 and len(data["dimensions"]) == len(data["input_T"]) == n,
            "object/dimension/T counts differ")
    require(all(len(plane) == n and all(len(row) == n for row in plane) for plane in N),
            "expected dense rank-cubed N")
    require(all(type(v) is int and v >= 0 for plane in N for row in plane for v in row),
            "N must contain nonnegative integers")
    require(all(N[0][a][b] == N[a][0][b] == int(a == b) and
                N[a][b][0] == int(a == b) for a in range(n) for b in range(n)),
            "this audit requires unit 0 and self-dual simple objects")
    F = data["F"]
    used_F, used_G, used_R, metrics = set(), set(), set(), {}

    def f(indices):
        key = code(indices)
        used_F.add(key)
        return dec(F[key])  # Missing data are never supplied by a constructor.

    def metric(a, b, c):
        key = code((a, b, c))
        if key not in metrics:
            size = N[a][b][c]
            raw = data["native_G"][key]
            require(size > 0 and len(raw) == size and all(len(row) == size for row in raw),
                    f"Gram matrix shape differs from N: {key}")
            G = DomainMatrix([[dec(v) for v in row] for row in raw], (size, size), K)
            metrics[key] = G.inv().transpose().to_list()
            used_G.add(key)
        return metrics[key]

    entries = 0
    for a in range(n):
        L = [(e, i, j) for e in range(n) for i in range(1, N[a][a][e]+1)
             for j in range(1, N[e][a][a]+1)]
        i0 = L.index((0, 1, 1))
        column = [f((a, a, a, a, e, 0, i, j, 1, 1)) for e, i, j in L]
        d = dec(data["dimensions"][a])
        m = metric(a, a, 0)[0][0]
        require(d != zero and conjugate(d) == d and d*m == one,
                f"dimension/dual metric mismatch: {a}")
        require(metric(0, a, a) == metric(a, 0, a) == [[one]], f"unit metric: {a}")
        f00 = column[i0]
        require(d*f00 == one and d*conjugate(f00) == one, f"triangle: {a}")
        require(conjugate(d)*m == one and conjugate(d)*m*d == d, f"cup norm: {a}")
        norm, raw_curl = zero, zero
        for j, (e, k, l) in enumerate(L):
            key = code((a, a, e))
            diagonal = data["native_R"][key]
            require(len(diagonal) == N[a][a][e], f"diagonal R shape: {key}")
            crossing = dec(diagonal[k-1])
            used_R.add(key)
            first, second = metric(a, a, e), metric(e, a, a)
            for i, (f_out, s, t) in enumerate(L):
                if e != f_out:
                    continue
                weight = conjugate(column[i])*first[s-1][k-1]*second[t-1][l-1]*column[j]
                norm += weight
                raw_curl += weight*crossing
        require(norm == m and d*d*norm == d, f"column norm: {a}")
        curl = d*d*raw_curl
        require(curl == dec(data["input_T"][a]) and conjugate(curl)*curl == one,
                f"column curl: {a}")
        entries += len(column)
    return dict(objects=n, F_coordinates_used=len(used_F), column_entries=entries,
                native_metrics_used=len(used_G), diagonal_R_blocks_used=len(used_R),
                triangles=2*n, column_norms=n, column_curls=n,
                full_category_verified=False, positivity_verified=False,
                novelty_assessed=False)


def controls(data, expected):
    # Mutate the actual mathematical inputs, not previous success booleans.
    controls_run = []
    def rejects(label, change):
        altered = copy.deepcopy(data)
        change(altered)
        try:
            audit(altered)
        except (ValueError, KeyError, ZeroDivisionError):
            controls_run.append(label)
        else:
            raise AssertionError(f"accepted adverse input: {label}")

    def shift(pair):
        pair[0] += pair[1]

    def unmatched_basis_change(d):
        # Rescale one basis vector in a genuine multiplicity-2 vertex but
        # leave the selected F and R unchanged: this is not a transported gauge.
        G = d["native_G"]["5|5|9"]
        for entry in G[0] + [row[0] for row in G]:
            for pair in entry:
                pair[0] *= 2

    rejects("missing_F", lambda d: d["F"].pop("1|1|1|1|0|0|1|1|1|1"))
    rejects("altered_F", lambda d: shift(d["F"]["1|1|1|1|0|0|1|1|1|1"][0]))
    rejects("missing_G", lambda d: d["native_G"].pop("1|1|0"))
    rejects("altered_G", lambda d: shift(d["native_G"]["1|1|0"][0][0][0]))
    rejects("altered_R", lambda d: shift(d["native_R"]["1|1|0"][0][0]))
    rejects("altered_T", lambda d: shift(d["input_T"][1][0]))
    rejects("wrong_embedding", lambda d: d["field"].update(embedding="z=exp(4*pi*i/35)"))
    rejects("inexact_coefficient", lambda d: d["dimensions"][0][0].__setitem__(0, 1.0))
    rejects("bad_R_shape", lambda d: d["native_R"]["1|1|0"].append([[1, 1]]))
    rejects("unmatched_multiplicity_basis", unmatched_basis_change)
    try:
        json.loads('{"F":{},"F":{}}', object_pairs_hook=unique_object)
    except ValueError:
        controls_run.append("duplicate_JSON_key")
    else:
        raise AssertionError("duplicate JSON key accepted")
    # Neither historical paths nor non-mathematical claims select the verdict.
    minimal = {k: data[k] for k in ("field", "N", "dimensions", "F", "native_G", "native_R", "input_T")}
    require(audit(minimal) == expected, "history-free consumption differs")
    require(audit(data) == expected, "repeated consumption differs")
    annotated = copy.deepcopy(minimal)
    annotated["field"]["description"] = "Non-mathematical annotations do not select acceptance."
    annotated.update(success=False, original_loader="unavailable", novelty_claim=True)
    require(audit(annotated) == expected, "annotations selected the mathematical result")
    columns_only = copy.deepcopy(minimal)
    columns_only["F"] = {k: v for k, v in minimal["F"].items() if k.split("|")[5] == "0"}
    require(audit(columns_only) == expected, "unneeded vacuum rows became a dependency")
    equivalent = copy.deepcopy(minimal)
    key = "1|1|1|1|0|0|1|1|1|1"
    poly = S.Poly(S.cyclotomic_poly(35, S.Symbol("x")), S.Symbol("x"))
    coefficients = equivalent["F"][key]
    coefficients.extend([[0, 1] for _ in range(25-len(coefficients))])
    for pair, c in zip(coefficients, reversed(poly.all_coeffs())):
        pair[0] += int(c)*pair[1]
    require(audit(equivalent) == expected, "equivalent field coordinates differ")
    # A real file round-trip needs neither historical paths nor a persistent
    # staging directory. A failed read uses the same temporary lifetime.
    with TemporaryDirectory(prefix="selected-cup-control-") as directory:
        selected = Path(directory) / "selected.json"
        selected.write_text(json.dumps(minimal), encoding="utf-8")
        for _ in range(2):
            reopened, _ = read_input(selected)
            require(audit(reopened) == expected, "ordinary-file consumption differs")
    require(not Path(directory).exists(), "successful read left temporary files")
    try:
        with TemporaryDirectory(prefix="selected-cup-control-") as directory:
            selected = Path(directory) / "bad.json"
            selected.write_text('{"F":{},"F":{}}', encoding="utf-8")
            read_input(selected)
    except ValueError:
        require(not Path(directory).exists(), "failed read left temporary files")
    else:
        raise AssertionError("malformed input accepted")
    return controls_run + ["history_unavailable", "repeat_unchanged", "annotation_independence",
                           "columns_only", "equivalent_coordinates",
                           "ordinary_file_roundtrip", "temporary_failure_cleanup"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--member")
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    data, size = read_input(args.input, args.member)
    read_seconds = time.monotonic()-start
    mathematical_start = time.monotonic()
    result = audit(data)
    scientific_result = dict(result)
    result.update(input_bytes=size, read_seconds=read_seconds,
                  calculation_seconds=time.monotonic()-mathematical_start)
    if args.controls:
        result["controls"] = controls(data, scientific_result)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result.update(seconds=time.monotonic()-start,
                  peak_rss_bytes=peak if sys.platform == "darwin" else peak*1024,
                  persistent_output_bytes=0)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
