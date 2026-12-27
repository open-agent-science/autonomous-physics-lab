"""Offline TASK-1099 checks. Read identity fields only, never build a target catalogue."""

import copy
import hashlib
import json
import re
from collections import Counter

import pytest
from jsonschema import Draft202012Validator, ValidationError

from scripts import freeze_debcat_exclusion as f

DIGEST = "07117de9f5b5245e03ddd1236688dfed683895728b395ceaf03ceaf1c2fa6c91"


@pytest.fixture(scope="module")
def doc():
    return json.loads(f.MANIFEST.read_bytes())


def test_regeneration_and_integrity(doc):
    raw = f.MANIFEST.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    assert doc == f.build()
    assert raw == f.encode(doc)
    with pytest.raises(ValueError, match="drift"):
        f.check_bytes(raw + b"\n", raw)
    with pytest.raises(ValueError, match="Historical digest"):
        f.build(b"unaudited replacement")


def test_complete_projection_and_order(doc):
    # Independent count from the source lines, without using the builder's tuple parser.
    units = doc["systems"]
    source = f.pinned(f.ROWS)
    by_id = re.findall(rb"^- row_id: (.+)$", source, re.M)
    by_name = re.findall(rb"^  system_id: (.+)$", source, re.M)
    roster = re.findall(rb"^- system_id: (.+)$", f.pinned(f.ROSTER), re.M)
    keys = [u["system_id"] for u in units]
    assert keys == sorted({name.decode() for name in by_name}) == sorted(n.decode() for n in roster)
    assert len(keys) == len(set(keys)) == 373
    assert Counter(name.decode() for name in by_name) == {
        u["system_id"]: 2 * len(u["pairs"]) for u in units
    }
    actual = []
    for unit in units:
        assert unit["coordinates"] is None and unit["reference_epoch"] is None
        assert unit["aliases"] == sorted(set(unit["aliases"]))
        assert f.normalize(unit["system_id"]) in unit["aliases"]
        for i, pair in enumerate(unit["pairs"], 1):
            suffix = f"-OCC{i}" if len(unit["pairs"]) > 1 else ""
            for part in ("C1", "C2"):
                rid = pair[part]
                assert rid == f"DEBCAT-{unit['system_id']}{suffix}-{part}"
                actual.append(rid.encode())
    assert len(actual) == len(set(actual)) == 748
    assert sorted(actual) == sorted(by_id)


def test_reordered_or_disguised_identity_rejected(doc):
    raw = f.MANIFEST.read_bytes()
    changed = copy.deepcopy(doc)
    changed["systems"].reverse()
    with pytest.raises(ValueError, match="drift"):
        f.check_bytes(f.encode(changed), raw)
    changed = copy.deepcopy(doc)
    changed["systems"][0]["aliases"] = ["PLAUSIBLEBUTUNSOURCED"]
    with pytest.raises(ValueError, match="drift"):
        f.check_bytes(f.encode(changed), raw)


@pytest.mark.parametrize(
    "field",
    [
        "mass",
        "luminosity",
        "residual",
        "split",
        "lane",
        "score",
        "performance",
        "gaia_source_id",
        "notes",
    ],
)
def test_schema_closed_at_every_object(doc, field):
    validator = Draft202012Validator(json.loads(f.SCHEMA.read_bytes()))
    changed = copy.deepcopy(doc)
    unit = changed["systems"][0]
    for node in [changed, changed["sources"], changed["sources"]["rows"], unit, unit["pairs"][0]]:
        node[field] = "forbidden"
        with pytest.raises(ValidationError):
            validator.validate(changed)
        del node[field]


def test_component_loss_or_duplication_stops(doc):
    first = b"- row_id: DEBCAT-X-C1\n  system_id: X\n  component: 1\n"
    with pytest.raises(ValueError, match="Duplicate"):
        f.group_rows(first + first)
    with pytest.raises(ValueError, match="linkage"):
        f.group_rows(first.replace(b"-C1", b"-C2"))
    with pytest.raises(ValueError, match="Membership"):
        f.systems(first, f.pinned(f.ROSTER))
    changed = copy.deepcopy(doc)
    changed["systems"][0]["pairs"][0].pop("C2")
    with pytest.raises(ValidationError):
        f.encode(changed)


def test_interleaved_duplicate_is_quarantined(doc):
    units = doc["systems"]
    ambiguous = [unit for unit in units if unit["status"] == f.AMBIGUOUS]
    assert [unit["system_id"] for unit in ambiguous] == [f.DUPLICATE]
    pairs = ambiguous[0]["pairs"]
    assert len(pairs) == 2
    assert f.disposition(units, [f.DUPLICATE]) == f.AMBIGUOUS
    for i, pair in enumerate(pairs, 1):
        for rid in pair.values():
            assert f"-OCC{i}-" in rid
            assert f.disposition(units, [rid]) == f.AMBIGUOUS


def test_paper_controls_and_normalization(doc):
    units = doc["systems"]
    assert {u["system_id"]: u["aliases"] for u in units if "paper" in u["evidence"]} == {
        "V1022_Cas": ["HD224355", "V1022CAS"],
        "V1143_Cyg": ["HD185912", "V1143CYG"],
    }
    assert len({a for u in units for a in u["aliases"]}) == 375
    assert f.normalize(" 'V* v1022_Cas' ") == "V1022CAS"
    assert len({f.normalize(s) for s in ("J01+2", "J01-2", "J01.2", "J1.2", "J012")}) == 5
    for name in ["hd 224355", "HD_185912", "V* V1143 Cyg", "V1022_Cas"]:
        assert f.disposition(units, [name]) == f.EXCLUDE


def test_one_component_excludes_both_and_uncertainty_never_clears(doc):
    units = doc["systems"]
    for part in ("C1", "C2"):
        assert f.disposition(units, ["UNKNOWN", f"DEBCAT-V1143_Cyg-{part}"]) == f.EXCLUDE
    assert f.disposition(units, ["HD224355", "V1022_Cas"]) == f.EXCLUDE
    assert f.disposition(units, ["UNKNOWN"], probable_system_ids=("V1022_Cas",)) == f.EXCLUDE
    assert f.disposition(units, [], probable_system_ids=("UNKNOWN",)) == f.AMBIGUOUS
    assert f.disposition(units, [], probable_system_ids=(f.DUPLICATE,)) == f.AMBIGUOUS
    assert f.disposition(units, [], probable_system_ids=("V1022_Cas", "V1143_Cyg")) == f.AMBIGUOUS
    assert f.disposition(units, ["HD224355"], probable_system_ids=("V1143_Cyg",)) == f.AMBIGUOUS
    assert f.disposition(units, ["UNKNOWN"]) == f.UNRESOLVED
    assert f.disposition(units, []) == f.UNRESOLVED
    assert f.disposition(units, ["HD224355"], conflict=True) == f.AMBIGUOUS
    assert f.disposition(units, ["HD224355", "HD185912"]) == f.AMBIGUOUS
    assert f.disposition(units, ["HD224355"], coordinate_or_epoch_gap=True) == f.AMBIGUOUS
    assert f.disposition(units, [], coordinate_or_epoch_gap=True) == f.AMBIGUOUS
    assert f.disposition(units, ["?"]) == f.AMBIGUOUS
    collision = copy.deepcopy(units[:2])
    for unit in collision:
        unit["aliases"].append("SHARED")
    assert f.disposition(collision, ["shared"]) == f.AMBIGUOUS


def test_component_and_alias_namespace(doc):
    units = doc["systems"]
    keys = [key for unit in units for key in f.match_keys(unit)]
    assert len(keys) == len(set(keys)) == 1123
    synthetic = copy.deepcopy(units[:2])
    rid = synthetic[0]["pairs"][0]["C1"]
    synthetic[1]["aliases"].append(f.normalize(rid))
    assert f.disposition(synthetic, [rid]) == f.AMBIGUOUS


def test_provenance_boundary_failure_stops_before_yaml(monkeypatch):
    rows = f.pinned(f.ROWS)
    malformed = b"result_id: RESULT-0022\ninput_file_hashes:\n  experiment:\n"
    monkeypatch.setattr(f.Path, "read_bytes", lambda self: malformed)
    monkeypatch.setattr(f.yaml, "safe_load", lambda raw: pytest.fail("parsed unbounded block"))
    with pytest.raises(ValueError, match="boundaries"):
        f.check_lineage(rows, None)
    malformed += b"    other_field: forbidden\ncode_reference: unknown\n"
    with pytest.raises(ValueError, match="Unexpected"):
        f.check_lineage(rows, None)
