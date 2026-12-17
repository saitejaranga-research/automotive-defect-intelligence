# ADI validation gates

Run 3 verified 1,369,209 eligible complaint-key-date observations, 78,917 recall keys and 13,724 distinct campaigns. These are linkage feasibility counts, not verified defect matches.

Before confirmatory evaluation: independently audit stratified matched and unmatched records using official source evidence; record reviewer agreement and confidence intervals. Freeze normalization and component taxonomy using training-era records. Document retrospective revisions, incomplete follow-up, repeated campaigns and complaint reporting bias. Keep raw narratives and identifiers out of public artifacts.

Primary metric: average precision; secondary ROC AUC, monthly precision at fixed alert budget, campaign coverage and lead time. Compare against prevalence, frequency and strong tabular baselines. Report paired cluster-bootstrap uncertainty, ablations, manufacturer holdout and sensitivity to component mapping. Treat already-inspected test periods as exploratory; reserve a genuinely untouched prospective cohort for confirmation. No superiority claim without supporting evidence; negative findings are publishable.

Deployment gate: show verified aggregate results only, with dataset provenance, run ID, model version and limitations. No consumer safety recommendations or claims of confirmed defects based on scores.
