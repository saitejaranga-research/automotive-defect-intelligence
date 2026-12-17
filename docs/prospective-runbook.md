# Prospective validation runbook

## Protocol
Frozen exact run #13 model archive, SHA-256 94386b603f021e000fc16a6c57b885d30a8330436f22a11a293fd93a6b138569. Use Python 3.11, NumPy 2.2.6 and scikit-learn 1.6.1, matching the frozen run. Graph logistic is primary; complaint logistic and history-only logistic are comparators. No retraining or tuning. Each month-end 2026-12-31 through 2027-12-31 is attempted on the first UTC day after cutoff. The workflow rejects delayed captures; missed months are recorded as missed, never backfilled as prospective. Archive hashes explicitly distinguish source versions. Features mirror freeze.py; only dates available through cutoff are used. Stable sort uses input order to break ties.

## Custody prerequisite (Sai must perform once)
See [Mac custodian setup and offline archive verification](custodian-mac-setup.md).
The GitHub repository is public. Do not put plaintext predictions or raw data in artifacts or commits. The workflow is intentionally disabled by default. A custodian must create a GPG encryption-capable key on a trusted machine, retain and back up its private key securely, and test decryption. Store ONLY the ASCII-armored public key as repository variable ADI_ARCHIVE_PUBLIC_KEY, and its uppercase primary fingerprint as ADI_ARCHIVE_FINGERPRINT. Never paste the private key anywhere online. The workflow checks the fingerprint. Confirm GitHub Actions permissions allow the repository-scoped workflow to record a timestamped commitment, and confirm artifact-storage usage before enabling. Set ADI_ENABLE_CAPTURE to true only when custody and storage are ready. A typical encrypted archive is about 400 MB; exact size can vary. The workflow retains it for seven days to limit storage.

After each run, promptly download the encrypted artifact and verify the checksum in evidence/prospective/YYYY-MM-DD.json. Decrypt locally and securely retain the bundle and source snapshots in access-controlled storage. Keep a second protected backup and record receipt and verified decryption. User-controlled durable storage is mandatory; seven-day Actions retention is not permanent preservation. The public commit contains no plaintext keys, predictions, or raw source records. Do not publish model-level current risk rankings; user/operator information is never displayed by the portal. GitHub Actions schedules are best effort and may be delayed or disabled; check each run before the capture window closes.

## Delayed evaluation
The horizon is 180 days after cutoff. Require at least 30 additional days for delayed reporting, documented source completeness checks, and independent linkage review. On the custodian machine, obtain the outcome snapshot with scripts/acquire.py, verify its manifest, decrypt the original bundle, and run:
```sh
python scripts/prospective.py evaluate --bundle decrypted/outputs/capture --raw data/raw --checkpoint-sha256 <digest-from-public-commitment> --out outcome_summary.json
```
Only aggregate metrics may be published after review. The workflow preserves a publicly timestamped checkpoint commitment, not a legal notarization or a guarantee that the research is valid. Separate the 2021–2025 exploratory retrospective paper from prospective confirmatory findings; do not claim prospective outcomes before follow-up.
