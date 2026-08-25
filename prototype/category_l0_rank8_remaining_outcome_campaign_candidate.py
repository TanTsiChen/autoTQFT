#!/usr/bin/env python3
"""Bind the fixed 39-row rank-eight package to outcome-local resume.

This is a narrow launcher/reader, not a new persistence format.  The package
and generic outcome campaign retain their own durable ownership.  The returned
summary records the disjoint 6 known-positive + 39 experimental partition but
does not claim an exhaustive categorification search or activate solver skips.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from types import MappingProxyType

import canonical_identity as CI
import category_l0_rank8_remaining_structured_ansatz_batch_candidate as PACKAGE
import theory_structured_ansatz_braided_outcome_batch_resume as CAMPAIGN
import theory_structured_ansatz_candidate_batch as BATCH


_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})
_TEST_TOKEN = object()


class Rank8RemainingOutcomeCampaignRejected(ValueError):
    """The rank-eight package, exact batch, or outcome campaign changed."""


def _reject(message):
    raise Rank8RemainingOutcomeCampaignRejected(message)


def _open_package(package_directory, accounting, pointed, group):
    try:
        summary = PACKAGE.reopen(
            package_directory, accounting, pointed, group)
        raw = (Path(package_directory) / PACKAGE._BATCH_FILE).read_bytes()
        batch = BATCH.loads(raw, root=str(package_directory))
    except (PACKAGE.Rank8RemainingStructuredAnsatzBatchRejected,
            BATCH.StructuredAnsatzCandidateBatchRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8RemainingOutcomeCampaignRejected(
            "the fixed rank-eight candidate package did not reopen") from exc
    if (summary.get("public_durable_reopen_passed") is not True or
            summary.get("candidate_count") != 39 or
            summary.get("batch_id") != batch["batch_id"] or
            batch["body"]["candidate_count"] != 39 or
            summary.get("workload_ordinals") != [
                ordinal for ordinal in range(1, 46)
                if ordinal not in {1, 2, 3, 11, 12, 17}] or
            CI.canonical_bytes(batch) != raw):
        _reject("the fixed rank-eight 6+39 partition changed")
    return summary, batch


def _summary(package, campaign):
    if (campaign.get("batch_id") != package["batch_id"] or
            campaign.get("candidate_count") != 39 or
            campaign.get("all_candidate_outcomes_deep_reopened") is not True or
            campaign.get("terminal_root_not_resume_eligible") is not True or
            any(campaign.get(name) is not value
                for name, value in CAMPAIGN._FALSE_AUTHORITIES.items())):
        _reject("the rank-eight outcome campaign returned the wrong batch")
    positive = campaign["verified_positive_candidate_count"]
    unresolved = campaign["unresolved_normal_return_candidate_count"]
    if (type(positive) is not int or type(unresolved) is not int or
            positive < 0 or unresolved < 0 or positive + unresolved != 39):
        _reject("the rank-eight outcome partition changed")
    return {
        "package_id": package["package_id"],
        "batch_id": package["batch_id"],
        "campaign_plan_id": campaign["plan_id"],
        "campaign_result_id": campaign["result_id"],
        "campaign_complete_id": campaign["complete_id"],
        "input_work_item_count": 45,
        "previously_verified_positive_work_item_count": 6,
        "experimental_candidate_count": 39,
        "new_verified_positive_candidate_count": positive,
        "unresolved_normal_return_candidate_count": unresolved,
        "observed_verified_positive_work_item_lower_bound": 6 + positive,
        "all_39_candidate_outcomes_deep_reopened": True,
        "unresolved_is_not_nonexistence": True,
        "observed_yield_is_not_solution_family_exhaustion": True,
        "general_solver_skip_activation_performed": False,
        "released_database_used_as_resume_root": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _run(package_directory, accounting, pointed, group, output_directory,
         campaign_run, *, _test_token=None):
    if _test_token is not _TEST_TOKEN and campaign_run is not CAMPAIGN.run:
        _reject("rank-eight outcome campaign route is not production")
    package, batch = _open_package(
        package_directory, accounting, pointed, group)
    campaign = campaign_run(
        batch, source_root=str(package_directory),
        output_directory=output_directory)
    return _summary(package, campaign)


def run(package_directory, accounting, pointed, group, output_directory):
    """Run/resume the fixed 39 candidate package through public ownership."""
    try:
        return _run(
            package_directory, accounting, pointed, group, output_directory,
            CAMPAIGN.run)
    except Rank8RemainingOutcomeCampaignRejected:
        raise
    except (CAMPAIGN.StructuredAnsatzBraidedOutcomeBatchRejected,
            KeyError, OSError, TypeError, ValueError) as exc:
        raise Rank8RemainingOutcomeCampaignRejected(
            "rank-eight outcome campaign failed closed") from exc


def _reopen(package_directory, accounting, pointed, group,
            output_directory, campaign_reopen, *, _test_token=None):
    if (_test_token is not _TEST_TOKEN and
            campaign_reopen is not CAMPAIGN.reopen):
        _reject("rank-eight outcome reopen route is not production")
    package, _batch = _open_package(
        package_directory, accounting, pointed, group)
    return _summary(package, campaign_reopen(output_directory))


def reopen(package_directory, accounting, pointed, group, output_directory):
    """Deep-reopen the fixed package and terminal outcome campaign."""
    try:
        return _reopen(
            package_directory, accounting, pointed, group, output_directory,
            CAMPAIGN.reopen)
    except Rank8RemainingOutcomeCampaignRejected:
        raise
    except (CAMPAIGN.StructuredAnsatzBraidedOutcomeBatchRejected,
            KeyError, OSError, TypeError, ValueError) as exc:
        raise Rank8RemainingOutcomeCampaignRejected(
            "rank-eight terminal outcome campaign failed closed") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print("rank8 remaining outcome campaign: UNRUN (Python API only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
