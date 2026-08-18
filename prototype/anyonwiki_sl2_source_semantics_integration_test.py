#!/usr/bin/env python3
"""Bind the accepted AnyonWiki S/h contract to the configured pinned source."""

from __future__ import annotations

import os
from pathlib import Path

import anyonwiki_sl2_source_semantics as SUBJECT


def main() -> None:
    root = os.environ.get("ANYONWIKI_DIR")
    if not root:
        raise SUBJECT.AnyonWikiSL2SemanticsOperationalUnavailable(
            "ANYONWIKI_DIR is not configured"
        )
    profile = SUBJECT.load_profile()
    SUBJECT.validate_repository_binding(profile)
    SUBJECT.validate_source_binding(profile, Path(root))
    print(
        "anyonwiki_sl2_source_semantics_integration_test=PASS "
        "accepted_decision_equation_audit_and_six_pinned_source_evidence_files_bound "
        "no_value_or_release_authority"
    )


if __name__ == "__main__":
    main()
