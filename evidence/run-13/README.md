# Candidate archive — experiment 13

- Source run: https://github.com/saitejaranga-research/automotive-defect-intelligence/actions/runs/50136916543
- Build commit: f348cafbdd841deadd0fdb5bde7fff7723b45d16
- Artifact ID: 17152684627
- Exact ZIP SHA-256: 94386b603f021e000fc16a6c57b885d30a8330436f22a11a293fd93a6b138569

`run13.zip` is the original verified workflow artifact, not a re-fit or reconstructed archive. It contains the acquisition manifest, schema profile, linkage aggregate report, freeze metrics, and three serialized scikit-learn models. All three model file hashes match freeze.json. No source complaint records, narratives, VINs or individual identifiers are included. Only load trusted joblib files after verifying checksums; joblib is pickle-based and unsafe for untrusted files.

The acquisition manifest records hashes of the original source downloads, but the original raw snapshots were not retained by this experiment. Thus exact future re-creation of the historical source dataset is not guaranteed. The models are preserved exactly; this is not equivalent to independent validation.

The portal's evidence.json contains parsed aggregate copies of the verified reports (excluding dictionary text), plus run provenance. Results are exploratory. Test outcomes were inspected over multiple model-development runs.
