"""Finite independent cochain controls and N-only work estimate, not F validation."""
from collections import deque
from itertools import product
from pathlib import Path
import gzip
import hashlib
import json
import sys
import tarfile
import time


def row_basis(rows):
    basis = {}
    for value in rows:
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return basis


def reduce_row(row, basis):
    for p in sorted(basis, reverse=True):
        if row & (1 << p):
            row ^= basis[p]
    return row


def cochain_controls(n, generator):
    triples = list(product(range(1, n), repeat=3))
    cols = {key: pos for pos, key in enumerate(triples)}

    def delta(a, b, c, d):
        row = 0
        for key in ((b, c, d), ((a + b) % n, c, d),
                    (a, (b + c) % n, d), (a, b, (c + d) % n), (a, b, c)):
            if key in cols:
                row ^= 1 << cols[key]
        return row

    restricted = row_basis(delta(generator, b, c, d) for b, c, d in product(range(n), repeat=3))
    full = row_basis(delta(a, b, c, d) for a, b, c, d in product(range(n), repeat=4))
    missing = [(q, reduce_row(delta(*q), restricted)) for q in product(range(n), repeat=4)
               if reduce_row(delta(*q), restricted)]
    result = {"group_order": n, "generator": generator,
              "normalized_cochain_variables": len(triples),
              "restricted_rank": len(restricted), "full_rank": len(full),
              "all_rows_implied": not missing}
    if missing:
        # Preserve the scalar dual-snake equality too; failure must really
        # remain a coherence failure, not just a mismatched rigid dual pair.
        augmented = list(restricted.values())
        for a in range(1, n):
            augmented.append((1 << cols[a, (-a) % n, a]) ^
                             (1 << cols[(-a) % n, a, (-a) % n]))
        restricted_with_snake = row_basis(augmented)
        q, residual = next((q, reduce_row(delta(*q), restricted_with_snake))
                           for q in product(range(n), repeat=4)
                           if reduce_row(delta(*q), restricted_with_snake))
        free = residual.bit_length() - 1
        witness = 1 << free
        for pivot in sorted(restricted_with_snake):
            if (restricted_with_snake[pivot] & witness).bit_count() % 2:
                witness ^= 1 << pivot
        assert all((r & witness).bit_count() % 2 == 0 for r in augmented)
        assert (delta(*q) & witness).bit_count() % 2
        result["negative_F_triples"] = [list(t) for j, t in enumerate(triples) if witness & (1 << j)]
        result["failed_pentagon"] = q
        result["dual_snake_equality_preserved"] = True
    return result


def rank11_counts(archive_dir):
    key = "data/nrw-rank11-13-1-v1.json"
    manifest = json.load(gzip.open(archive_dir / "member-19.manifest.json.gz", "rt"))
    # Read just the selected small member; never restore the entire campaign.
    with tarfile.open(archive_dir / "member-19.tar.gz", "r|gz") as archive:
        for member in archive:
            if member.name == key:
                raw = archive.extractfile(member).read()
                break
        else:
            raise ValueError("selected N source is absent")
    assert hashlib.sha256(raw).hexdigest() == manifest[key]["sha256"]
    N = json.loads(raw)["N"]
    n = len(N)
    assert n == 11 and all(type(v) is int and v >= 0 for row in N for col in row for v in col)
    assert all(N[0][a][b] == N[a][0][b] == int(a == b) for a, b in product(range(n), repeat=2))
    assert all(sum(N[a][b][x] * N[x][c][d] for x in range(n)) ==
               sum(N[b][c][x] * N[a][x][d] for x in range(n))
               for a, b, c, d in product(range(n), repeat=4))
    outputs = [[[(k, v) for k, v in enumerate(N[a][b]) if v] for b in range(n)] for a in range(n)]
    total_by_first = [0] * n
    nonunit_by_first = [0] * n
    for a, b, c, d in product(range(n), repeat=4):
        left, right = [0] * n, [0] * n
        for e, ne in outputs[a][b]:
            for f, nf in outputs[e][c]:
                for z, nz in outputs[f][d]:
                    left[z] += ne * nf * nz
        for e, ne in outputs[c][d]:
            for f, nf in outputs[b][e]:
                for z, nz in outputs[a][f]:
                    right[z] += ne * nf * nz
        assert left == right
        count = sum(x * y for x, y in zip(left, right))
        total_by_first[a] += count
        if all((a, b, c, d)):
            nonunit_by_first[a] += count
    reachability = []
    for g in range(n):
        depths, edges = {0: 0}, []
        queue = deque([0])
        while queue:
            x = queue.popleft()
            for a, multiplicity in outputs[g][x]:
                if a not in depths:
                    depths[a] = depths[x] + 1
                    edges.append([x, a, multiplicity])
                    queue.append(a)
        reachability.append({"label": g, "reached": len(depths), "max_depth": max(depths.values()), "tree": edges})
    assert sum(total_by_first) == 7582623950
    return {"source_member": key, "source_sha256": manifest[key]["sha256"],
            "rank": n, "max_multiplicity": max(v for row in N for col in row for v in col),
            "all_pentagon_entry_predicates": sum(total_by_first),
            "all_by_first_label": total_by_first,
            "nonunit_pentagon_entry_predicates": sum(nonunit_by_first),
            "nonunit_by_first_label": nonunit_by_first,
            "generation": reachability,
            "N_only_not_complete_category_or_speedup": True}


if __name__ == "__main__":
    start = time.monotonic()
    positive = [cochain_controls(n, 1) for n in range(2, 9)]
    assert all(r["all_rows_implied"] for r in positive)
    negative = cochain_controls(4, 2)
    assert not negative["all_rows_implied"]
    result = {"pointed_linear_controls": positive, "nongenerating_counterexample": negative,
              "rank11": rank11_counts(Path(sys.argv[1])), "seconds": time.monotonic() - start}
    (Path(sys.argv[2]) / "premises-and-counts.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"pointed_orders_passed": [r["group_order"] for r in positive],
                      "nongenerating_counterexample": negative,
                      "rank11_full": result["rank11"]["all_pentagon_entry_predicates"],
                      "rank11_first1": result["rank11"]["all_by_first_label"][1],
                      "seconds": result["seconds"]}))
