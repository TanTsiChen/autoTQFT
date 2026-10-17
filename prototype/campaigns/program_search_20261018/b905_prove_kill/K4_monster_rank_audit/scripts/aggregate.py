"""Exact all-sign counts, plus the full mixed-parameter covering histogram."""
import csv
import json
from collections import Counter
from pathlib import Path


def gaussian(n, k):
    ans = 1
    for i in range(k):
        ans *= 2**(n-i)-1
    for i in range(k):
        ans //= 2**(k-i)-1
    return ans


def main():
    p = Path('results')
    pure = json.loads((p/'pure_octad_scan.json').read_text())
    all_counts = {k: gaussian(11,k) for k in range(12)}
    octad_counts = {int(k):v for k,v in pure['rank_counts'].items()}
    nonoctad = {k:all_counts[k]-octad_counts.get(k,0) for k in all_counts}
    # Rank-1 dodecad fixed spaces have w=11; rank>=2 follows the plane lemma.
    hist = Counter({int(k):v for k,v in pure['exact_bound_histogram'].items()})
    hist[13] += sum(nonoctad.values())
    assert sum(hist.values()) == sum(all_counts.values())
    sign = dict(scope='Every actual subgroup of D, counted once',
                total_subgroups=sum(all_counts.values()), rank_counts=all_counts,
                no_dodecad_counts=octad_counts, dodecad_counts=nonoctad,
                exact_bound_histogram=dict(sorted(hist.items())), maximum=max(hist),
                maximizers=3795, maximizer_description='Rank-2 octad-trio sign planes')
    (p/'pure_sign_scan.json').write_text(json.dumps(sign,indent=2)+'\n')
    mixed = json.loads((p/'mixed_scan.json').read_text())
    combined = hist + Counter({int(k):v for k,v in mixed['exact_bound_histogram'].items()})
    maxima = [json.loads(x) for x in (p/'mixed_maximizers.jsonl').read_text().splitlines()]
    profiles = Counter((x['rank'],x['dimension'],x['w']) for x in maxima)
    final = dict(maximum=max(combined),
                 histogram_scope='Every sign subgroup once + the unfused mixed covering; NOT Co1 classes',
                 covering_size=sum(combined.values()), exact_bound_histogram=dict(sorted(combined.items())),
                 mixed_maximizer_profiles=[dict(rank=k[0],fixed_dimension=k[1],w=k[2],count=v)
                                          for k,v in sorted(profiles.items())],
                 maximizers_in_covering=3795+len(maxima))
    (p/'combined_scan.json').write_text(json.dumps(final,indent=2)+'\n')
    print(json.dumps(final,indent=2))


if __name__ == '__main__':
    main()
