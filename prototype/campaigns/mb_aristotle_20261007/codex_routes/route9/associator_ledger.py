"""Attach completed exact checks to every branch and export the review table."""
from collections import Counter
import csv
import json
from pathlib import Path


def main():
    out = Path("results/associator_6_4")
    manifest = json.loads((out/"paired_branches.json").read_text())
    linear = {r["id"]:r for r in map(json.loads,(out/"linear_exact.jsonl").read_text().splitlines())}
    quadratic = {r["id"]:r for r in map(json.loads,(out/"quadratic_exact.jsonl").read_text().splitlines())}
    cubes = {}
    for path in out.glob("cubic_*.json"):
        r = json.loads(path.read_text())
        key = r["id"]
        old = cubes.get(key)
        if old is None or (r.get("status") != "incomplete_time_bound" and
                          r.get("checked_cubic_entries",0)>old.get("checked_cubic_entries",0)):
            cubes[key] = {**r,"file":path.name}
    rows=[]
    for branch in manifest:
        key=branch["id"]
        assert key in linear
        L=linear[key]
        branch["linear_status"] = L["status"]
        branch["linear_affine_dimension"] = L["affine_dimension"]
        branch["quadratic_status"] = "not_solved"
        branch["cubic_status"] = "not_solved"
        branch["dimension_checks"]={}
        for sign in (1,-1):
            root_key=key+("_dneg" if sign==-1 else "")
            q=quadratic.get(root_key)
            c=cubes.get(root_key)
            checks={"quadratic":q["status"] if q else "not_checked",
                    "cubic":c["status"] if c else "not_checked"}
            if c:
                checks.update(cubic_file=c["file"],cubic_entries=c.get("checked_cubic_entries",0))
            branch["dimension_checks"][str(sign)]=checks
            excluded=branch["integrated_status"]=="excluded_integrated_equalities"
            data=branch["data"]
            rows.append({"branch":key,"dimension_sign":sign,"bicharacter":data["bicharacter"],
                         "reference_refinement":data["refinement"],"FS_sign":data["epsilon"],
                         "charges":" ".join(map(str,data["charges"])),
                         "phase_labels":" ".join(map(str,data["roots"])),
                         "pairing":" ".join(map(str,data["pairing"])),
                         "status":"excluded_in_paired_presentation" if excluded else "open_after_linear_checks",
                         "certificate_pattern":branch["integrated_pattern"] if excluded else "",
                         "integrated":branch["integrated_status"],"linear":L["status"],
                         "affine_dimension":L["affine_dimension"],"quadratic":checks["quadratic"],
                         "cubic":checks["cubic"],"full_spherical_pentagons":"not_checked"})
    (out/"paired_branches.json").write_text(json.dumps(manifest,indent=2)+"\n")
    with (out/"branch_table.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    counts={"paired_parameter_entries":len(manifest),"table_rows_including_both_roots":len(rows),
            "linear":dict(Counter(r["linear_status"] for r in manifest)),
            "integrated":dict(Counter(r["integrated_status"] for r in manifest)),
            "spherical_case_settled":False,"candidate_associator":False}
    (out/"completed_counts.json").write_text(json.dumps(counts,indent=2)+"\n")
    print(json.dumps(counts),flush=True)


if __name__=="__main__":
    main()
