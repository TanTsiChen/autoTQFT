"""Finite Corollary-5 orbit of a fully checked, canonically encoded source.

Only discrete permutations happen here. The caller must bind the full source
checker, complete Cuntz construction and qualified positive category receipt.
Calling this function alone proves neither source validity nor category identity.
No unrestricted GL, braided, global-census or novelty claim follows.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1
"""

import hashlib
from math import gcd

from autotqft.evidence import exact_json as CI


RULESET = "evans-gannon-corollary5-cyclic-automorphism-orbit@v1"


def canonical_source_orbit(source):
    """Return the whole canonical tuple, not merely a digest for deduplication."""
    body = source["body"]
    n, p = body["order"], body["pairing_parameter"]
    expected_id = "cyclic-near-group-exact-invariants-sha256-" + hashlib.sha256(
        b"autoTQFT\0cyclic-near-group-exact-invariants@v1\0" + CI.canonical_bytes(body)).hexdigest()
    if (source["schema"] != "cyclic-near-group-exact-invariants@v1-candidate" or
            source["artifact_id"] != expected_id or
            body["family"] != "cyclic_near_group_n_equals_order" or
            body["equation_profile"] != "evans_gannon_corollary5_n_equals_order@v1" or
            type(n) is not int or n < 1 or body["multiplicity"] != n or
            type(p) is not int or not 0 <= p < n or gcd(p, n) != 1 or
            not isinstance(body["a"], list) or len(body["a"]) != n or
            not isinstance(body["b"], list) or len(body["b"]) != n):
        raise ValueError("source is outside the canonical cyclic orbit domain")
    multipliers = [m for m in range(n) if gcd(m, n) == 1]
    members = {}
    for m in multipliers:
        indices = [m * x % n for x in range(n)]
        member = dict(normal_form=RULESET, family=body["family"],
            equation_profile=body["equation_profile"], order=n, multiplicity=n,
            pairing_parameter=p * m * m % n, c=body["c"],
            a=[body["a"][i] for i in indices], b=[body["b"][i] for i in indices])
        members[CI.canonical_json(member)] = member
    canonical = min(members)
    return dict(canonical_tuple=CI.loads_exact_json(canonical),
        canonical_sha256=hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        automorphism_denominator=len(multipliers), orbit_size=len(members))
