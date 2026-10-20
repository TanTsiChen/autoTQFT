"""Independent arithmetic verification of the saved GAP subgroup certificates."""

import ast
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
records = json.loads((OUT / "ternary_codes.json").read_text())
active = {(r["n"], r["database_index"]): r for r in records if r["minimum"] >= 6}
assert Counter(n for n, _ in active) == {16: 1, 20: 6, 24: 168}
rows = {}
with (OUT / "ternary_rank_bounds.txt").open() as f:
    next(f)
    for row in csv.reader(f):
        values = list(map(int, row))
        rows[tuple(values[:2])] = values
assert set(rows) == set(active)


def compose(x, y):
    return tuple(y[i] for i in x)


profile_counts = Counter()
maxima = Counter()
for row in csv.DictReader((OUT / "ternary_orbit_profiles.tsv").open(), delimiter="\t"):
    n, index, d, bound = (int(row[k]) for k in ("n", "index", "rank", "bound"))
    key = (n, index)
    generators = [tuple(x-1 for x in g) for g in ast.literal_eval(row["generators"])]
    identity = tuple(range(n))
    for g in generators:
        assert sorted(g) == list(identity)
        assert compose(g, g) == identity
        for h in generators:
            assert compose(g, h) == compose(h, g)
    elements = {identity}
    for g in generators:
        elements |= {compose(x, g) for x in elements}
    assert len(elements) == 2**d
    unseen = set(range(n))
    profile = []
    while unseen:
        x = min(unseen)
        orbit = {p[x] for p in elements}
        unseen -= orbit
        profile.append(len(orbit))
    assert sorted(profile) == ast.literal_eval(row["profile"])
    kernel = rows[key][4]
    assert kernel > 0 and kernel & (kernel-1) == 0
    check_bound = profile.count(1) + 2*(len(profile)-profile.count(1)) + d + kernel.bit_length()-1
    assert bound == check_bound
    profile_counts[key] += 1
    maxima[key] = max(maxima[key], bound)

analytic = []
for key, values in rows.items():
    n, index, order, perm_order, kernel, sylow, count, rank, bound = values
    assert order == active[key]["monomial_order"] == perm_order*kernel
    assert bound <= 5*n//4
    if count < 0:
        assert n == 24 and bound == 30
        assert (count, kernel) in [(-1, 4), (-2, 2)]
        analytic.append(key)
    else:
        assert profile_counts[key] == count
        assert maxima[key] == bound
assert analytic == [(24, 43), (24, 147)]
source_count = 0
for meta in (OUT / "sources").glob("*.json"):
    info = json.loads(meta.read_text())
    if not isinstance(info, dict) or "sha256" not in info:
        continue
    source = meta.with_suffix("")
    assert hashlib.sha256(source.read_bytes()).hexdigest() == info["sha256"]
    source_count += 1
summary = dict(status="PASS", code_count=len(active),
               enumerated_elementary_classes=sum(profile_counts.values()),
               analytic_cases=analytic, source_hashes_checked=source_count,
               maxima={str(n):max(row[-1] for row in rows.values() if row[0]==n)
                       for n in (16,20,24)},
               bound_histograms={str(n):dict(sorted(Counter(row[-1] for row in rows.values()
                                                           if row[0]==n).items()))
                                 for n in (16,20,24)})
(OUT / "certificate_verification.json").write_text(json.dumps(summary, indent=2)+"\n")
print(json.dumps(summary, indent=2))
