"""Build/query the literature asset catalogue; no scientific admission authority.

The reviewed JSON is the editable source. SQLite and per-model research
resources are derived views. Numerical runtime never reads this catalogue.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path
import sqlite3
import tempfile


HERE = Path(__file__).resolve().parent
DEFAULT_CATALOGUE = HERE / "literature-assets" / "catalogue.json"
SCHEMA = "testset-literature-assets@1"


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_catalogue(path=DEFAULT_CATALOGUE, *, source_root=None):
    """Check coverage, foreign keys and captured inputs, not the papers' science."""
    path = Path(path)
    source_root = Path(source_root).resolve() if source_root is not None else None
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA:
        raise ValueError("Unsupported literature asset schema.")
    collections = {}
    for name, key in (("sources", "source_id"), ("orders", "order_id"),
                      ("families", "family_id"), ("models", "case_id"),
                      ("studies", "study_id")):
        rows = data[name]
        mapping = {row[key]: row for row in rows}
        if len(mapping) != len(rows):
            raise ValueError(f"Duplicate {key}.")
        collections[name] = mapping
    sources, orders = collections["sources"], collections["orders"]
    models = collections["models"]
    for source in sources.values():
        if not source["url"].startswith("https://") or not source["version"]:
            raise ValueError("A source needs a public URL and inspected version.")
        capture = source["capture"]
        if len(capture["sha256"]) != 64 or capture["byte_count"] <= 0:
            raise ValueError("A source needs its inspected byte binding.")
    for model in models.values():
        if model["family_id"] not in collections["families"]:
            raise ValueError("Unknown model family.")
        if type(model["initial_asset"]) is not bool:
            raise ValueError("Asset membership must be explicit.")
        if model["initial_asset"] != (model["order_id"] is not None):
            raise ValueError("Controls have no topological-order asset claim.")
        if model["order_id"] is not None and model["order_id"] not in orders:
            raise ValueError("Unknown literature order label.")
        if model["reference_match"]["status"] not in {
                "reference_defined", "convention_review_required",
                "pending_physical_input", "project_control"}:
            raise ValueError("Unknown physical-reference mapping status.")
        prepared = model["input"]["status"] == "prepared"
        if model["input"]["status"] not in {"prepared", "pending"}:
            raise ValueError("Unknown input preparation state.")
        for name in ("model", "physical_conditions"):
            binding = model["input"][name]
            if prepared != (binding is not None):
                raise ValueError("Input availability and bindings disagree.")
            if binding and (Path(binding["path"]).is_absolute() or
                            ".." in Path(binding["path"]).parts):
                raise ValueError("Input paths must be repository-relative.")
            if source_root is not None and binding:
                if digest(Path(source_root) / binding["path"]) != binding["sha256"]:
                    raise ValueError(f"Changed physical input: {model['case_id']}/{name}.")
        for reference in model["references"]:
            if reference["source_id"] not in sources or not reference["locator"]:
                raise ValueError("Unbound model reference.")
    covered = set()
    for study in collections["studies"].values():
        case = study["case_id"]
        if case not in models or study["source_id"] not in sources:
            raise ValueError("Unbound literature study.")
        if not models[case]["initial_asset"]:
            raise ValueError("A project-defined control cannot acquire a paper study.")
        covered.add(case)
        if not study["locators"] or not study["evidence"]:
            raise ValueError("A study needs source locators and reported evidence.")
        if not study["applicability"]:
            raise ValueError("State whether evidence applies to the selected point or related research.")
        if not study["instances"]:
            raise ValueError("Describe the analytical domain or numerical geometry.")
        for instance in study["instances"]:
            for name in ("sites", "unit_cells", "projected_orbitals", "lowest_band_orbitals", "particles"):
                value = instance.get(name)
                if value is not None and (type(value) is not int or value <= 0):
                    raise ValueError(f"Invalid {name}; retain unreported values as null.")
            if not instance["description"]:
                raise ValueError("Size units and boundary scope must be described.")
        for evidence in study["evidence"]:
            if evidence["status"] not in {"reported", "analytically_established"}:
                raise ValueError("Positive study evidence must name its authority.")
            if not evidence["locators"] or not evidence["summary"]:
                raise ValueError("Evidence needs its own locator and scope.")
        if set(study["not_reported"]) & {x["observable"] for x in study["evidence"]}:
            raise ValueError("An observable cannot be reported and absent in one study.")
    if covered != {k for k, v in models.items() if v["initial_asset"]}:
        raise ValueError("Every initial asset needs an analytical or numerical paper study.")
    if source_root is not None:
        root = Path(source_root) / "harness/benchmarks/numerical"
        expected = {}
        for entry in json.loads((root / "sets.json").read_text()):
            manifest = root / entry["cases"]
            for row in json.loads(manifest.read_text()):
                expected[row["case"]] = entry["set"]
                actual = models.get(row["case"])
                if actual is None:
                    raise ValueError("A current testset entry is missing.")
                for name in ("model", "physical_conditions"):
                    binding = actual["input"][name]
                    relative = (str((manifest.parent / row[name]).relative_to(source_root))
                                if row[name] is not None else None)
                    if (binding["path"] if binding else None) != relative:
                        raise ValueError("Input path differs from its owning case manifest.")
        if expected != {k: v["set_id"] for k, v in models.items()}:
            raise ValueError("Catalogue does not exactly cover the current five-set inventory.")
        for binding in data["catalogue_bindings"]:
            if digest(Path(source_root) / binding["path"]) != binding["sha256"]:
                raise ValueError("Catalogue manifest changed; review the asset inventory.")
    return data


def statistics(data):
    models = data["models"]
    assets = [m for m in models if m["initial_asset"]]
    return {
        "testsets": len({m["set_id"] for m in models}),
        "parameter_entries": len(models),
        "model_families": len({m["family_id"] for m in models}),
        "excluded_controls": [m["case_id"] for m in models if not m["initial_asset"]],
        "initial_asset_entries": len(assets),
        "initial_asset_families": len({m["family_id"] for m in assets}),
        "prepared_asset_entries": sum(m["input"]["status"] == "prepared" for m in assets),
        "pending_asset_entries": sum(m["input"]["status"] == "pending" for m in assets),
        "first_release_asset_entries": sum(m["release_scope"] == "first_release" for m in assets),
        "post_first_release_asset_entries": sum(m["release_scope"] != "first_release" for m in assets),
        "literature_order_groups": len({m["order_id"] for m in assets}),
        "papers": len(data["sources"]),
        "study_records": len(data["studies"]),
        "scope": "Source-label groups and catalogue families; not exact category equivalence or project reproduction.",
    }


def check_captures(data, directory):
    """Check locally retained inspected source bytes when the capture set is supplied."""
    for source in data["sources"]:
        capture = source["capture"]
        name = capture["filename"]
        if Path(name).name != name:
            raise ValueError("A source capture must have a plain filename.")
        path = Path(directory) / name
        if path.stat().st_size != capture["byte_count"] or digest(path) != capture["sha256"]:
            raise ValueError(f"Changed source capture: {source['source_id']}.")


DDL = """
PRAGMA foreign_keys=ON;
CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE sources(source_id TEXT PRIMARY KEY, title TEXT NOT NULL,
    version TEXT NOT NULL, url TEXT NOT NULL, doi TEXT, record_json TEXT NOT NULL);
CREATE TABLE orders(order_id TEXT PRIMARY KEY, label TEXT NOT NULL,
    statistics TEXT NOT NULL, identification_scope TEXT NOT NULL, record_json TEXT NOT NULL);
CREATE TABLE families(family_id TEXT PRIMARY KEY, label TEXT NOT NULL);
CREATE TABLE models(case_id TEXT PRIMARY KEY, set_id TEXT NOT NULL,
    family_id TEXT NOT NULL REFERENCES families, label TEXT NOT NULL,
    initial_asset INTEGER NOT NULL CHECK(initial_asset IN (0,1)),
    order_id TEXT REFERENCES orders, input_status TEXT NOT NULL,
    release_scope TEXT NOT NULL, construction TEXT NOT NULL,
    mapping_status TEXT NOT NULL, record_json TEXT NOT NULL);
CREATE TABLE model_references(case_id TEXT NOT NULL REFERENCES models,
    source_id TEXT NOT NULL REFERENCES sources, role TEXT NOT NULL,
    locator TEXT NOT NULL, scope TEXT NOT NULL);
CREATE TABLE studies(study_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES models,
    source_id TEXT NOT NULL REFERENCES sources, method TEXT NOT NULL,
    geometry TEXT NOT NULL, applicability TEXT NOT NULL, parameters_json TEXT NOT NULL,
    bond_json TEXT NOT NULL, locators_json TEXT NOT NULL, record_json TEXT NOT NULL);
CREATE TABLE instances(study_id TEXT NOT NULL REFERENCES studies, ordinal INTEGER NOT NULL,
    description TEXT NOT NULL, sites INTEGER, unit_cells INTEGER,
    projected_orbitals INTEGER, lowest_band_orbitals INTEGER, particles INTEGER, record_json TEXT NOT NULL,
    PRIMARY KEY(study_id,ordinal));
CREATE TABLE evidence(study_id TEXT NOT NULL REFERENCES studies, ordinal INTEGER NOT NULL,
    observable TEXT NOT NULL, status TEXT NOT NULL, summary TEXT NOT NULL,
    locators_json TEXT NOT NULL, PRIMARY KEY(study_id,ordinal));
CREATE TABLE not_reported(study_id TEXT NOT NULL REFERENCES studies,
    observable TEXT NOT NULL, PRIMARY KEY(study_id,observable));
CREATE TABLE model_absences(case_id TEXT NOT NULL REFERENCES models,
    observable TEXT NOT NULL, PRIMARY KEY(case_id,observable));
CREATE VIEW initial_assets AS SELECT m.*,o.label AS order_label FROM models m
    JOIN orders o USING(order_id) WHERE m.initial_asset=1;
CREATE VIEW order_summary AS SELECT o.order_id,o.label,
    count(m.case_id) AS asset_entries,count(DISTINCT m.family_id) AS model_families
    FROM orders o JOIN models m USING(order_id) WHERE m.initial_asset=1 GROUP BY o.order_id;
CREATE VIEW literature_evidence AS SELECT m.case_id,m.set_id,m.label AS model,
    o.label AS topological_order,s.study_id,s.method,s.geometry,s.applicability,s.parameters_json,
    s.bond_json,i.ordinal AS instance_ordinal,i.description AS size_description,
    i.sites,i.unit_cells,i.projected_orbitals,i.lowest_band_orbitals,i.particles,e.observable,e.status,
    e.summary,e.locators_json,p.source_id,p.title,p.version,p.url
    FROM studies s JOIN models m USING(case_id) JOIN orders o USING(order_id)
    JOIN sources p USING(source_id) JOIN instances i USING(study_id)
    JOIN evidence e USING(study_id);
"""


def build_database(data, output):
    """Atomically replace a derived database after all integrity checks pass."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".literature-", suffix=".sqlite", delete=False) as f:
        temporary = Path(f.name)
    try:
        with sqlite3.connect(temporary) as db:
            db.executescript(DDL)
            metadata = {k: v for k, v in data.items()
                        if k not in {"sources", "orders", "families", "models", "studies"}}
            metadata.update(canonical_catalogue_sha256=hashlib.sha256(encoded(data).encode()).hexdigest(),
                            statistics=statistics(data))
            for key, value in metadata.items():
                db.execute("INSERT INTO metadata VALUES (?,?)", (key, encoded(value)))
            for x in data["sources"]:
                db.execute("INSERT INTO sources VALUES (?,?,?,?,?,?)", (x["source_id"],x["title"],x["version"],x["url"],x.get("doi"),encoded(x)))
            for x in data["orders"]:
                db.execute("INSERT INTO orders VALUES (?,?,?,?,?)", (x["order_id"],x["label"],x["statistics"],x["identification_scope"],encoded(x)))
            for x in data["families"]:
                db.execute("INSERT INTO families VALUES (?,?)", (x["family_id"],x["label"]))
            for x in data["models"]:
                db.execute("INSERT INTO models VALUES (?,?,?,?,?,?,?,?,?,?,?)", (x["case_id"],x["set_id"],x["family_id"],x["label"],int(x["initial_asset"]),x["order_id"],x["input"]["status"],x["release_scope"],x["construction"]["summary"],x["reference_match"]["status"],encoded(x)))
                for ref in x["references"]:
                    db.execute("INSERT INTO model_references VALUES (?,?,?,?,?)", (x["case_id"],ref["source_id"],ref["role"],ref["locator"],ref["scope"]))
                for observable in x["not_reported_in_inspected_references"]:
                    db.execute("INSERT INTO model_absences VALUES (?,?)", (x["case_id"], observable))
            for x in data["studies"]:
                db.execute("INSERT INTO studies VALUES (?,?,?,?,?,?,?,?,?,?)", (x["study_id"],x["case_id"],x["source_id"],x["method"],x["geometry"],x["applicability"],encoded(x["parameters"]),encoded(x["bond_dimension"]),encoded(x["locators"]),encoded(x)))
                for i, instance in enumerate(x["instances"]):
                    db.execute("INSERT INTO instances VALUES (?,?,?,?,?,?,?,?,?)", (x["study_id"],i,instance["description"],instance.get("sites"),instance.get("unit_cells"),instance.get("projected_orbitals"),instance.get("lowest_band_orbitals"),instance.get("particles"),encoded(instance)))
                for i, evidence in enumerate(x["evidence"]):
                    db.execute("INSERT INTO evidence VALUES (?,?,?,?,?,?)", (x["study_id"],i,evidence["observable"],evidence["status"],evidence["summary"],encoded(evidence["locators"])))
                for observable in x["not_reported"]:
                    db.execute("INSERT INTO not_reported VALUES (?,?)", (x["study_id"],observable))
            if db.execute("PRAGMA foreign_key_check").fetchall() or db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Derived database failed integrity checks.")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def select_asset(data, case_id):
    """Export one target-aware ordinary research resource, without hidden lookups."""
    model = next((x for x in data["models"] if x["case_id"] == case_id), None)
    if model is None or not model["initial_asset"]:
        raise ValueError("Select an initial topological-model asset, not an Ising control.")
    studies = [x for x in data["studies"] if x["case_id"] == case_id]
    source_ids = {x["source_id"] for x in studies} | {x["source_id"] for x in model["references"]}
    return {"schema": "testset-literature-asset@1", "scope": data["scope"],
            "source_commit": data["source_commit"], "model": model,
            "order": next(x for x in data["orders"] if x["order_id"] == model["order_id"]),
            "studies": studies, "sources": [x for x in data["sources"] if x["source_id"] in source_ids],
            "observable_conventions": data["observable_conventions"],
            "audience": "Literature-informed proposer or evaluator; never a blind numerical task."}


def render_index(data):
    """Human-readable entry points; detailed parameters remain in the JSON/DB."""
    def cell(value):
        return str(value).replace("|", "\\|").replace("\n", " ")

    stats = statistics(data)
    sources = {x["source_id"]: x for x in data["sources"]}
    orders = {x["order_id"]: x for x in data["orders"]}
    lines = ["# Testset literature assets", "", "Generated from [catalogue.json](catalogue.json). See [database usage](README.md).", "",
             f"{stats['testsets']} sets; {stats['parameter_entries']} parameter entries in {stats['model_families']} model families. "
             f"{stats['initial_asset_entries']} initial asset entries in {stats['initial_asset_families']} families; "
             f"{stats['prepared_asset_entries']} prepared and {stats['pending_asset_entries']} pending. "
             f"{stats['papers']} inspected sources, {stats['study_records']} scoped study records.", "",
             "Order groups are literature labels, not verified category equivalence. Source claims do not certify this project's reproductions. "
             "ES/counting remains outside first-release standard measurements and acceptance.", "",
             "<details>", "<summary><strong>Compare literature labels, inputs and release scope</strong></summary>", "",
             "| Entry | Literature order group | Initial asset | Input | Release scope |",
             "| --- | --- | --- | --- | --- |"]
    for m in data["models"]:
        order = orders[m["order_id"]]["label"] if m["order_id"] else "None: Ising control"
        lines.append(f"| [{cell(m['case_id']+': '+m['label'])}](#{m['case_id'].lower()}) | {cell(order)} | "
                     f"{'Yes' if m['initial_asset'] else 'No'} | {m['input']['status']} | {m['release_scope']} |")
    lines += ["", "</details>"]
    for m in data["models"]:
        label = html.escape(f"{m['case_id']} · {m['label']}")
        lines += ["", "<details>", f"<summary><strong>{label}</strong></summary>", "",
                  f"## {m['case_id']}", "", m["label"]+".", "", m["construction"]["summary"], "",
                  f"Input: **{m['input']['status']}**; mapping: `{m['reference_match']['status']}`. "
                  f"Literature support: `{m['literature_support']}`. Project reproduction: not assessed here."]
        if m["initial_asset"]:
            lines += ["", f"Source label: {m['literature_order_label']}.", "",
                      "| Method and applicability | Geometry / size | Reported evidence | Source location |",
                      "| --- | --- | --- | --- |"]
            for s in (x for x in data["studies"] if x["case_id"] == m["case_id"]):
                source = sources[s["source_id"]]
                sizes = "; ".join(i["description"] for i in s["instances"])
                evidence = "; ".join(e["observable"]+": "+e["summary"] for e in s["evidence"])
                location = f"[{s['source_id']}]({source['url']}) — "+"; ".join(s["locators"])
                lines.append(f"| {cell(s['method'])}; `{s['applicability']}` | {cell(s['geometry']+' '+sizes)} | {cell(evidence)} | {cell(location)} |")
            absent = m["not_reported_in_inspected_references"]
            if absent:
                lines += ["", "Not reported in the inspected references: "+", ".join(f"`{x}`" for x in absent)+"."]
        lines += ["", "Limits:", ""]+[f"- {x}" for x in m["limitations"]]
        lines += ["", "[Back to catalogue](#testset-literature-assets)", "", "</details>"]
    return "\n".join(lines)+"\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogue", type=Path, default=DEFAULT_CATALOGUE)
    parser.add_argument("--source-root", type=Path, default=HERE.parents[2])
    parser.add_argument("--captures", type=Path, help="Optional directory of inspected source PDFs.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    commands.add_parser("summary")
    build = commands.add_parser("build")
    build.add_argument("--output", type=Path, required=True)
    export = commands.add_parser("export")
    export.add_argument("--case", required=True)
    export.add_argument("--output", type=Path, required=True)
    index = commands.add_parser("index")
    index.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    data = read_catalogue(args.catalogue, source_root=args.source_root.resolve())
    if args.captures is not None:
        check_captures(data, args.captures)
    if args.command == "build":
        build_database(data, args.output)
    elif args.command == "export":
        selected = select_asset(data, args.case)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(selected, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    elif args.command == "index":
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(render_index(data), encoding="utf-8")
    print(json.dumps(statistics(data), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
