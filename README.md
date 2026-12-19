# CDSL time series project

## Folder structure

```text
Time-Series-Analysis/
  data/                          Original logs, ignored by Git
    202304/ ... 202602/           Monthly archive folders
  scripts/                       Runnable Python scripts
    prepare_data.py              Parse, deduplicate and aggregate logs
    audit_quality.py             Check consistency, dates and missing hours
    plot_traffic.py              Plot hourly and daily traffic
    forecast_experiment.py       Weekly forecasts and training diagnostics
  notebooks/
    time_series_analysis.ipynb    Q1–16, from raw logs to the final forecast comparison
  tests/
    test_prepare_data.py         Regression check for service-specific start dates
    test_forecast_experiment.py  Calendar split, missing days and use of past data
  outputs/
    tables/                      Hourly and daily time series
    audit/                       File audit, quality report and supporting tables
    figures/                     PNG and PDF plots
    step3/                       Calendar split, diagnostics and validation scores
    step4/                       Classical model validation scores
    step5/                       Final comparison and test forecasts for all four methods
  .gitignore
  requirements.txt               Pinned analysis and modelling dependencies
  README.md
```

Keep the original monthly folders directly under `data/`. Each contains daily
`log-backup-*` folders and access-log files. In `scripts/prepare_data.py`, leave
`START_DATE` and `END_DATE` as `None` to process the full archive.

## Run

Use Python 3.11 or newer. These PowerShell commands install JupyterLab, set up
the project kernel, and rebuild the tables from the logs. Run them from the
project root.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt ipykernel jupyterlab
.\.venv\Scripts\python -m ipykernel install --user --name cdsl-time-series --display-name "Python (CDSL time series)"
.\.venv\Scripts\python scripts/prepare_data.py
.\.venv\Scripts\python scripts/audit_quality.py
.\.venv\Scripts\python scripts/forecast_experiment.py
.\.venv\Scripts\python -m jupyterlab notebooks/time_series_analysis.ipynb
```

To check existing CSVs without regenerating them, run only
`python scripts/audit_quality.py`. It uses the standard library and exits with a
nonzero status if consistency checks fail. It does not change the source logs
or prepared time series.

Select **Python (CDSL time series)** and run all cells in order. With the
published tables in `outputs/`, you can open the notebook directly after
setting up the kernel. The file examples in Q1 and Q3 still read the raw logs.
The notebook builds the WordPress series in JST and keeps gaps visible. The
parallel doktor series is included in the file audit.

The notebook implements Step 3, including the chronological split, causal weekly
refitting, training ACF/PACF and ADF diagnostics, and validation of both baselines.
Initial training ends on 12 October 2025; validation runs from 13 October to
7 December 2025; testing runs from 8 December 2025 to 1 February 2026.
The 19–21 December gap leaves 53 usable test targets. The final partial week
(2–3 February) is retained only in historical analysis.

In Step 4, Q13 compares three exponential smoothing models and Q14 compares
three ARIMA-family models. Each Monday the models use the same expanding history.
Run the notebook to reproduce `outputs/step4/validation_scores.csv` and
`outputs/figures/06_model_residuals.png`.

In Step 5, the four methods predict the same eight test weeks. The final table
is in `outputs/step5/model_comparison.csv`. The file `test_predictions.csv`
beside it keeps all 56 predictions per method, including the three dates with
missing actual counts. The notebook shows six figures. The last one compares
two test weeks and the errors at horizons 1–7. The validation-week chart
remains available separately in `outputs/figures/05_validation_baselines.png`.

The forecast script saves the Step 3 tables in `outputs/step3/`. The notebook
calculates the diagnostics and forecasts from the daily counts and saves three
training and validation figures in `outputs/figures/`. To regenerate the
separate daily and hourly overview files, run `.\.venv\Scripts\python scripts/plot_traffic.py`.

Run the preparation and forecasting tests with:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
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
