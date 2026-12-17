# Automotive Defect Intelligence (ADI)

Independent research by Sai Teja Ranga on temporal recall-related risk ranking with public US NHTSA archives. ADI evaluates an exact-key linkage approach and temporal graph-derived recall-history features against simpler baselines.

## Research status — 17 December 2026

Exploratory historical experiments 1–13 are complete. Candidate and comparators were archived in [experiment 13](evidence/run-13/README.md). The 2021–2025 period was used repeatedly for model development; it is not a disjoint confirmatory test. A prospective cohort is planned to begin on 31 December 2026. No prospective results exist yet.

- [Historical aggregate data and model metrics](portal/evidence.json)
- [Candidate freeze protocol](docs/model-freeze.md)
- [Exact verified artifact](evidence/run-13/run13.zip)
- [Run 13 workflow and source logs](https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50136916543)

## Public research portal

The dependency-free frontend serves verified aggregate metrics only, without publishing complaint narratives, personal identifiers, raw records, or model-level current risk estimates. Run locally:

```sh
python -m http.server 8000 --directory portal
```

Then visit http://localhost:8000. Deployment: Render static site, publish directory `portal`, build command `python -m json.tool portal/evidence.json > /dev/null && node --check portal/app.js`.

## Interpretation

The target is an observation whose normalised make/model/year/component key matches a recall reported in the following 180 days. Observations are not individual vehicles; matches are not confirmed defects. Archive revisions, reporting bias, imperfect linkage, and lack of independent review are material limitations. ADI is not affiliated with NHTSA and is not a safety advisory system. For official recall lookup, use https://www.nhtsa.gov/recalls.
