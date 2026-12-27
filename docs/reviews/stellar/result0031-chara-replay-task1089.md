# RESULT-0031 reproduces exactly and remains inconclusive

TASK-1089 · EXP-0023 / RUN-0001 · Stellar mass–luminosity transfer

**Gate B passed locally.** The fixed exponent reduced mean absolute error by
0.036787 dex relative to the strongest control. The predeclared rule required
0.040000 dex, leaving a shortfall of 0.003213 dex. The scientific verdict
remains `INCONCLUSIVE` for these six binary systems.

## Identity and execution

[PR #1648](https://github.com/open-agent-science/autonomous-physics-lab/pull/1648)
restored the publisher from [PR #1609](https://github.com/open-agent-science/autonomous-physics-lab/pull/1609).
TASK-1075 had stopped before scoring. TASK-1049 addressed the sources only.

| Role | Contributor and GitHub handle | Tool | Model |
| --- | --- | --- | --- |
| Publisher | gladunrv | Codex | GPT-5 Codex |
| Replayer | u9lyfish | Codex | GPT-6 |

Before scoring, the repository's identity check rejected the publisher
identity as a negative control and admitted the replayer. The replayer
confirmed that u9lyfish and gladunrv are different people. Both used
Codex, so both comparisons carry the `same-agent-tool` warning. The
published answers were visible throughout.

The run used macOS 27.3.1 arm64, CPython 3.12.16, APL 0.2.0, PyYAML 6.0.5
and a private virtual environment. Scoring uses deterministic arithmetic
without random draws. Python hash seed was 0 and numerical thread limits
were 1. The initial comparison finished at 2026-12-27 08:17:45 UTC and the
original-commit comparison at 08:19:31 UTC, according to the host clock.

## Why there are two runs

The repaired reference is
`60f47e5ff7dae4035a8431448601fd60087b2062`. The helper checks the five
archived inputs there, then runs the live workflow. That workflow copies
the live TASK-1050 file, whose status advanced from `REVIEW_READY` to
`DONE`. This single-line lifecycle difference changes the copied task
digest to `517a49932b5f43d151babfc9a696110ae4e4be0582d0451b82f6b227b9c22bde`.
The current checkout alone therefore supplies only four byte-identical
regenerated inputs.

I additionally ran the safe workflow at the published code commit
`922dd4cb41e81508b47e6e453dac62f9c8538a0b` in a separate clean worktree.
The CLI, engine and workflow matched the repaired checkout byte for byte.
This run regenerated **all five** archived input hashes exactly. I compared
the emitted result to the later, publisher-repaired reference with the
Gate B helper's comparison mode. The older tree supplies the executable
code. Its own earlier stored result is not the comparison target.

| Input or output | SHA-256 |
| --- | --- |
| Config | `bca280b172e5cb0c0c27c99ca3bd40562fa6db44d50f471629895fa3b9d85827` |
| Experiment | `1970b6c8eca240bf626535773dc058179869407ba2b4a6c57b3a9dc31ef9e52b` |
| Hypothesis | `81d4b41157e0fa66c12166123c5f94048496bff17ff8da8d9757f13a5ea95559` |
| Frozen task | `10617ca8dd900f30e9b96d609cfb4c1d55edcee501dbd2f3e935e3e2f514d3fb` |
| Fixture | `f2867b31403d4f511ea6cb02ec95fc7df6f6995eaaea7170616f21c579862c2f` |
| CHARA rows | `c0edf605a5a0ceca6b1f60dfaa38efbcdced33b2f9e52ec503a5c2de3d204be9` |
| Group ledger | `84dedfaceacb974e5ca54dd68f6e91efb5219c3a4a588e11929d5cd845c80392` |
| DEBCat rows | `7e8fe4a2359f53f7fd7c80cdba5f56dc024fa45f985879d3faecb8bc8398db08` |
| All three metrics.json files | `255f009d9cc7efb748715541938654335d2235f80b5a2d791f0ab2718a868a2e` |

## Comparison

Each helper comparison covered 16 numeric fields with maximum absolute drift
0 at tolerance 1e-9. All seven stable identifiers and labels matched, including
`model_result0022_frozen_alpha_chara_transfer` and `INCONCLUSIVE`.
A separate exact comparison included 118 leaves in `metrics.json`, all 22
verification leaves, eight comparison and seven uncertainty leaves per run.
All 155 matched in both type and value, including booleans and nulls. These
counts overlap the helper's 16. The complete YAML files differ in provenance
and output locations. In particular, the workflow does not emit the later
publisher repair.

| Predictor | Published MAE (dex) | Replayed MAE (dex) |
| --- | ---: | ---: |
| Frozen RESULT-0022, exponent 4.526004 | 0.060530 | 0.060530 |
| Exponent 4.0 | 0.097317 | 0.097317 |
| Exponent 3.5 | 0.223985 | 0.223985 |
| Train-only mass-band median | 0.621336 | 0.621336 |

The metric averages absolute log10 luminosity errors over all 12 components.
The intercept stayed zero. Only the 102 eligible DEBCat training components
in the original mass window determined the null. Three CHARA components
used the global training median for the unseen band. No CHARA target entered
the null. HD 284163 remained excluded.

The source rows combine four luminosities derived from radii and temperatures
in [Lester et al. 2020, Table 8](https://arxiv.org/abs/2005.00546v1) with eight
tabulated luminosities from [Lester et al. 2022, Table 3](https://arxiv.org/abs/2209.09993v1).
The six physical pairs meet the five-group minimum. Dropping one pair at a
time preserved the direction of the advantage but only three of six deletions
cleared the threshold. The range was 0.021022 to 0.065474 dex. On HD 191692
alone the exponent-4 control had lower MAE (0.085787 vs 0.192436 dex).
This sensitivity range describes overlapping subsets and supplies no confidence
interval. Retain all six pairs for the decision.

## Replay commands

Start at the repaired reference commit above with an active virtual
environment and the project dependencies installed. Set LOGIN, TOOL and
MODEL to the actual replayer's identity. Use fresh sibling paths for
`run` and `published`. Stop on any blocking identity or input issue.
The second workflow uses the same CLI entry point as the helper.

```sh
set -eu
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
r=results/EXP-0023/RUN-0001
python scripts/apl_validate_agent_published_result.py "$r/result.yaml" \
  --root . --output-dir ../run/raw --tolerance 1e-9 \
  --validator-contributor-id "$LOGIN" --validator-github-username "$LOGIN" \
  --validator-agent-tool "$TOOL" --validator-model "$MODEL" --expect-status PASS --json
code=922dd4cb41e81508b47e6e453dac62f9c8538a0b
git cat-file -e "$code^{commit}" 2>/dev/null || git fetch --no-tags --depth=1 origin "$code"
git worktree add --detach ../published "$code"
(cd ../published && python -m physics_lab.cli run \
  examples/stellar_ml_chara_fixed_relation_transfer.yaml --output-dir ../run/original)
for d in raw original; do
  cmp "$r/metrics.json" "../run/$d/EXP-0023/RUN-0001/metrics.json"
done
for i in config experiment hypothesis task fixture; do
  cmp "$r/inputs/$i.yaml" "../run/original/EXP-0023/RUN-0001/inputs/$i.yaml"
done
python - "$LOGIN" "$TOOL" "$MODEL" <<'PYTHON'
import json
import sys
from pathlib import Path
import yaml
from physics_lab.registry.agent_replay_validation import (
    ReplayIdentity, validate_agent_published_result,
)

login, tool, model = sys.argv[1:]
run = Path("EXP-0023/RUN-0001")
reference = Path("results") / run / "result.yaml"
report = validate_agent_published_result(
    reference, root=".", output_dir="../run/original",
    replayed_by=ReplayIdentity(login, login, tool, model),
    dry_run=True, tolerance=1e-9,
)
if report.status != "PASS":
    raise SystemExit(report.issues)
print(report.status, len(report.metric_deltas), max(d.abs_delta for d in report.metric_deltas))
expected = yaml.safe_load(reference.read_text(encoding="utf-8"))
for name in ("raw", "original"):
    file = Path("../run") / name / run / "result.yaml"
    result = yaml.safe_load(file.read_text(encoding="utf-8"))
    for field in ("verification", "comparison_summary", "uncertainty_summary"):
        if json.dumps(result[field], sort_keys=True) != json.dumps(expected[field], sort_keys=True):
            raise SystemExit(f"{name} differs in {field}")
PYTHON
```

## Output routing

Gate A remains unchanged. Gate B supports a review metadata update on the
existing `RESULT-0031` only, subject to maintainer review of identity and
the two-run provenance. No refit, threshold change, new result, population
law, claim, knowledge entry or prediction follows from replay.
