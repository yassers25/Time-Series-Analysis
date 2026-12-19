# WordPress traffic analysis and forecasting

This StatAvancé 9.3 project uses CDSL web server logs to study WordPress traffic from 2 April 2023 to 3 February 2026. It examines traffic patterns and forecasts daily request counts for the week ahead. Start with the [notebook](notebooks/time_series_analysis.ipynb), which contains the analysis, figures, and results.

**Authors** · Yasser SALHI and Aymane SOUILES

## Forecasting experiment

Each Monday at 00:00 Japan Standard Time (JST, UTC+09:00), the models forecast daily request counts for Monday through Sunday. They are refitted each week using the history available before that Monday. The experiment compares persistence, a weekly seasonal naïve baseline, simple exponential smoothing, and a weekly SARIMA model.

| Period | Dates (JST) | Observed days |
| --- | --- | ---: |
| Initial training | 2 April 2023 to 12 October 2025 | 841 |
| Validation | 13 October to 7 December 2025 | 56 |
| Test | 8 December 2025 to 1 February 2026 | 53 |

The test covers eight weeks. The three days with missing totals, 19–21 December 2025, are excluded from every model's scores. The last two days of the archive are included in the historical analysis.

Weekly SARIMA performed best on the test period, with a mean absolute error of **781 requests per day**, compared with **1,027** for persistence. Two weeks accounted for most of that improvement. See the [full model comparison](outputs/step5/model_comparison.csv) and [daily test predictions](outputs/step5/test_predictions.csv).

## Run

You can read the saved results on GitHub. To rerun the notebook, download the [CDSL Website Access Logs](https://github.com/cdsl-research/website-access-logs-public/tree/0a6b6a3bf8500e0735b73be6b023b5e8072bfe7e) and place the 35 monthly folders directly under `data/`. For example:

```text
data/202601/log-backup-20260101000001/access.wp.log.1
```

The repository includes the prepared CSVs. The notebook also reads the original logs to illustrate file types, timestamps, and repeated lines.

Use Python 3.12, the version used to verify this project. From the project root, run these PowerShell commands to set up JupyterLab and the project kernel.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt ipykernel jupyterlab
.\.venv\Scripts\python -m ipykernel install --user --name cdsl-time-series --display-name "Python (CDSL time series)"
```

To rebuild the tables from the original logs, leave `START_DATE` and `END_DATE` set to `None` in `scripts/prepare_data.py` and run the scripts in this order.

```powershell
.\.venv\Scripts\python scripts/prepare_data.py
.\.venv\Scripts\python scripts/audit_quality.py
.\.venv\Scripts\python scripts/forecast_experiment.py
```

Open the notebook, select **Python (CDSL time series)**, and run all cells. This regenerates the model comparison and notebook figures.

```powershell
.\.venv\Scripts\python -m jupyterlab notebooks/time_series_analysis.ipynb
```

Run `scripts/audit_quality.py` on its own to check existing CSVs. Run `scripts/plot_traffic.py` to regenerate the separate full-history daily plot and the recent hourly overview. Run the tests with:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```

## Outputs

| Location | Contents |
| --- | --- |
| [Tables](outputs/tables) | Hourly and daily request counts and coverage flags |
| [Data quality audit](outputs/audit/quality_report.md) | Source folders, file counts, duplicate files, and periods with no recorded events |
| [Figures](outputs/figures) | Traffic plots, training diagnostics, and forecast comparisons |
| [Step 3](outputs/step3) | Chronological split, training diagnostics, and baseline validation results |
| [Step 4](outputs/step4) | Validation results for exponential smoothing and ARIMA-family models |
| [Step 5](outputs/step5) | Final model comparison and all 56 predictions per method, including the three dates without observed targets |

Traffic is grouped by event time in JST. Hourly counts are missing when no events were recorded. A daily total is usable when all 24 hours have recorded events.
