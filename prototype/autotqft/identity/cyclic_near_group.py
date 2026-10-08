"""Finite Corollary-5 orbits and selected partitions of proved source data.

The mathematical action is conditional on complete source validity. Public
consumers read the original source-theorem proof; they do not reconstruct or
verify a category again. No unrestricted GL, braided, census or novelty claim.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""

import argparse
from itertools import combinations, product
from math import prod

from autotqft.evidence import category as CATEGORY_PROOF, exact_json as CI
from autotqft.identity import selected_partition as PARTITION
from autotqft.identity.spine import abelian_automorphisms


def inspect_source_parent(parent):
    """Project an original theorem source and its optional N-checked coordinates.

    The input is the ordinary complete-product reader's result. Stored-format
    selection and original-proof checks belong to that reader, not this view.
    """
    from autotqft.verification.cyclic_near_group import check_cyclic_fusion_structure
    source = CATEGORY_PROOF.near_group_source(parent)
    subject = parent["complete_presentation_reference"]
    orders = source["group_orders"]
    coordinates = [list(reversed(x)) for x in product(*(range(q) for q in reversed(orders)))]
    data = dict(cyclic_orders=orders, label_coordinates={"g%d" % i: x for i, x in enumerate(coordinates)})
    spec = CI.loads_source_json(parent["complete_spec_raw"])
    structure = None
    try:
        check = check_cyclic_fusion_structure(spec["labels"], spec["unit"], spec["N"], data, "rho")
    except ValueError:
        pass  # Optional coordinates never change the complete category proof.
    else:
        structure = dict(kind="finite_abelian_group", role="invertible_objects",
            data=data, sources=[subject], checks=[dict(check, subject=subject)])
    return dict(subject=subject, parent_proof=parent["result_reference"],
        source=source, source_orbit=source_orbit(source), invertible_objects=structure)


def source_orbit(source):
    """Full finite action on canonical exact coordinates, conditional on source validity.

    The complete source proof already checked reduced rationals and primitive
    irreducible polynomials with exact root indices. These literals have unique
    mathematical values; orbit comparison needs permutations, not new roots.
    """
    orders = source["group_orders"]
    if type(orders) is not list or any(type(q) is not int or q < 2 for q in orders):
        raise ValueError("source group factors must be integers at least two")
    n = prod(orders)
    if (any(type(source[k]) is not list or len(source[k]) != n for k in ("a", "b", "pairing"))
            or any(type(row) is not list or len(row) != n for row in source["pairing"])):
        raise ValueError("source coordinates have the wrong group domain")
    pairing, a, b, c = (source[name] for name in ("pairing", "a", "b", "c"))
    members, denominator = set(), 0
    for indices in abelian_automorphisms(orders):
        denominator += 1
        members.add(CI.canonical_json(dict(group_orders=orders,
            pairing=[[pairing[i][j] for j in indices] for i in indices],
            a=[a[i] for i in indices], b=[b[i] for i in indices], c=c)))
    return dict(canonical_tuple=CI.loads_exact_json(min(members)),
                automorphism_denominator=denominator, orbit_size=len(members))


def selected_category_partition(parents):
    """Selected Corollary-5 partition of original positive source-theorem products.

    Complete N/F acceptance and its selected source proof are premises. An
    unrelated generic positive proof plus an auxiliary proposal is insufficient.
    No reconstruction, full verification, generic gauge solve or global census.
    """
    groups, domains, members = {}, set(), {}
    for parent in parents:
        source = CATEGORY_PROOF.near_group_source(parent)
        normal = source_orbit(source)["canonical_tuple"]
        key = parent["complete_presentation_reference"]["artifact_id"]
        if key in members:
            raise ValueError("source partition repeats a selected presentation")
        members[key] = dict(subject=parent["complete_presentation_reference"], parent_proof=parent["result_reference"])
        domains.add(tuple(normal["group_orders"]))
        groups.setdefault(CI.canonical_json(normal), []).append(key)
    if len(members) < 2 or len(domains) != 1:
        raise ValueError("source partition needs a multi-parent selection on the same finite group")
    classes = sorted(tuple(sorted(group)) for group in groups.values())
    edges = [(group[0], key, "EQUIVALENT") for group in classes for key in group[1:]]
    edges.extend((left[0], right[0], "DISTINCT") for left, right in combinations(classes, 2))
    return dict(selected_subjects=[members[key] for key in sorted(members)],
        mathematical_ruleset="complex-linear-fusion-equivalence@v1",
        assurance_profile="evans-gannon-corollary5-complete-unitary-parents@v1",
        plan=PARTITION.check(members, edges, classes), pair_facts=sorted(edges), selected_scope_only=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect").add_argument("verification")
    commands.add_parser("partition").add_argument("verification", nargs="+")
    args = parser.parse_args(argv)
    if args.command == "inspect":
        result = inspect_source_parent(CATEGORY_PROOF.read(args.verification, include_construction=False))
    else:
        result = selected_category_partition(
            CATEGORY_PROOF.read(path, include_construction=False) for path in args.verification)
    print(CI.source_bytes(result).decode("utf-8"))


if __name__ == "__main__":
    main()
