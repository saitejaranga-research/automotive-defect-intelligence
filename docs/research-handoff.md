# ADI final research handoff

## Confirmed arrangements (17 December 2026)
- Sai Teja Ranga will arrange two qualified independent structural reviewers and a third adjudicator. No individual reviewer has yet been named or consented.
- Sai will act as private archive custodian. Key setup, storage and restore verification remain outstanding.
- MIT is the proposed software license for Sai's review. No license adopted and no DOI deposited.

## Independent review: coordinator checklist
1. Send the **blinded reviewer kit** separately to two automotive component / reliability domain reviewers. Do not distribute the custodian kit or the GitHub Actions artifact to reviewers. Each reviewer uses a separate template, returns it privately with signed attestation, and does not consult the other reviewer or model labels.
2. Keep the frozen packets, original forms, signed attestations and sampling key in a private folder outside the public repo. Use the public, checksum-bound [audit manifest](../portal/research/audit_manifest.json) (includes both packet and sampling-key digests). A hash is not a judgment.
3. Once BOTH forms are complete, the custodian generates an independent third-reviewer packet covering disagreements and cases where either reviewer marked uncertain. It contains original sample metadata and blank judgments only; no sampling stratum or previous reviewer labels.

   ```sh
   python3 scripts/finalize_audit.py prepare \
     --packet /private/path/review_packet.csv \
     --key /private/path/sampling_key.csv \
     --manifest portal/research/audit_manifest.json \
     --reviewer-a /private/path/reviewer_a.csv \
     --reviewer-b /private/path/reviewer_b.csv \
     --out /private/path/adjudication_packet.csv
   ```

4. With a genuine independent adjudication response, compute the aggregate report; preserve uncertain outcomes rather than forcing a classification. If no adjudication is needed, omit the adjudicator argument.

   ```sh
   python3 scripts/finalize_audit.py finalize \
     --packet /private/path/review_packet.csv \
     --key /private/path/sampling_key.csv \
     --manifest portal/research/audit_manifest.json \
     --reviewer-a /private/path/reviewer_a.csv \
     --reviewer-b /private/path/reviewer_b.csv \
     --adjudicator /private/path/adjudication_completed.csv \
     --out /private/path/audit_summary.json
   ```

5. Check pre-adjudication agreement and Cohen's kappa, both uncertain and disagreements, adjudicated counts, descriptive intervals and remaining uncertainty. The finalization script validates the frozen sample and refuses incomplete or duplicate responses. It does not verify reviewer identity or independence. Sai reviews the results and signs the author approval. Publish only the reviewed aggregate summary with consent. No raw forms or notes in the repo.

### Reviewer attestation template (complete privately)
Name and professional affiliation: ____________________
Relevant expertise and any conflict of interest: ____________________
Review role: Independent reviewer A / B / adjudicator
I completed the assigned sample independently, without access to the sampling key or the other reviewer's judgments, using the stated structural plausibility criteria. I did not infer individual defect causality or a regulatory finding. My submitted judgments and explanations reflect my own assessment. I consent / do not consent to publication of anonymous aggregate statistics. Any limitations or deviations: ____________________
Signature and date: ____________________

## Sai's research and release approval (complete privately)
- Confirm actual research conception, design, methodology, software, investigation, interpretation and writing contributions for each contributor (including AI assistance disclosure accurate to actual use).
- Confirm limitations, historical retrospective status, data provenance, independent review results and scope of claims.
- Confirm rights in software and permission for any jointly authored materials, proposed MIT draft, third-party exclusions, publication consent and proposed creator metadata. Confirm ORCID if one exists.
- Approve versioned repository release and deposit before publication. No DOI should be asserted until actually assigned.
- Sign/date and retain private approval. Only record approved status publicly; do not publish signatures or contact details.

## Custodian setup and retention
See [the prospective runbook](prospective-runbook.md) and [Mac custodian setup](custodian-mac-setup.md). The first prospective cutoff is 31 December 2026, with scheduled capture on 1 January 2027 at 02:17 UTC (31 December at 9:17 PM Eastern). Complete custody before then if feasible; skipping that window is valid, backdating is not.

Once these steps are documented, the retrospective manuscript can proceed without representing future prospective outcomes as already measured. A full prospective confirmatory manuscript must wait for the horizon and reporting lag.
