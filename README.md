# CDSL time series project

## Folder structure

```text
cdsl_demo/
  data/                          Original logs, ignored by Git
    202304/ ... 202602/           Monthly archive folders
  scripts/                       Runnable Python scripts
    prepare_data.py              Parse, deduplicate and aggregate logs
    audit_quality.py             Check consistency, dates and missing hours
    plot_traffic.py              Plot hourly and daily traffic
  notebooks/
    time_series_analysis.ipynb    Steps 1-3: preparation, exploration and experiment
  tests/
    test_prepare_data.py         Regression check for service-specific start dates
  outputs/
    tables/                      Hourly and daily time series
    audit/                       File audit, quality report and supporting tables
    figures/                     PNG and PDF plots
  .gitignore
  requirements.txt               Pinned analysis and modelling dependencies
  README.md
```

Keep executable code in `scripts/`, exploration in `notebooks/`, and generated
results in the appropriate `outputs/` subfolder. Future modelling and evaluation
work should follow these same locations.

Keep the original monthly folders directly under `data/`. Each contains daily
`log-backup-*` folders and access-log files. In `scripts/prepare_data.py`, leave
`START_DATE` and `END_DATE` as `None` to process the full archive.

## Run

Use Python 3.11 or newer. The dependency versions are recorded in `requirements.txt`.
From the project root, run these commands in order:

```powershell
python -m pip install -r requirements.txt
python scripts/prepare_data.py
python scripts/audit_quality.py
python scripts/plot_traffic.py
```

To check existing CSVs without regenerating them, run only
`python scripts/audit_quality.py`. It uses the standard library and exits with a
nonzero status if consistency checks fail. It does not change the source logs
or prepared time series.

The notebook's first cell supports a working directory of either the project
root or `notebooks/`.
It builds JST-indexed `hourly_counts` and `daily_counts` for `wp`, counts missing
periods, and displays daily and recent hourly plots. Change `service` to
`'doktor'` to examine that service. Unknown counts remain missing; no imputation
is applied. Detailed consistency checks belong in `scripts/audit_quality.py`.
The first notebook also answers the five Step 1 archive and preparation questions,
with timestamp samples, duplicate and parsing evidence, and the cleaning policy.
Its written findings describe wp; changing `service` changes the series cells only.

Each service starts on its first recorded event day unless `START_DATE` is set
explicitly. The wp series starts on 2 April 2023. The previous shared grid added
four artificial missing days to wp because a stale doktor log started on 29 March.

The notebook implements Step 3, including the chronological split, causal weekly
refitting, training ACF/PACF and ADF diagnostics, and validation of both baselines.
Initial training ends on 12 October 2025; validation runs from 13 October to
7 December 2025; testing runs from 8 December 2025 to 1 February 2026.
The 19–21 December gap leaves 53 usable test targets. The final partial week
(2–3 February) is retained only in historical analysis. Classical models and
final test evaluation remain for Steps 4–5.

Run all cells in `notebooks/time_series_analysis.ipynb` in order. To regenerate
the Step 3 tables alone, run `python scripts/forecast_experiment.py`.
They are saved in `outputs/step3/`; the notebook also generates three diagnostic
and validation figures in `outputs/figures/`.

The preparation regression check runs with:

```powershell
python -m unittest discover -s tests -v
```

## Output

- `outputs/tables/hourly.csv` and `daily.csv`: aggregated counts and coverage indicators.
- `outputs/audit/months.csv`: inventory of the 35 expected folders, including absent folders.
- `outputs/audit/audit.csv`: files, record counts, event dates, and duplicate references.
- `outputs/audit/parse_errors.csv`: rejected lines, created only when parsing fails.
- `outputs/audit/quality_report.md`: readable quality findings.
- `outputs/audit/quality_summary.csv`: service-level quality totals.
- `outputs/audit/quality_checks.csv`: failed consistency checks; header only if all pass.
- `outputs/audit/missing_intervals.csv`: consecutive hours without recorded events.
- `outputs/audit/date_mismatches.csv`: files with events outside their folder month.
- `outputs/audit/overlapping_ranges.csv`: unique files with overlapping timestamp ranges.
- `outputs/figures/02_daily_traffic.png` and `.pdf`: full daily history.
- `outputs/figures/01_hourly_traffic.png` and `.pdf`: recent hourly detail, controlled by `MAX_PLOT_DAYS`.

Hours without records remain unknown rather than zero; daily totals require
records in every hour. Time bins use JST (UTC+09:00). Monthly traffic summaries
must use event dates; `months.csv` describes the source folders.

Data: [CDSL Website Access Logs](https://github.com/cdsl-research/website-access-logs-public).
