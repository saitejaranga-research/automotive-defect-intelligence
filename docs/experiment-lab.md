# ADI interactive historical experiment lab

The public lab is a reproducibility workbench, not a vehicle safety advisory service. It runs the exact three frozen logistic pipelines from run #13 in the browser using verified scaler parameters, coefficients and intercepts. No retraining, AI responses, or uploaded raw complaint data. The additional tree-based models from the full historical experiment are available as archived aggregate comparisons, not executable frozen pipelines.

## Replay provenance

- Original frozen result: [run #13](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50136916543).
- A strict replay generation attempt [50325167228](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50325167228) correctly failed when NHTSA source ZIP digests changed.
- [Revised-source run 50325528808](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50325528808) succeeded on the 18 December 2026 snapshot. The model archive checksum is unchanged, but both source ZIP bytes differ from run #13. The reconstructed 2021–2025 population totals are identical (1,562,158 observations, 16,865 positive), which does not prove identical records.
- Deterministic reservoir sample, seed 20261218 plus cutoff month, 500 observations without replacement per month from each of the 60 historical monthly cohorts: 30,000 rows, 334 positive labels. Sampling is uniform within months, not weighted across months. Sample AP/AUC are exploratory and not the original full-cohort result.
- The public replay rows contain cutoff month, ten numeric features, and historical target only. No make/model identifiers, record IDs, complaint narratives, VINs or campaign IDs. Sample labels denote a recall report sharing the normalized cohort/component prefix within 180 days, not a confirmed defect.
- See the hash-verified [manifest](../portal/lab/manifest.json). The compressed file decompresses to the exact workflow-generated replay JSON.
- [Browser validation CI](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50326586125) passed. Browser scores were checked against the scikit-learn pipeline on sixty actual historical feature vectors (maximum absolute discrepancy 8.33e-17); average precision and ROC-AUC were checked on all 30,000 sampled rows. No model weights were refitted.

## How to use

1. Select historical cutoff year/month, one or all models, and a per-sample-month review budget. Run the replay. Read AP, ROC-AUC, selected rows, budget precision and row recall. The 500-row per-month sample is not the full population, and row recall is not campaign coverage.
2. Choose a ranked observation and inspect the fitted linear-model decomposition: each standardized input times its coefficient plus the intercept. Contributions describe the model, not causality.
3. Use hypothetical feature testing to inspect score sensitivity. Hypothetical values have no true outcome.
4. Download the blank feature CSV template or the 25 historical example rows (five matched and 20 unmatched, four negatives and one positive per historical year; intentionally enriched for interface testing, not representative model evaluation). For CSV testing, provide cutoff_month as YYYYMM (2021–2025), the ten required feature columns, and optionally a complete 0/1 target_180d column. No extra identifiers or text. Inputs are parsed and scored locally; the application does not upload or retain files. Do not enter personal or current vehicle information.
5. Export JSON experiment configuration/summary and a CSV containing all evaluated features, historical/user-supplied labels (if present) and model scores.

### Feature schema

| Column | Meaning |
|---|---|
| cutoff_month | Historical month-end, YYYYMM |
| count30 / count90 / count180 / count365 | Deduplicated complaint counts available in trailing windows, cumulative; count365 positive |
| growth | count30 − (count90 − count30)/2 |
| model_age | Cutoff year minus vehicle model year |
| prior_component_campaign_date_pairs | Known campaign/date pairs for the normalized component cohort by cutoff |
| prior_vehicle_campaign_date_pairs | Known campaign/date pairs for the vehicle cohort across components by cutoff |
| recent_component_campaign_date_pairs | Component campaign/date pairs available within trailing 365 days |
| recent_vehicle_campaign_date_pairs | Vehicle campaign/date pairs available within trailing 365 days |
| target_180d | Optional historical normalized-key matched recall label, 0 or 1 |

## Developer verification

```sh
mkdir -p /tmp/adi-lab-check
cp portal/lab/models.json /tmp/adi-lab-check/
gzip -dc portal/lab/replay.json.gz > /tmp/adi-lab-check/replay.json
node tests/test_lab_core.js /tmp/adi-lab-check
python -m http.server 8000 --directory portal
```

Open http://localhost:8000/lab.html in a modern browser supporting Web Crypto and DecompressionStream. On boot the site checks parameter, compressed replay and decompressed payload SHA-256 plus numerical parity. Results and uploaded features remain local to the browser. Nothing is an independent prospective performance finding, calibrated defect probability or official recall determination.

## Reviewer checks for the December 2026 analysis

1. Open **Check the study results**. At 500 monthly reviews, 60 months give 30,000 selections per ranking from 1,562,158 eligible rows. Combined and complaints + age select 2,789 and 1,729 matching rows and cover 332 and 436 of 1,312 eligible campaigns. Increasing the limit from 100 to 500 adds 233 and 339 unique campaigns. Download the comparison CSV for all three budgets. These differences are computed from archived aggregates. No row-level campaign assignments are reconstructed.
2. Return to **Historical replay** and choose **Run reference replay**. On the separate sample of 500 rows from each of 60 months, the 10-per-month setting selects 600 rows. Expect 42 combined hits, 32 for complaints + age and 42 for history. Average precision should round to 5.33%, 3.63% and 4.20%, respectively. Changing the review limit changes selection metrics, not pooled AP.
3. Inspect the monthly selections. The lab sorts within each month and uses input order for equal scores. It displays the 12 highest scores among selected rows across the requested months. The range counts how many matches could be selected across all months if only boundary ties were resolved differently. For complaints + age the reference range is 31–33. CSV rank and selection columns cover all inputs. Use Inputs CSV or the template for imports. Scores CSV includes extra columns for evaluation.
4. Switch to scenario testing and change the explanation model. No outcome statistics apply. In CSV mode, omit the entire target column for unlabeled inputs. A change to inputs or mode invalidates prior results. CSV contents are read only in the current browser.
5. In the data explorer, year and component filters update both charts. These are aggregate counts from the revised snapshot, not filters on the anonymous sample.

Model keys in archived files are unchanged. The combined model (graph_logistic) adds four history counts to the complaint windows, growth and model age in logistic. History alone uses only the four counts. The outcome date is when NHTSA received a matching Part 573 report. It does not establish a shared physical cause.

## End-to-end browser test

Serve the portal on 127.0.0.1 port 8212. With Playwright and Chromium installed, run `node tests/test_lab_browser.js`. The CI job uses the runner's Chrome. The test only uses local fixtures and intentionally checks the response to a corrupt parameter file.
