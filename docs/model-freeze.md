# ADI candidate freeze — 2026-12-17

Exploratory runs 1–12 are not independent confirmatory evidence. Freeze graph_logistic from scripts/campaign_metrics.py (commit 3358f54c7c6f33a53703850ee484bc92378afa43), original ranking, six complaint and four recall-history features, training through 2018 with existing embargo. Comparators: logistic and history_only. Primary AP; secondary ROC-AUC, precision at 100/500/1000 monthly alerts, unique campaign coverage and median earliest lead time. Historical test AP 0.06147856268601199, AUC 0.8293298833011362. History-only validation AP exceeds graph validation AP; conventional logistic has higher campaign coverage at 500/1000. Diversification rejected for leading candidate. No claim of universal superiority.

Prospective cohort: first month-end after this freeze, 2026-12-31, then monthly through 2027-12-31. Acquire and preserve dated source snapshots and hashes, score using frozen training data/model and only information available at scoring time; retain signed or immutable predictions before outcome collection. Evaluate only after 180-day follow-up and archive completeness checks. No tuning on prospective outcomes. Independent linkage review required; no personal identifiers or narratives in public artifacts. Historical archive revisions, campaign duplication and reporting bias remain limitations. Exact model serialization and snapshot retention must be implemented before prospective scoring.

## Implementation update

Experiment #13 archived exact serialized models; see evidence/run-13. The prospective capture implementation is in scripts/prospective.py and .github/workflows/prospective-capture.yml. The activation and custody prerequisites in docs/prospective-runbook.md remain mandatory.
