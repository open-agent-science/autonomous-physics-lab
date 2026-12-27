# TASK-1099 | DEBCat whole-system exclusion universe

**Verdict — `EXCLUSION_UNIVERSE_FROZEN`** for the committed DEBCat side of
`RESULT-0022`. The [manifest](../../../data/textbook_formula_audit/stellar_ml/debcat_exclusion_universe.json)
covers every source row. It prevents known training-source leakage when the
rules below are applied. It establishes no future Gaia system's independence,
eligibility, representativeness or support for the frozen relation.

| Check | Observed | Required |
| --- | ---: | --- |
| Distinct component row IDs retained | 748 / 748 | Every ID exactly once |
| Complete C1/C2 occurrence pairs | 374 | Both links per occurrence |
| System keys vs. second roster | 373 / 373 | Equal sets and per-key counts |
| Quarantined source keys | 1 | All occurrences of any repeated key |
| Normalized keys including two paper aliases | 375 | Zero collisions across system keys |

## Why this covers the result

At `60f47e5ff7dae4035a8431448601fd60087b2062` the
[result record](../../../results/EXP-0015/RUN-0001/result.yaml) hashes exactly
four inputs. The configuration, experiment, hypothesis and task copies verify.
The experiment names `data/textbook_formula_audit/stellar_ml/debcat_component_rows.yaml`.
The [workflow](../../../physics_lab/workflows/stellar_ml_debcat_baseline.py)
calls `compute_result_metrics`. Its [engine](../../../physics_lab/engines/stellar_ml_debcat_baseline_result.py)
reads that repository file before any selection. Membership here is the **union
of the entire source**, including unused rows. This covers fitting, model and
control selection, thresholds, validation, holdout interpretation and reporting
without inferring which rows actually influenced each decision.

The [auxiliary dataset record](../../../results/EXP-0015/RUN-0001/inputs/dataset.yaml)
is outside those four hashes. Its older row digest is real. These checks
distinguish the recorded Git references from the commits shipping the scripts.

| Stage | Git reference | Rows |
| --- | --- | --- |
| Original recorded base | `0e23e2b6e5740f189e9957789ba1408a4b3da596` | Earlier |
| [Original package](https://github.com/open-agent-science/autonomous-physics-lab/pull/1121), `scripts/replay_stellar_ml_result.py` | `e05a3d6c00d28698efe8761c197b56407a17978c` | Earlier |
| Base before the [scope correction](https://github.com/open-agent-science/autonomous-physics-lab/pull/1144) | `d965cd027c1fc79fcda17d3570694b3994efe989` | Earlier |
| Repackaged result's recorded base | `7d439382643fbe45729d254431184f5a86cdfe1b` | Current |
| [Workflow package](https://github.com/open-agent-science/autonomous-physics-lab/pull/1149) and the audit checkout | `9803718ac5582cc03a00a3a51d9b37c148381846` and `60f47e5f` | Current |

The old loader and the new engine point to the same path. The configuration
and task hashes changed across packaging. Each package verifies against its
own four inputs. The experiment and hypothesis hashes agree across packages.
The earlier and current files differ only above the row list, consistent with
[TASK-0779](../stellar-ml-debcat-scope-flag-reconciliation.md). All six Git
trees have byte-identical list payloads and the same system roster.

| SHA-256 scope | Hex digest |
| --- | --- |
| Earlier file | `9bc2cc7946ec0d0789a1a3bc1572f30c49e4b7a2ad7ffa07bf93bf2ab521bcaa` |
| Current file | `7e8fe4a2359f53f7fd7c80cdba5f56dc024fa45f985879d3faecb8bc8398db08` |
| Bytes after the LF-delimited `rows:` line | `cd61042e36b9ea5c704a0ae49240a863e406888e1f6b6a3b57e60bf9edb244e7` |
| Roster file | `6972737b237e221b42d44b60a817f244f3c79b0ac01c448e1504d8d91457a5ee` |
| Frozen manifest | `07117de9f5b5245e03ddd1236688dfed683895728b395ceaf03ceaf1c2fa6c91` |

## Identity rules

1. Project only `row_id`, `system_id` and `component` from the pinned rows.
   Reconcile against `system_id` and `n_components_total` in the roster. Each
   record links to both files via `evidence` and the top-level source hashes.
   The row IDs and system key are locators. No value, subset or outcome field
   participates. The generator hashes opaque source bytes and never loads the
   measurement records as YAML.
2. Sort system IDs by ASCII, then occurrences by suffix and members by C1/C2.
   The interleaved `Gaia_DR3_4658237043035232256` entries have two occurrence
   suffixes. Link C1 and C2 **within each suffix**. Keep both pairs under one
   `AMBIGUOUS_IDENTITY` key and withhold all four rows. The counts describe
   catalogue records. They give no count of independently resolved binaries.
   All existing DR3-shaped names remain opaque DEBCat strings.
3. Trim ASCII whitespace, uppercase, strip one matching outer quote pair and
   trim again. Strip a leading `V*` followed by whitespace or underscores.
   Remove ASCII whitespace and underscores. Preserve signs, hyphens, dots
   and leading zeros. Sort aliases lexically. Unsupported characters stop
   matching. These rules apply equally to linked row IDs. All 1,123 keys
   in the combined alias and component namespace are distinct.
4. Two [paper identifications](../stellar-chara-paper-level-source-pin-dedupe-preflight.md)
   close known name gaps. `HD 224355` maps to `V1022_Cas`
   ([paper I](https://doi.org/10.3847/1538-3881/ab064d)) and `HD 185912` to
   `V1143_Cyg` ([paper II](https://doi.org/10.3847/1538-3881/ab449d)).
   No external resolver or table was queried. The alias list is incomplete by
   design. The source supplies no coordinate and reference-epoch pair here.
   Both fields are null. Never decode a position from a name.
5. Evaluate all component identifiers together. Any exact alias or linked
   component hit, or a documented probable link to one known DEBCat key,
   excludes the whole system. Unknown proposed keys block resolution.
   Conflicting evidence, multiple keys, a quarantined key, coordinate-only
   evidence or inadequate epoch information take precedence and withhold the
   entire system as `AMBIGUOUS_IDENTITY`. A miss remains
   `UNRESOLVED_NO_CLEARANCE`. `SINGLE_SOURCE_KEY` describes only this roster.
   No branch of the decision function grants eligibility.

## Reproduction and rights

Run in a checkout containing this proposal. The default verifier regenerates
canonical ASCII JSON with LF endings in memory, validates the
[closed schema](../../../data/textbook_formula_audit/stellar_ml/debcat_exclusion_universe.schema.json)
and compares all bytes. The test independently pins the digest. Use `--write`
only for deliberate regeneration. The optional historical check requires the
older Git object locally.

```bash
python3 scripts/freeze_debcat_exclusion.py
python3 -m pytest -n0 tests/test_stellar_ml_debcat_exclusion.py tests/test_data_redistribution_declarations.py
git show d965cd027c1fc79fcda17d3570694b3994efe989:data/textbook_formula_audit/stellar_ml/debcat_component_rows.yaml > ../debcat-before-0779.yaml
python3 scripts/freeze_debcat_exclusion.py --historical-rows ../debcat-before-0779.yaml
```

Southworth, J. (2015), ASP Conference Series 496, 164,
[DEBCat](https://astro.keele.ac.uk/jkt/debcat/). This identity projection
groups and normalizes the committed rows under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See [permission and publication history](../stellar-ml-debcat-full-dataset-publication.md).
The original `debs.dat` snapshot was retrieved on 2026-06-16. Its recorded
SHA-256 is `326902535b4da2fd94f227806ff339247d6df224ef8faea8857703e553b464da`.
This check used the committed derivatives only. The two cited name
equivalences come from TASK-0939. No article tables, raw catalogue bytes or
SIMBAD ledger entries are republished.

## Output routing and limits

- Canonical outputs are this planning review, the exclusion JSON and schema,
  [generator](../../../scripts/freeze_debcat_exclusion.py) and
  [tests](../../../tests/test_stellar_ml_debcat_exclusion.py).
- Review tier `none`. Gates A and B do not apply. No new result, prediction,
  claim, knowledge change or scientific endorsement. No Gaia query, Gaia ID
  assignment, future target list or outcome crossmatch.
- A later value-blind crossmatch must recheck the digest, resolve incomplete
  names and record coordinate and epoch evidence before any eligibility
  decision. [TASK-1098](gaia-dr4-component-luminosity-gate-2026-07-24.md)
  remains a separate blocking condition. This freeze authorizes no reveal.
- The prescribed legacy regression suites load the historical benchmark
  separately. Their numerical outputs are outside the identity audit.
  Prior DEBCat work precludes a claim of first exposure or an independent
  scientific replay here.
