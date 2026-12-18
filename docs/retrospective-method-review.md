# ADI retrospective methodology and claim review

**Review date:** 18 December 2026  
**Scope:** Technical, AI-assisted verification of repository source code, workflow evidence, archive integrity and numerical claims. This is not an independent expert review, faculty approval, completed structural linkage audit or evidence of individual authorship. Human author review and responsibility remain necessary.

## Evidence checked

- [Run #13](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50136916543) and [archived evidence](../portal/evidence.json): SHA-256 of the original run13.zip, the three serialized model entries and the equivalence of the freeze report to the portal evidence were verified.
- [Run register](../portal/research/experiments.json): initial acquisition failure retained; runs #2–13 succeeded. Twelve historically evaluated ranking variants were documented.
- [Frozen model protocol](model-freeze.md), [freeze implementation](../scripts/freeze.py), [original archive manifest](../portal/evidence.json), [structural audit manifest](../portal/research/audit_manifest.json).
- [Replay generation run](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50325528808) and [browser CI](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50327075322): original model checksum unchanged, revised NHTSA source ZIPs explicitly recorded, all sample checksums verified. Browser scores and AP/ROC-AUC match the Python reference.

## Study design to report

The intended study is exploratory retrospective recall-related signal ranking. It is not an individual vehicle defect diagnosis, a calibrated probability of harm, or an independent prospective forecast. Data source: U.S. National Highway Traffic Safety Administration complaint and recall flat files; investigation records were profiled, not incorporated into the frozen model. Original sources acquired 17 December 2026 (see machine-readable manifest for exact URLs, timestamps and SHA-256).

The unit is an eligible monthly normalized make/model/model-year/component-prefix cohort with at least one complaint available during the prior 365 days. Repeated monthly observations are not independent vehicles, unique complaints or independent events. The target is a recall report with the same normalized key during the subsequent 180 days. This is a structural proxy; it does not establish causality or confirm individual defect linkage.

Input counts use the later of complaint receipt and addition dates, deduplicate complaint identifiers within keys, and exclude RC/RP source codes. Historical recall features use the later of recall report and record creation dates, counting unique availability-date/campaign pairs by component cohort and vehicle cohort. Complaint features: 30-, 90-, 180-, and 365-day counts, growth, model age. Four additional historical recall-count features: component and vehicle totals plus recent component and vehicle counts. The labels use recall report dates. Retrospective revisability and recorded-date completeness cannot be fully eliminated by temporal filtering.

Training cutoffs 2010–2018; validation cutoffs 2019–2020; historical evaluation cutoffs 2021–2025. Training and validation observations whose 180-day label windows cross their following boundary are excluded. This chronological embargo reduces boundary leakage, but the archive is an as-downloaded retrospective snapshot, entities recur across splits, and later historical evaluation results were repeatedly inspected during development. Therefore call the test period historical exploratory evaluation, not an untouched confirmatory test set.

StandardScaler with fitted logistic regression (training-only fit) provides the candidate and two comparators. "Graph logistic" uses graph-derived relational recall-history counts as features; **not a graph neural network**, autonomous system, causal model, or newly trained LLM. Original run #13 additionally includes three other conventional baselines; earlier runs test further feature/algorithm variants. Use archived run-specific results, not one pooled benchmark across changing feature universes.

## Verified manuscript claim register

| Claim / measure | Exact evidence or approved interpretation |
|---|---|
| Raw archive records | 2,279,095 complaint rows; 249,836 recall rows; 154,518 investigation rows; 2,683,449 total across the profiled archives. Not distinct defects or vehicles. |
| Eligible monthly observations | Training 2,561,645 (24,470 positive), validation 512,253 (4,746 positive), historical test 1,562,158 (16,865 positive), total 4,636,056 (46,081 positive). |
| Historical test prevalence | 16,865 / 1,562,158 = 1.0796%. |
| Historical AP and ROC-AUC | Graph logistic 6.147856% / 0.829330; complaint logistic 3.503501% / 0.770924; history-only logistic 5.134402% / 0.747461. Use percentages for AP, decimals for AUC. |
| AP improvement | Graph versus complaint logistic +2.644355 percentage points (75.48% relative); graph versus history-only +1.013454 points (19.74% relative). AP is not accuracy. |
| Validation counter-result | History-only AP 6.911993%, slightly higher than graph logistic 6.817781%; report this alongside historical ranking. Candidate selected after exploratory model comparison. |
| At 500 alerts/month | 30,000 selected across the historical test; graph logistic 2,789 positive observations (9.2967% precision), 332/1,312 eligible unique campaigns (25.30% coverage). Complaint logistic 1,729 (5.7633% precision), 436/1,312 campaigns (33.23%). |
| At 1,000 alerts/month | Graph 4,875/60,000 (8.1250% precision), 556/1,312 campaigns (42.38%); complaint logistic 3,000/60,000 (5.0000%), 643/1,312 campaigns (49.01%). Different objectives produce trade-offs. |
| First-observed recall subset | Graph AP 2.385893% among 1,286,620 observations (7,782 positive); substantially lower than overall AP. Do not equate recurring campaign ranking with discovery of previously unknown defects. |
| Median earliest lead time | At 500 monthly review budget, graph logistic 160 days among matched campaigns it detects; not the mean or an across-all-campaign early detection rate. |
| Bootstrap uncertainty | 200 paired cluster resamples, 11,541 make/model/year clusters. Conditional on fitted model predictions: AP difference versus complaint logistic 95% interval 2.039–3.244 points; versus history-only 0.885–1.115 points. Not independent confirmatory statistical inference across model selection or refitting. |
| Interactive sample replay | 30,000 historical sample observations, 334 positive, 500 per month for 60 months. Revised 18 December snapshot, same original frozen models, 6.15% original full-cohort AP vs 5.33% replay AP (distinct experiments). Replay model AP/AUC: graph 5.326840% / 0.826541; complaint 3.633568% / 0.776771; history-only 4.196273% / 0.736978. Not a new independent prospective cohort. |
| Independent audit | 300-pair balanced structural metadata packet generated; judgments and agreement outcomes remain pending. No claim of completed peer or faculty validation. |
| Prospective validation | Infrastructure tested on fixtures, capture not activated, no prospective measurements or demonstrated reduction in recalls, harm, injuries, workload or cost. |

## Limitations and reporting controls

1. Rare positive label, reporting bias, historical revisions, exact-prefix mislinkage, correlated/repeated observations, recurring recalls, model selection after historical test inspection, and conditional bootstrap should all appear in limitations.
2. Raw historical source archives were not publicly redistributed; source checksums were recorded and the frozen weights preserved. A later source snapshot has different bytes despite identical reconstructed monthly observation and positive totals, so exact raw-data reproducibility cannot be guaranteed without preserving the original source archives.
3. Investigation archive row counts are descriptive source profiling only. Do not report them as independent predictive datasets or features.
4. Publish neither raw complaint narratives nor vehicle identities, individual IDs, reviewer forms, prospective private scores or credentials. Use aggregate statistics and the de-identified historical replay.
5. An ethics determination, funding statement, competing-interest declaration, substantive human contributors and accurate AI assistance disclosure must be confirmed by the human author(s), not inferred. AI-assisted technical checks do not substitute for scientific responsibility.
6. Do not claim novelty as a world-first, invent real-world adoption, assert causal or safety benefits, or claim professor/co-author consent without evidence. Literature review must locate and fairly compare relevant prior work.
7. The retrospective manuscript may be drafted now. Prospective outcomes, signed independent audit and DOI release may follow separately; publication readiness requires real author review and journal-specific policies. This document verifies repository evidence and claims, not independent external scientific review.

## Authorship and disclosure to confirm privately

- Sai must confirm his actual substantive contributions (e.g., research question, design decisions, investigation, interpretation, manuscript revision and responsibility) and whether any other person meets the journal's authorship standards. Do not allocate unverified roles or add a professor solely for prestige.
- AI assistance has included software implementation, documentation, technical analysis, validation checks and support for writing. Disclose the actual scope using the target journal's policy; do not describe this assistance as grammar checking only if that is inaccurate. No AI tool is an author.
- Sai must personally review and approve the final manuscript and confirm the facts, disclosures and contribution statement. The coordinator may facilitate review, but may not attest on a person's behalf.
