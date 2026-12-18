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
