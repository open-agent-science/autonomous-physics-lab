# TASK-1081 · Sources for a future f_K/f_pi comparison

**Verdict — `PARTIAL_SOURCE_HOLD`** · Metadata review, 2026-12-27

One of eleven publications identifies an eligible source for the specific
charged observable below. Four need clarification, three lack an established
reuse route and three give an incompatible primary convention. This does
not activate numeric work. No estimate, uncertainty magnitude, covariance
entry, evaluated average or scientific comparison is part of this review.

## Scope and decision rule

[TASK-1055](fk-fpi-source-dependency-pilot.md) selected the publications.
Its observable contract allows several conventions. This review proposes a
narrower candidate for maintainer review, the dimensionless charged
`f_K+/f_pi+` in QCD including strong isospin breaking, with electromagnetic
decay corrections kept separate. The motivation is to avoid importing a
common FLAG conversion into independent-looking rows. A paper may supply
its own explicit charged result, including a documented author correction.
The executor may never create the conversion. Keep the two sea-flavor
sectors separate. A future isoQCD study would need its own decision.

Read the [ledger](../../../data/lattice_qcd/fk_fpi_value_admissibility.yaml)
with the [manifest](../../../data/lattice_qcd/fk_fpi_source_manifest.yaml).
Each paper retains its exact preprint identity, PDF checksum, citation,
locator, flavor, current normalization, scale, matching information, error
labels, covariance scope and reuse assessment. Page numbers count PDF pages
from one. The additional edition fields refer only to the paired published
copy. Locator alignment checks identity and role, without comparing numbers.

Apply these rules in order. Each source receives one primary status, and
the other holds remain visible in its record.

1. Use `SEMANTICS_INCOMPATIBLE` for an established iso-only source under
   the proposed charged target. This describes eligibility for this use.
2. Use `VALUE_SOURCE_AMBIGUOUS` if the target variant, normalization,
   matching, total uncertainty or applicable tails need interpretation.
3. Use `RIGHTS_BLOCKED` if those tests pass but the exact copy lacks a
   confirmed project reuse basis. This can be revisited with evidence.
4. Use `VALUE_SOURCE_ADMISSIBLE` for a precisely identified author-reported
   charged estimate with interpretable total, documented conventions and a
   verified edition-specific reuse basis. Dependence is a separate gate.

## Primary-paper decisions

| Publication | Preprint anchor | Status | Decisive observation |
| --- | --- | --- | --- |
| FNAL/MILC 17 | [Eq. (7.28)](https://arxiv.org/pdf/1712.09262v4#page=40) | VALUE_SOURCE_AMBIGUOUS | Keep the asymmetric systematic and the conditional EM scheme term separate. The heavy-meson covariance appendix cannot settle this ratio. |
| HPQCD 13A | [Eq. (18)](https://arxiv.org/pdf/1303.1670v2#page=7) | RIGHTS_BLOCKED | Final w0 fit and Table V total identified. Reuse of this copy remains unresolved. |
| ETM 14E | [Eq. (24)](https://arxiv.org/pdf/1411.7908v2#page=11) | RIGHTS_BLOCKED | Pion input is both denominator and scale input. No cleared reuse basis for this version. |
| CalLat 20 | [Eq. (1.4)](https://arxiv.org/pdf/2005.04795v3#page=2) | VALUE_SOURCE_ADMISSIBLE | Use the [journal Eq. (1.4)](https://journals.aps.org/prd/pdf/10.1103/PhysRevD.102.034507#page=2) combined line only. The first component already incorporates the symmetric budget. |
| ETM 21 | [Eq. (78)](https://arxiv.org/pdf/2104.06747v3#page=28) and [Eq. (11)](https://arxiv.org/pdf/2104.06747v3#page=5) | VALUE_SOURCE_AMBIGUOUS | The preferred lattice budget is for isoQCD. The charged GRS variant depends on an external correction whose uncertainty mapping must be justified. |
| RBC/UKQCD 14B | [Eq. (71)](https://arxiv.org/pdf/1411.7017v2#page=67) | SEMANTICS_INCOMPATIBLE | ChPTFV fit in the isospin limit. Retain its statistical-only label. |
| HPQCD/UKQCD 07 | [p. 3, Fig. 2 discussion, inline ratio](https://arxiv.org/pdf/0706.1726v2#page=3) | SEMANTICS_INCOMPATIBLE | Follow the frozen isosymmetric assignment and TASK-1080 conversion lineage. Mass tuning alone cannot establish a charged determination. |
| MILC 10 | [Sec. 3, first display](https://arxiv.org/pdf/1012.0868v1#page=6) | VALUE_SOURCE_AMBIGUOUS | Sec. 2 uses the pion input for the reported scale after an initial r1 check. Hold charged interpretation, asymmetric systematic and terms. |
| BMW 10 | [Eq. (12), first ratio](https://arxiv.org/pdf/1001.4692v1#page=10) | SEMANTICS_INCOMPATIBLE | Symmetric physical point. Exclude the inverse and chiral-limit variants. The current lineage also remains unresolved in TASK-1080. |
| BMW 16 | [Eq. (19)](https://arxiv.org/pdf/1601.05998v2#page=15) | RIGHTS_BLOCKED | Preferred charged application of Eq. (16). Keep the external strong correction attached. Eq. (20) is an alternative. |
| QCDSF/UKQCD 16 | [Eq. (20)](https://arxiv.org/pdf/1612.04798v1#page=10) and [display after Eq. (23)](https://arxiv.org/pdf/1612.04798v1#page=11) | VALUE_SOURCE_AMBIGUOUS | Eq. (23) is the shift. The following charged ratio retains separate errors without an approved total prescription. |

The primary text refines two terse manifest descriptions. CalLat uses a
domain-wall Ward identity with residual masses in Eq. (2.1). The MILC
proceedings switch to the pion input on p. 5 after the initial r1 scale
check. Neither clarification changes the historical dependency graph.

## Version priority and reuse

- Freeze the manifest version, including its suffix. Use the journal edition
  only where the ledger explicitly pairs the same paper, variant and
  locator with that edition and records its checksum. For CalLat the
  designated copy is Miller et al., *Physical Review D* **102**, 034507,
  [DOI](https://doi.org/10.1103/PhysRevD.102.034507). Inspect the
  [first page](https://journals.aps.org/prd/pdf/10.1103/PhysRevD.102.034507#page=1)
  for attribution. A new revision, changed checksum, erratum or conflicting
  edition requires a recorded reconciliation before any use.
- Cross-check the version-of-record licence in
  `https://api.crossref.org/works/{doi}` against the named copy. Four
  journal copies bear [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
  and RBC/UKQCD bears [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
  Maintain author, title, source, DOI, licence link, notices and an indication
  of changes. Verify each ancillary item separately. Text-mining terms do
  not settle redistribution.
- An [arXiv distribution grant](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)
  or [historical notice](https://arxiv.org/licenses/assumed-1991-2003/)
  alone does not establish approval for project redistribution. Five
  records name the APS default licence. For those copies, require an
  approved facts-only basis or other documented permission before intake.
  No general copyright judgment is implied.
- The [MILC proceedings](https://pos.sissa.it/105/074/pdf) first page
  specifies attribution, noncommercial and share-alike terms without a
  version. The Crossref record lists the speaker. Keep the full paper
  attribution and check the exact reuse terms. Do not infer clearance
  from the absence of a Crossref licence.
- This ledger is original source metadata under the
  [registry policy](../../../data/DATA_LICENSES.yaml). It contains no
  third-party dataset or paper bytes. Revisit registration for any later
  dataset.

## Future row contract and hard stops

This is a field specification only. No row is instantiated.

| Group | Required fields and constraints |
| --- | --- |
| Identity | Publication ID linked to the manifest, DOI, version and edition, file digest, retrieval date, exact result and error locators, author-selected variant, citation and reuse evidence. At most one result per publication. |
| Observable | Ordered numerator and denominator, dimensionless unit, sea and valence content, charged or isoQCD flag, strong correction source, QED matching and prescription, normalization, scale route and inputs. Hold any unresolved or incompatible convention. |
| Uncertainty | Source estimate, author-reported total and interval convention, separate signed tails where applicable, named components, nesting and conditional terms. Missing total composition, unknown interval semantics or an asymmetric interval without an approved method stops intake. Never symmetrize, infer zero, recombine nested budgets or invent a total. |
| Dependence | Link the frozen graph node, configuration, scale, normalization and shared-systematic IDs, correction provenance, covariance scope and supporting locator. Keep unknown links potentially shared. Hold joint use until a maintainer approves the applicable treatment. |
| Governance | Record reviewer, authorization, permitted use and campaign decision. Require all gates before extraction. No FLAG average, inverse, alternative fit, earlier version or update can enter as a second observation. |

The [four-flavor](fk-fpi-nf2p1p1-dependency-edge-resolution.md) and
[three-flavor](fk-fpi-nf2p1-edge-resolution.md) reviews and the
[dependency graph](../../../data/lattice_qcd/fk_fpi_dependency_graph.yaml)
remain controlling. No reusable cross-publication covariance was established
at these locators. CalLat Table II describes internal bootstrap material.
No supplementary sample was read. No split, weighting, independence or
scientific inference follows from these source checks.

## Output routing

- Task verdict — `PARTIAL_SOURCE_HOLD`
- Canonical destination — this note and the metadata ledger
- Review tier — none for result promotion, maintainer closeout required
- Gate A and Gate B — not attempted
- Claim and knowledge impact — none
- Publication blocker — unresolved source, convention and dependency gates.
  [TASK-1101](../../../tasks/TASK-1101-adjudicate-lattice-fk-fpi-campaign-activation.yaml)
  retains the activation decision. This review provides no evidence for
  agreement, tension, precision or a Lattice-QCD anomaly.
