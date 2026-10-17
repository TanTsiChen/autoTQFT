"""Conservative ordinary 2-rank bounds from BLS Table 1 and compact Lie ranks.

This does not classify elementary subgroups of a central extension, and does
not equate ordinary rank with anomaly-free rank. Only upper bounds are used.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def adjoint_rank(factor):
    family, n = factor[0], int(factor[1:])
    if family == 'A':
        return n + 1 if n in (1, 3) else n
    if family == 'B':
        return 2*n
    if family == 'C':
        return n + 2 if n in (2, 4) else n + 1
    if family == 'D':
        return 2*n - 2
    return {'E6': 6, 'E7': 8, 'E8': 9, 'F4': 5, 'G2': 3}[factor]


# BLS numbering; factors retain affine levels in the display but ranks use
# the adjoint finite-dimensional groups. Out bounds are elementary ranks,
# except AGL4(2) and W(D4), for which the 2-part of the order is used.
DATA = [
 (5,'A1,2^16','A1 '*16,5,10),
 (16,'A3,2^4 A1,1^4','A3 '*4+'A1 '*4,4,6),
 (25,'D4,2^2 C2,1^4','D4 D4 '+'C2 '*4,3,3),
 (26,'A5,2^2 C2,1 A2,1^2','A5 A5 C2 A2 A2',1,2),
 (31,'D5,2^2 A3,1^2','D5 D5 A3 A3',2,2),
 (33,'A7,2 C3,1^2 A3,1','A7 C3 C3 A3',2,2),
 (38,'C4,1^4','C4 '*4,1,2),
 (39,'D6,2 C4,1 B3,1^2','D6 C4 B3 B3',2,1),
 (40,'A9,2 A4,1 B3,1','A9 A4 B3',1,1),
 (44,'E6,2 C5,1 A5,1','E6 C5 A5',1,1),
 (47,'D8,2 B4,1^2','D8 B4 B4',2,1),
 (48,'C6,1^2 B4,1','C6 C6 B4',1,1),
 (50,'D9,2 A7,1','D9 A7',1,1),
 (52,'C8,1 F4,1^2','C8 F4 F4',0,1),
 (53,'E7,2 B5,1 F4,1','E7 B5 F4',1,0),
 (56,'C10,1 B6,1','C10 B6',1,0),
 (62,'B8,1 E8,2','B8 E8',1,0),
 (6,'A2,3^6','A2 '*6,0,3),
 (17,'A5,3 D4,3 A1,1^3','A5 D4 '+'A1 '*3,3,1),
 (27,'A8,3 A2,1^2','A8 A2 A2',0,1),
 (32,'E6,3 G2,1^3','E6 G2 G2 G2',0,1),
 (34,'D7,3 A3,1 G2,1','D7 A3 G2',1,0),
 (45,'E7,3 A5,1','E7 A5',1,0),
 (2,'A1,4^12','A1 '*12,1,3),
 (12,'B2,2^6','B2 '*6,1,2),
 (23,'B3,2^4','B3 '*4,1,2),
 (29,'B4,2^3','B4 '*3,1,1),
 (41,'B6,2^2','B6 B6',1,1),
 (57,'B12,2','B12',1,0),
 (13,'D4,4 A2,2^4','D4 '+'A2 '*4,0,3),
 (22,'C4,2 A4,2^2','C4 A4 A4',0,1),
 (36,'A8,2 F4,2','A8 F4',0,1),
 (7,'A3,4^3 A1,2','A3 A3 A3 A1',1,3),
 (18,'A7,4 A1,1^3','A7 '+'A1 '*3,3,1),
 (19,'D5,4 C3,2 A1,1^2','D5 C3 A1 A1',3,1),
 (28,'E6,4 A2,1 B2,1','E6 A2 B2',1,0),
 (35,'C7,2 A3,1','C7 A3',2,0),
 (9,'A4,5^2','A4 A4',0,2),
 (20,'D6,5 A1,1^2','D6 A1 A1',2,0),
 (8,'A5,6 B2,3 A1,2','A5 B2 A1',1,1),
 (21,'C5,3 G2,2 A1,1','C5 G2 A1',1,0),
 (11,'A6,7','A6',0,0),
 (10,'D5,8 A1,2','D5 A1',1,0),
 (3,'D4,12 A2,6','D4 A2',0,1),
 (14,'F4,6 A2,2','F4 A2',0,0),
 (4,'C4,10','C4',0,0),
]


def main():
    assert len(DATA) == 46 and len({row[0] for row in DATA}) == 46
    results = []
    for number, name, factors, kernel, outer in sorted(DATA):
        inner_image = sum(map(adjoint_rank, factors.split()))
        bound = inner_image + kernel + outer
        rec = dict(number=number, weight_one=name, adjoint_rank=inner_image,
                   kernel_rank=kernel, outer_rank_bound=outer,
                   ordinary_rank_bound=bound, refined_bound=bound)
        # BLS Appendix A Tables 25/26 must justify the permutation action;
        # the deductions are proved separately in B905_VALIDITY.tex.
        if number == 32:
            rec.update(refined_bound=15, refinement='G2 factor orbits')
        if number == 13:
            rec.update(refined_bound=15, refinement='A2 factor orbits')
        if number == 57:
            rec.update(refined_bound=13, refinement='Aut(V) = Spin(25), Chen Theorem 10.1')
        if number in (12, 23, 29, 41):
            bound = {12: 15, 23: 14, 29: 14, 41: 14}[number]
            rec.update(refined_bound=bound, refinement='level-2 B-factor sign codes and permutation orbits; anomaly-free bound')
        if number == 62:
            rec.update(refined_bound=15, refinement='Spin(17) triply-even sign code and level-2 E8; anomaly-free bound')
        rec['rank_16_excluded'] = rec['refined_bound'] < 16
        results.append(rec)
    payload = dict(method='K(V) -> Aut(V) -> Inn(V1).Out(V); ranks are upper bounds',
                   source='BLS Theorem 1.1, Table 1; Chen Theorems 9.2, 9.3, 9.5, 11.1, 11.2; ADL Table 6',
                   rows=results,
                   excluded_numbers=[r['number'] for r in results if r['rank_16_excluded']],
                   unresolved_numbers=[r['number'] for r in results if not r['rank_16_excluded']])
    (ROOT/'results').mkdir(exist_ok=True)
    (ROOT/'results/schellekens_bounds.json').write_text(json.dumps(payload, indent=2)+'\n')
    table = [r'\begin{longtable}{rllrrl}',
             r'\toprule No. & $V_1$ & Method & $B$ & $b$ & Rank 16\\\midrule',
             r'\endhead']
    for row in results:
        factors = []
        for factor in row['weight_one'].split():
            match = re.fullmatch(r'([A-G])(\d+),(\d+)(?:\^(\d+))?', factor)
            assert match, factor
            family, rank, level, multiplicity = match.groups()
            factors.append(f'{family}_{{{rank},{level}}}' +
                           (f'^{{{multiplicity}}}' if multiplicity else ''))
        number = row['number']
        method = ('orbits' if number in (13, 32) else
                  'Spin' if number == 57 else
                  'code' if number in (12, 23, 29, 41, 62) else 'ordinary')
        status = 'excluded' if row['rank_16_excluded'] else 'open'
        table.append(f"{number} & ${' '.join(factors)}$ & {method} & "
                     f"{row['ordinary_rank_bound']} & {row['refined_bound']} & {status}" + r'\\')
    table.extend([r'\bottomrule', r'\end{longtable}'])
    (ROOT/'results/schellekens_table.tex').write_text('\n'.join(table)+'\n')
    print(json.dumps({k:v for k,v in payload.items() if k != 'rows'},indent=2))


if __name__ == '__main__':
    main()
