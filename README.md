# AU Public Holidays & Payroll Calendar

Open `index.html` directly. No build, dependencies, server, external assets or background requests are needed. `data.json` is the canonical structured dataset; an identical copy is embedded in the HTML so filtering works from a `file://` URL. Update both together.

Only the supplied `data/` snapshots are used. Fair Work supplies 39 state/date records from October 2026 to January 2027, not an annual calendar. Regional exceptions and part-day hours are preserved. Years are assigned from the source's 2026 reference and the December-to-January sequence, with all weekdays checked. The Australia.gov.au snapshot is a government services landing page, not holiday evidence. Unusable sources render `source unavailable (HTTP <code>)` and their records are excluded.

The Fair Work stored file is truncated to 200,000 bytes; its manifest hash describes the original 439,670-byte response. `data.json` preserves that hash separately from the actual stored-file hash. The holiday and entitlement sections used here are present in the stored portion. Exact penalty-rate percentages are not present and are not inferred.

Run `python3 verify.py` (Python 3 and Node.js). Checks cover every record's source text and weekday, snapshot hashes, embedded JSON parity, JavaScript syntax, filtering, month boundaries, year rollover, regional notes, details and unavailable-source handling. Interaction checks use a small DOM adapter, not a browser.

Browser visual verification: BLOCKED. Local Chrome failed to start because the managed sandbox rejects the crashpad `setsockopt` operation. Layout and print rendering have not been browser-verified.

For local staging, run `mkdir -p dist && cp index.html data.json dist/`. This only creates a local folder; no deployment service is configured or contacted. The candidate receipt identifies the artifact SHA-256. Git commit creation is BLOCKED: `.git/index.lock` cannot be created because `.git` is read-only, and this repository has no existing commits. Consequently `commit` is null and `restore_cmd` exits with an explicit blocked message; no previous revision is available to restore. No Git history was created or changed.
