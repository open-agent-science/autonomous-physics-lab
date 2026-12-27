"""TASK-1099. Freeze the DEBCat side of the identity boundary, entirely offline."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
DATA = "data/textbook_formula_audit/stellar_ml"
RUN = "results/EXP-0015/RUN-0001"
ROWS = f"{DATA}/debcat_component_rows.yaml"
ROSTER = f"{DATA}/debcat_holdout_manifest.yaml"
PAPER = "docs/reviews/stellar-chara-paper-level-source-pin-dedupe-preflight.md"
MANIFEST = ROOT / DATA / "debcat_exclusion_universe.json"
SCHEMA = MANIFEST.with_suffix(".schema.json")
PINS = {
    ROWS: "7e8fe4a2359f53f7fd7c80cdba5f56dc024fa45f985879d3faecb8bc8398db08",
    ROSTER: "6972737b237e221b42d44b60a817f244f3c79b0ac01c448e1504d8d91457a5ee",
    PAPER: "d10a7ea9688989aefb71a8c745085b2380a2aa7c22948f9f71968adf4d207484",
    f"{RUN}/inputs/dataset.yaml": "1b94a2179a3c9b7c1bbddf7ddd468d81697d64401708f6eca88d44766ea7b359",
}
OLD_ROWS = "9bc2cc7946ec0d0789a1a3bc1572f30c49e4b7a2ad7ffa07bf93bf2ab521bcaa"
SOURCE = "326902535b4da2fd94f227806ff339247d6df224ef8faea8857703e553b464da"
DUPLICATE = "Gaia_DR3_4658237043035232256"
AMBIGUOUS = "AMBIGUOUS_IDENTITY"
EXCLUDE = "EXCLUDE_WHOLE_SYSTEM"
UNRESOLVED = "UNRESOLVED_NO_CLEARANCE"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def pinned(path: str) -> bytes:
    data = (ROOT / path).read_bytes()
    require(hashlib.sha256(data).hexdigest() == PINS[path], f"Source changed: {path}")
    return data


def check_lineage(rows: bytes, historical: bytes | None) -> None:
    # Only parse provenance fields. The auxiliary dataset record predates TASK-0779.
    result = (ROOT / RUN / "result.yaml").read_bytes()
    require(b"result_id: RESULT-0022" in result.splitlines(), "Wrong result")
    start, end = b"\ninput_file_hashes:\n", b"\ncode_reference:"
    require(
        result.count(start) == result.count(end) == 1 and result.index(start) < result.index(end),
        "Result provenance boundaries",
    )
    block = result.split(start)[1].split(end)[0]
    require(
        all(
            re.fullmatch(
                rb"  (config|experiment|hypothesis|task):|    (path|sha256): [a-zA-Z0-9_/.-]+", line
            )
            for line in block.splitlines()
        ),
        "Unexpected input field",
    )
    inputs = yaml.safe_load(block)
    require(set(inputs) == {"experiment", "config", "task", "hypothesis"}, "Input roster")
    for name, spec in inputs.items():
        path = f"{RUN}/inputs/{name}.yaml"
        require(spec["path"] == path, "Input path")
        data = (ROOT / path).read_bytes()
        require(hashlib.sha256(data).hexdigest() == spec["sha256"], "Input digest")
        if name == "experiment":
            require(f"  dataset_path: ../{ROWS}".encode() in data.splitlines(), "Dataset path")
    aux = pinned(f"{RUN}/inputs/dataset.yaml").splitlines()
    for line in (
        f"rows_path: {ROWS}",
        f"rows_sha256: {OLD_ROWS}",
        f"holdout_manifest_path: {ROSTER}",
        f"holdout_manifest_sha256: {PINS[ROSTER]}",
        f"source_snapshot_sha256: {SOURCE}",
    ):
        require(line.encode() in aux, "Dataset provenance")
    if historical is not None:
        require(hashlib.sha256(historical).hexdigest() == OLD_ROWS, "Historical digest")
        require(historical.split(b"\nrows:\n")[1] == rows.split(b"\nrows:\n")[1], "Row drift")


def normalize(name: str) -> str:
    require(name.isascii(), "Unsupported identifier")
    value = name.strip().upper()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1].strip()
    value = re.sub(r"^V\*[\s_]+", "", value)
    value = re.sub(r"[\s_]+", "", value)
    require(bool(re.fullmatch(r"[A-Z0-9.+-]+", value)), "Unsupported identifier")
    return value


def group_rows(rows: bytes) -> dict:
    # The reviewed YAML layout is byte-pinned. Project only the three identity keys.
    fields = re.findall(rb"^(- row_id|  system_id|  component): ([^\n]+)$", rows, re.M)
    groups = defaultdict(dict)
    for row, sid, comp in zip(*[iter(fields)] * 3, strict=True):
        require(
            (row[0], sid[0], comp[0]) == (b"- row_id", b"  system_id", b"  component"),
            "Identity field order",
        )
        name, rid, part = sid[1].decode("ascii"), row[1].decode("ascii"), comp[1].decode("ascii")
        match = re.fullmatch(rf"DEBCAT-{re.escape(name)}(?:-OCC([12]))?-C([12])", rid)
        if not match or match[2] != part:
            raise ValueError("Broken component linkage")
        slot = (match[1] or "", part)
        require(slot not in groups[name], "Duplicate component")
        groups[name][slot] = rid
    return groups


def systems(rows: bytes, roster: bytes) -> list[dict]:
    groups = group_rows(rows)
    names = re.findall(rb"^- system_id: ([^\n]+)$", roster, re.M)
    counts = re.findall(rb"^  n_components_total: ([0-9]+)$", roster, re.M)
    expected = {name.decode("ascii"): int(n) for name, n in zip(names, counts, strict=True)}
    require(len(names) == len(expected) == 373 and sum(expected.values()) == 748, "Roster")
    require({name: len(x) for name, x in groups.items()} == expected, "Membership drift")
    aliases = defaultdict(list)
    paper = pinned(PAPER).decode("utf-8")
    controls = re.findall(r"^\| `(HD \d+)` \| `([^`]+)` \| `DEBCAT-([^`]+)-C1`", paper, re.M)
    require(len(controls) == 2, "Published positive controls")
    for hd, variable, name in controls:
        require(name in groups and normalize(variable) == normalize(name), "Alias linkage")
        aliases[name].append(normalize(hd))
    output = []
    for name, slots in sorted(groups.items()):
        occurrences = ("1", "2") if name == DUPLICATE else ("",)
        require(set(slots) == {(o, c) for o in occurrences for c in "12"}, "Incomplete pair")
        output.append(
            {
                "system_id": name,
                "aliases": sorted([normalize(name), *aliases.get(name, [])]),
                "pairs": [{"C1": slots[o, "1"], "C2": slots[o, "2"]} for o in occurrences],
                "coordinates": None,
                "reference_epoch": None,
                "status": AMBIGUOUS if name == DUPLICATE else "SINGLE_SOURCE_KEY",
                "evidence": ["rows", "roster"] + (["paper"] if name in aliases else []),
            }
        )
    frequencies = Counter(key for unit in output for key in match_keys(unit))
    require(len(frequencies) == 375 + 748 and max(frequencies.values()) == 1, "Identity collision")
    return output


def match_keys(unit: dict) -> list[str]:
    links = [normalize(rid) for pair in unit["pairs"] for rid in pair.values()]
    return unit["aliases"] + links


def disposition(
    units: list[dict],
    names: list[str],
    *,
    probable_system_ids: tuple[str, ...] = (),
    coordinate_or_epoch_gap: bool = False,
    conflict: bool = False,
) -> str:
    """One decision for a whole system. Supply identifiers from all components together."""
    if coordinate_or_epoch_gap or conflict:
        return AMBIGUOUS
    try:
        keys = {normalize(name) for name in names}
    except ValueError:
        return AMBIGUOUS
    probable = set(probable_system_ids)
    if probable.difference(unit["system_id"] for unit in units):
        return AMBIGUOUS
    hits = [
        unit
        for unit in units
        if unit["system_id"] in probable or keys.intersection(match_keys(unit))
    ]
    if len(hits) > 1 or any(unit["status"] == AMBIGUOUS for unit in hits):
        return AMBIGUOUS
    return EXCLUDE if hits else UNRESOLVED


def build(historical: bytes | None = None) -> dict:
    rows = pinned(ROWS)
    check_lineage(rows, historical)
    return {
        "version": "TASK-1099/v1",
        "result": "RESULT-0022",
        "source_snapshot_sha256": SOURCE,
        "sources": {
            key: {"path": path, "sha256": PINS[path]}
            for key, path in (("rows", ROWS), ("roster", ROSTER), ("paper", PAPER))
        },
        "systems": systems(rows, pinned(ROSTER)),
    }


def encode(document: dict) -> bytes:
    schema = json.loads(SCHEMA.read_bytes())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(document)
    # Keep one line per source key so reviews expose membership changes locally.
    header = {k: v for k, v in document.items() if k != "systems"}
    lines = ",\n".join("    " + json.dumps(unit, sort_keys=True) for unit in document["systems"])
    prefix = json.dumps(header, indent=2, sort_keys=True)[:-2]
    return (prefix + ',\n  "systems": [\n' + lines + "\n  ]\n}\n").encode("ascii")


def check_bytes(candidate: bytes, expected: bytes) -> None:
    require(candidate == expected, "Manifest drift or noncanonical ordering")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-rows", type=Path, help="Optional pre-TASK-0779 file")
    parser.add_argument("--write", action="store_true", help="Regenerate the manifest")
    args = parser.parse_args()
    doc = build(args.historical_rows.read_bytes() if args.historical_rows else None)
    raw = encode(doc)
    if args.write:
        MANIFEST.write_bytes(raw)
    check_bytes(MANIFEST.read_bytes(), raw)
    print(hashlib.sha256(raw).hexdigest(), MANIFEST.name)
    print("Historical row payload verified" if args.historical_rows else "Current inputs verified")


if __name__ == "__main__":
    main()
