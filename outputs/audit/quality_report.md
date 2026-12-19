# Data quality audit

Consistency violations: 0.

Files: 1,576; unique: 1,244; exact duplicates excluded: 332.
Expected archive folders present: 35/35.
Files with event endpoints outside the folder month: 374 (43 unique).
Unique file pairs with overlapping inclusive timestamp ranges: 5. A shared second does not establish duplicate requests.

## doktor

507,309 retained requests; 0 rejected lines in unique files.
331 duplicate files exclude 21,846 parsed records.
Grid: 2023-03-29T00:00:00+09:00 to 2026-02-03T23:00:00+09:00 (inclusive).
Unknown hours: 18,017/25,032 (71.98%); internal: 18,016.
Days: 291 complete, 2 partial, 750 without events.

Longest unknown intervals (end exclusive):

- 2023-03-29T17:00:00+09:00 to 2025-03-08T08:00:00+09:00: 17,031 hours (internal).
- 2025-07-23T00:00:00+09:00 to 2025-08-28T00:00:00+09:00: 864 hours (internal).
- 2025-12-19T00:00:00+09:00 to 2025-12-22T00:00:00+09:00: 72 hours (internal).
- 2025-06-24T00:00:00+09:00 to 2025-06-25T00:00:00+09:00: 24 hours (internal).
- 2025-07-21T00:00:00+09:00 to 2025-07-22T00:00:00+09:00: 24 hours (internal).

## wp

4,779,893 retained requests; 0 rejected lines in unique files.
1 duplicate file excludes 7,071 parsed records.
Grid: 2023-04-02T00:00:00+09:00 to 2026-02-03T23:00:00+09:00 (inclusive).
Unknown hours: 2,087/24,936 (8.37%); internal: 2,087.
Days: 952 complete, 1 partial, 86 without events.

Longest unknown intervals (end exclusive):

- 2025-07-23T00:00:00+09:00 to 2025-08-28T00:00:00+09:00: 864 hours (internal).
- 2024-12-07T00:00:00+09:00 to 2025-01-09T00:00:00+09:00: 792 hours (internal).
- 2023-04-07T00:00:00+09:00 to 2023-04-11T00:00:00+09:00: 96 hours (internal).
- 2024-11-01T00:00:00+09:00 to 2024-11-04T00:00:00+09:00: 72 hours (internal).
- 2025-12-19T00:00:00+09:00 to 2025-12-22T00:00:00+09:00: 72 hours (internal).

## Duplicate groups

- doktor: 331 copies of `202304/log-backup-20230403072346/access.doktor.log.1`; 66 parsed records in the original, events 2023-03-29T01:13:53+09:00 to 2023-03-29T16:27:38+09:00.
- wp: 1 copy of `202304/log-backup-20230403072346/access.wp.log.1`; 7,071 parsed records in the original, events 2023-04-02T00:00:44+09:00 to 2023-04-02T23:58:10+09:00.

## Interpretation and limits

Unknown hours mean no recorded requests, not confirmed zero traffic or confirmed outages. Complete days mean records exist in all 24 hours; this does not prove complete logging within each hour.

Folder/event-month differences describe backup contents and are not automatically timestamp errors. Only event endpoints are checked against folder months.

Exact-duplicate checks use existing audit hashes. Source files were not rehashed or reparsed. Partially overlapping files are not deduplicated by the preparation script. Repeated requests cannot safely be deleted merely because timestamps or lines match.

File sizes and hashes describe the input bytes. Line-ending conversion can change these values.

See quality_checks.csv for failed consistency checks, missing_intervals.csv for all gaps, date_mismatches.csv for folder/date differences, overlapping_ranges.csv for timestamp overlap candidates, and quality_summary.csv for service totals.
