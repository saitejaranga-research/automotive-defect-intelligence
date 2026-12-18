# Automotive Defect Intelligence (ADI)

Independent research by Sai Teja Ranga on temporal recall-related risk ranking with public US NHTSA archives. ADI evaluates an exact-key linkage approach and temporal graph-derived recall-history features against simpler baselines. [Reproduce the reviewer checks](docs/experiment-lab.md#reviewer-checks-for-the-december-2026-analysis) or [compare the archived campaign totals](https://adi.saitejaranga.com/lab.html#archive).

## Research status — 18 December 2026

Historical runs 1–13 are recorded: initial acquisition failed, corrected run 2 and runs 3–13 succeeded. Candidate and comparators were archived in [experiment 13](evidence/run-13/README.md). The 2021–2025 period was used repeatedly for model development; it is not a disjoint confirmatory test. A prospective cohort is planned to begin on 31 December 2026. No prospective results exist yet. The prospective capture workflow is disabled until the archive custodian is configured.

- [Historical aggregate data and model metrics](portal/evidence.json)
- [Candidate freeze protocol](docs/model-freeze.md)
- [Exact verified artifact](evidence/run-13/run13.zip)
- [Run 13 workflow and source logs](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50136916543)

## Research validation and release

- [Experiment history and actual ablation reports](portal/research/experiments.json)
- [Structural linkage audit protocol](docs/linkage-audit.md)
- [Prospective capture runbook](docs/prospective-runbook.md)
- [Manuscript readiness](docs/manuscript-readiness.md)
- [Retrospective methodology and verified claim register](docs/retrospective-method-review.md)
- [Final research handoff and adjudication workflow](docs/research-handoff.md)
- [Mac archive custodian setup](docs/custodian-mac-setup.md)
- [Release checklist](docs/release-checklist.md)

## Public research portal

The dependency-free frontend serves verified aggregate metrics and an identifier-free historical replay feature sample, without publishing complaint narratives, personal identifiers, raw records, or model-level current risk estimates. Run locally:

```sh
python -m http.server 8000 --directory portal
```

Then visit http://localhost:8000. Deployment: Render static site, publish directory `portal`, build command `python -m json.tool portal/evidence.json > /dev/null && node --check portal/app.js`.

## Interactive historical experiment lab

Open [the browser lab](https://adi.saitejaranga.com/lab.html). Three archived logistic pipelines execute locally from the verified parameter export; 30,000 historical sample rows from the 18 December 2026 revised source snapshot are available for replay. The source archive bytes differ from run #13, despite identical reconstructed population and positive totals. See [lab reproduction protocol](docs/experiment-lab.md). No external request is made for custom data or scenario scoring.

## Interpretation

The target is an observation whose normalised make/model/year/component key matches a recall reported in the following 180 days. Observations are not individual vehicles; matches are not confirmed defects. Archive revisions, reporting bias, imperfect linkage, and lack of independent review are material limitations. ADI is not affiliated with NHTSA and is not a safety advisory system. For official recall lookup, use https://www.nhtsa.gov/recalls.
