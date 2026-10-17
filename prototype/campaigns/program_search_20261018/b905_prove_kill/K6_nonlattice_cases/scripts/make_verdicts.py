"""Produce the complete 23-row accounting from the certified bounds."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
# Exact BLS Table 1 entries; Table 26 distinguishes diagram and permutation parts.
# number: (K(V), Out(V), Out_1, Out_2, inner bound, outer rank, final bound, proof)
DATA = {
    2: ("C2", "M12", "1", "M12", 13, 3, 15, "a1-four"),
    5: ("C2^5", "AGL4(2)", "1", "AGL4(2)", 15, 6, 15, "no5-closed"),
    7: ("C2", "C2^2:S3", "C2^2", "S3", 13, 2, 15, "a3-four"),
    16: ("C2^3 x C4", "W(D4)", "C2", "C2^4:S3", 14, 4, 15, "no16-closed"),
    17: ("C2^3", "S3", "1", "S3", 13, 1, 14, "fibres"),
    18: ("C2^3", "C2", "1", "C2", 9, 1, 10, "fibres"),
    19: ("C2^3", "C2", "1", "C2", 14, 1, 15, "no19"),
    20: ("C2^2", "1", "1", "1", 7, 0, 7, "fibres"),
    25: ("C2^3", "C2 x S4", "1", "S2 x S4", 15, 3, 15, "no25-closed"),
    26: ("C3 x C6", "Dih8", "C2", "S2 x S2", 14, 2, 15, "no26"),
    31: ("C4^2", "Dih8", "C2", "S2 x S2", 14, 2, 15, "no31"),
    33: ("C2 x C4", "C2^2", "C2", "S2", 15, 2, 15, "no33"),
    34: ("C4", "1", "1", "1", 11, 0, 11, "fibres"),
    38: ("C2", "S4", "1", "S4", 15, 2, 15, "sp4"),
    39: ("C2^2", "C2", "1", "S2", 15, 1, 15, "no39"),
    40: ("C10", "C2", "C2", "1", 14, 1, 15, "fibres"),
    44: ("C6", "C2", "C2", "1", 14, 1, 15, "fibres"),
    47: ("C2^2", "C2", "1", "S2", 15, 1, 15, "no47"),
    48: ("C2", "C2", "1", "S2", 15, 1, 15, "sp6-spin9"),
    50: ("C8", "C2", "C2", "1", 13, 1, 14, "no50"),
    52: ("1", "C2", "1", "S2", 15, 1, 15, "f4-pair"),
    53: ("C2", "1", "1", "1", 15, 0, 15, "fibres"),
    56: ("C2", "1", "1", "1", 14, 0, 14, "fibres"),
}


def lie_tex(name):
    factors = []
    for f in name.split():
        m = re.fullmatch(r"([A-G])(\d+),(\d+)(?:\^(\d+))?", f)
        a, n, k, power = m.groups()
        factors.append(f"{a}_{{{n},{k}}}" + (f"^{{{power}}}" if power else ""))
    return " ".join(factors)


def group_tex(s):
    s = s.replace(" x ", r"\times ").replace("M12", "M_{12}")
    s = s.replace("AGL4(2)", r"\mathrm{AGL}_4(2)")
    s = s.replace("W(D4)", r"W(D_4)").replace("Dih8", r"\mathrm{Dih}_8")
    s = re.sub(r"([CS])(\d+)", r"\1_{\2}", s)
    return s


def main():
    old = json.loads((ROOT / "inputs/A11_results/schellekens_bounds.json").read_text())
    assert set(DATA) == set(old["unresolved_numbers"])
    rows = []
    for source in old["rows"]:
        n = source["number"]
        if n not in DATA:
            continue
        k, outer, o1, o2, inner, ro, bound, proof = DATA[n]
        rows.append(dict(number=n, weight_one=source["weight_one"], K=k, Out=outer,
                         Out1=o1, Out2=o2, inner_anomaly_free_upper_bound=inner,
                         outer_two_rank=ro, sum_bound=inner + ro, final_upper_bound=bound,
                         previous_upper_bound=source["refined_bound"], proof=proof,
                         verdict="EXCLUDED" if bound < 16 else "UNRESOLVED",
                         source="BLS v3 Table 1 (p.4), Table 26 (pp.41-42), row " + str(n)))
    continuation = json.loads((OUT / "continuation_bounds.json").read_text())
    assert DATA[5][6] == continuation['no5']['full_upper_bound']
    assert DATA[16][4] == continuation['no16_bounds']['inner_upper_bound']
    assert DATA[16][6] == continuation['no16_bounds']['full_upper_bound']
    excluded = [r["number"] for r in rows if r["verdict"] == "EXCLUDED"]
    unresolved = [r["number"] for r in rows if r["verdict"] == "UNRESOLVED"]
    assert json.loads((OUT / "no39_checks.json").read_text())["final_upper_bound"] == 15
    assert DATA[25][6] == json.loads((OUT/'no25_verified.json').read_text())['full_anomaly_free_rank_upper_bound']
    assert len(excluded) == 23 and not unresolved
    payload = dict(status="NO KILL; all 23 assigned cases excluded", rows=rows,
                   excluded_numbers=excluded, unresolved_numbers=unresolved,
                   inherited_exclusions=old["excluded_numbers"],
                   total_non_lattice_excluded=23 + len(excluded),
                   no19_source_discrepancy="Table 15 implies |C|=8, Table 16 K implies |C|=4; proof covers both")
    (OUT / "verdicts.json").write_text(json.dumps(payload, indent=2) + "\n")
    lines = [r"\begin{longtable}{rllrrrl}",
             r"\toprule No. & $V_1$ & $\Out(V)$ & $I$ & $o$ & $b$ & Verdict\\\midrule",
             r"\endhead"]
    for r in rows:
        lines.append(f"{r['number']} & ${lie_tex(r['weight_one'])}$ & ${group_tex(r['Out'])}$ & "
                     f"{r['inner_anomaly_free_upper_bound']} & {r['outer_two_rank']} & "
                     f"{r['final_upper_bound']} & {r['verdict'].lower()}" + r"\\")
    lines += [r"\bottomrule", r"\end{longtable}"]
    (OUT / "verdict_table.tex").write_text("\n".join(lines) + "\n")
    lines = [r"\begin{longtable}{rllll}",
             r"\toprule No. & $K(V)$ & $\Out_1(V)$ & $\Out_2(V)$ & Source table\\\midrule",
             r"\endhead"]
    for r in rows:
        table = 13 if r["number"] == 2 else 16 if r["number"] in (7, 18, 19) else 8 if r["number"] in (17, 34) else 10 if r["number"] == 20 else 6
        lines.append(f"{r['number']} & ${group_tex(r['K'])}$ & ${group_tex(r['Out1'])}$ & "
                     f"${group_tex(r['Out2'])}$ & {table}; 26" + r"\\")
    lines += [r"\bottomrule", r"\end{longtable}"]
    (OUT / "source_table.tex").write_text("\n".join(lines) + "\n")
    print(json.dumps({k: v for k, v in payload.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
