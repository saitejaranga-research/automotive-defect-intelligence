# Independent structural linkage audit

## Scope and sampling
The audited object is a historical cohort-level candidate pair. It is not a confirmation of an individual defect or whether the complaint caused a recall. This audit deliberately tests the structural validity of the normalized keys and component-prefix matching rule; it cannot establish narrative or mechanism-level linkage. A later authorized reviewer may perform a separate detailed document audit under an approved data-handling protocol.

Use the actual NHTSA archive checksums in the generated sample manifest. If they differ from run #13, report the review as a later archive snapshot, not exact validation of the original training archive. From 2021–2025, use 30 distinct exact-prefix metadata pairs and 30 same-vehicle, different-prefix near misses for each year, n=300. Candidates have recall-report dates within 180 days after complaint availability. The packet records months and gap bands, not complaint IDs, narratives, VIN, operator, or personal information. The sample is balanced by design; do not generalize its proportions to all complaints.

## Instructions to two independent reviewers
1. Sai must nominate two qualified reviewers, explain the limited objective, and obtain their agreement. They must independently work on separate copies of reviewer_template.csv. Supply review_packet.csv and these instructions; do not show sampling_key.csv or the other reviewer's labels.
2. For each sample compare the exact normalized vehicle identity (the shared make/model/year) and the two full component descriptions. Assess whether the component relationship is structurally plausible, regardless of algorithmic prefix equality.
3. Enter match, not_match, or uncertain; write a brief technical justification. Use uncertain if the available metadata cannot resolve the component relation. Never infer defect causality or a regulatory finding.
4. Return completed forms privately. A coordinator checks unique IDs, computes agreement and Cohen's kappa using scripts/audit_agreement.py, and records the per-stratum estimates. Do not conceal uncertain or discrepant judgments.
5. Generate the exact third-reviewer packet with scripts/finalize_audit.py as described in [research handoff](research-handoff.md). Adjudicate disagreements and agreed uncertainty with the independent third reviewer; report pre-adjudication agreement, adjudication decisions, and limitations. Neither the generated sampling key nor the model prediction is ground truth.
6. Retain signed dated reviewer attestations, forms, sample manifest, and aggregate results. Publish aggregate summary only after reviewers consent and authors confirm accuracy.

Command:
```sh
python scripts/audit_agreement.py sampling_key.csv reviewer_a.csv reviewer_b.csv --out audit_summary.json
```

No actual reviews have yet been completed. Agreement metrics from software tests are synthetic fixture checks, not study results. A balanced metadata audit measures structural plausibility within the two specified strata and cannot estimate population false-negative rates or causal linkage.
