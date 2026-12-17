# ADI research protocol v0.1

Research question: Can historical complaint signals predict subsequent NHTSA safety recall campaigns, and does cross-manufacturer learning improve performance?

Unit: make/model/model-year/component/month, subject to matching feasibility. Outcome: matching recall report date within 180 days. Absence of recall is not proof of safety. Use complaint receipt date for availability; document retrospective revisions. Exclude incomplete follow-up.

Proposed split: 2010–2018 training, 2019–2020 validation, 2021–2025 test, with horizon embargo. Freeze matching rules and thresholds before testing. Compare complaint counts, logistic regression, boosted trees, text features and cross-manufacturer transfer. Report average precision, precision at budget, campaign recall, lead time and clustered uncertainty. Report negative findings.

Phase 1: verify archive integrity, schemas, date coverage, missingness, duplicates and manually audited linkage. No results yet. Source: https://www.nhtsa.gov/nhtsa-datasets-and-apis
