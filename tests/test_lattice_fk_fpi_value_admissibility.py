"""Metadata invariants for the frozen TASK-1081 ledger. No network or paper data."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "data/lattice_qcd"
MANIFEST = FOLDER / "fk_fpi_source_manifest.yaml"
LEDGER = FOLDER / "fk_fpi_value_admissibility.yaml"
REVIEW = ROOT / "docs/reviews/lattice_qcd/fk-fpi-value-admissibility.md"
HOLD = "PARTIAL_SOURCE_HOLD"
ADMIT = "VALUE_SOURCE_ADMISSIBLE"
AMBIGUOUS = "VALUE_SOURCE_AMBIGUOUS"
INCOMPATIBLE = "SEMANTICS_INCOMPATIBLE"
RIGHTS = "RIGHTS_BLOCKED"
EXPECTED = {
    "pub-fnal-milc-17": ("(7.28)", AMBIGUOUS),
    "pub-hpqcd-13a": ("(18)", RIGHTS),
    "pub-etm-14e": ("(24)", RIGHTS),
    "pub-callat-20": ("(1.4)", ADMIT),
    "pub-etm-21": ("(78)", AMBIGUOUS),
    "pub-rbc-ukqcd-14b": ("(71)", INCOMPATIBLE),
    "pub-hpqcd-ukqcd-07": ("Fig. 2", INCOMPATIBLE),
    "pub-milc-10": ("first unnumbered display", AMBIGUOUS),
    "pub-bmw-10": ("(12)", INCOMPATIBLE),
    "pub-bmw-16": ("(19)", RIGHTS),
    "pub-qcdsf-ukqcd-16": ("(20)", AMBIGUOUS),
}


def _ledger():
    return yaml.safe_load(LEDGER.read_text(encoding="utf-8"))


def _check_metadata(obj):
    if isinstance(obj, dict):
        assert not {
            "value",
            "central_value",
            "quoted_uncertainty",
            "uncertainty_magnitude",
            "average_value",
            "covariance_magnitude",
            "residual",
            "tension",
            "numeric_rows",
            "score",
            "weights",
            "folds",
        }.intersection(obj)
        for item in obj.values():
            _check_metadata(item)
    elif isinstance(obj, list):
        assert obj
        for item in obj:
            _check_metadata(item)
    else:
        assert isinstance(obj, (str, bool))
        if isinstance(obj, str):
            assert obj.strip()
            # Permit bibliographic identifiers, equation labels and sections.
            prose = re.sub(r"https?://\S+|10\.\d{4,}/\S+|\d{4}\.\d{4,5}v\d+", "", obj)
            prose = re.sub(r"\(\d+\.\d+\)|Sec\. \d+\.\d+", "", prose)
            assert not re.search(r"\d+\.\d+", prose)
            assert not re.search(r"±|\+/-|\d+\.\d+\s*\(\d+\)|^\s*[+-]?\d+(\.\d+)?\s*$", obj)


def test_frozen_inventory_and_metadata_boundary():
    ledger = _ledger()
    _check_metadata(ledger)
    assert ledger["task_id"] == "TASK-1081"
    assert ledger["verdict"] == HOLD
    assert ledger["metadata_only"] is True
    for field in ("numeric_activation", "flag_as_row", "reconstruct_covariance"):
        assert ledger[field] is False
    assert ledger["policy"]["pool_flavor_sectors"] is False
    assert ledger["policy"]["candidate"] == "charged_pure_qcd_with_strong_isospin"
    assert ROOT / ledger["source_manifest"] == MANIFEST
    assert ledger["source_manifest_sha256"] == hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
    manifest = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    assert [s["publication_id"] for s in ledger["sources"]] == list(EXPECTED)
    for row, source in zip(ledger["sources"], manifest["publications"], strict=True):
        for field in ("publication_id", "doi", "arxiv", "citation"):
            assert row[field] == source[field]
        assert row["flavor_content"] == source["observable"]["flavor_content"].replace("; ", ", ")
        assert re.fullmatch("[0-9a-f]{64}", row["arxiv_pdf_sha256"])
        anchor, status = EXPECTED[row["publication_id"]]
        assert anchor in row["arxiv_locator"]
        assert row["classification"] == status


def test_convention_total_and_rights_are_distinct():
    rows = {row["publication_id"]: row for row in _ledger()["sources"]}
    for key, row in rows.items():
        assert set(row) == {
            "publication_id",
            "doi",
            "arxiv",
            "citation",
            "arxiv_pdf_sha256",
            "arxiv_locator",
            "flavor_content",
            "scheme_scale",
            "convention",
            "isospin_qed",
            "normalization",
            "uncertainty_components",
            "uncertainty_basis",
            "uncertainty_note",
            "covariance_class",
            "covariance_scope",
            "rights",
            "classification",
            "reason",
        }
        rights = row["rights"]
        assert rights["evidence"] and rights["arxiv_notice"]
        assert rights["status"] in {
            "journal_cc_by",
            "unverified_for_intake",
            "proceedings_nc_sa_hold",
        }
        assert row["covariance_class"] in {
            "internal_fit",
            "internal_bootstrap",
            "heavy_mesons_only",
            "component_budget",
        }
        assert all(re.fullmatch(r"[a-zA-Z0-9_]+", item) for item in row["uncertainty_components"])
        if rights["status"] == "journal_cc_by":
            assert rights["licence"] in {
                "https://creativecommons.org/licenses/by/3.0/",
                "https://creativecommons.org/licenses/by/4.0/",
            }
            assert rights["edition_url"].startswith("https://")
            assert EXPECTED[key][0] in rights["edition_locator"]
            assert re.fullmatch("[0-9a-f]{64}", rights["edition_sha256"])
        if row["convention"] == "iso_only":
            assert row["classification"] == INCOMPATIBLE
        elif row["uncertainty_basis"] == "unresolved":
            assert row["classification"] == AMBIGUOUS
        else:
            assert row["convention"] == "charged"
            assert row["uncertainty_basis"] == "reported_total"
            assert row["classification"] == (
                ADMIT if rights["status"] == "journal_cc_by" else RIGHTS
            )
    for key in ("pub-fnal-milc-17", "pub-milc-10"):
        assert {"systematic_upper", "systematic_lower"} <= set(rows[key]["uncertainty_components"])
    assert rows["pub-milc-10"]["rights"]["status"] == "proceedings_nc_sa_hold"
    assert "(11)" in rows["pub-etm-21"]["arxiv_locator"]
    assert "after Eq. (23)" in rows["pub-qcdsf-ukqcd-16"]["arxiv_locator"]


def test_review_routes_every_frozen_source():
    review = REVIEW.read_text(encoding="utf-8")
    assert HOLD in review
    for row in _ledger()["sources"]:
        lines = [line for line in review.splitlines() if f"/pdf/{row['arxiv']}#" in line]
        assert len(lines) == 1
        assert f"| {row['classification']} |" in lines[0]
