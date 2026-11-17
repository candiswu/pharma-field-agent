# Synthetic-data run evidence

One folder per generation run: `manifest.json` (model, prompt versions and hashes, tokens),
`SUMMARY.md` (shows hidden test intent, so it lives here and never next to the app's CSVs), and per
history the generator input, raw outputs per attempt, check results and reviewer output.

- The four approved runs sit at this level; see `data/pilot/generated/APPROVED.md`.
- `archive/` holds superseded iterations, kept as a record.
- Nothing in `runs/` is ever read by the app.
