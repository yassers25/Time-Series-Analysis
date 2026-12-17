"""Calendar splits, weekly forecasts and training diagnostics for WordPress traffic."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import acf, pacf, adfuller

BASE_DIR = Path(__file__).resolve().parents[1]


def load_target(path: Path = BASE_DIR / "outputs/tables/daily.csv") -> pd.Series:
    frame = pd.read_csv(path)
    frame = frame.loc[frame.service.eq("wp")].copy()
    frame["date"] = pd.to_datetime(frame.date_local)
    if frame.date.duplicated().any():
        raise ValueError("Duplicate wp dates")
    y = frame.set_index("date").requests.sort_index().astype(float).asfreq("D")
    # Naive dates label JST calendar days, never UTC days.
    if y.dropna().lt(0).any():
        raise ValueError("Request counts must be nonnegative")
    return y.rename("requests")


def make_split(y: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    last = y.index.max()
    last_sunday = last - pd.Timedelta(days=(last.weekday() + 1) % 7)
    validation_start = last_sunday - pd.Timedelta(days=111)
    test_start = validation_start + pd.Timedelta(days=56)
    if validation_start <= y.index.min():
        raise ValueError("Need initial history before the final 16 calendar weeks")
    bounds = [("training", y.index.min(), validation_start - pd.Timedelta(days=1)),
              ("validation", validation_start, test_start - pd.Timedelta(days=1)),
              ("test", test_start, last_sunday),
              ("partial_final_week", last_sunday + pd.Timedelta(days=1), last)]
    summary = []
    for period, start, end in bounds:
        values = y.loc[start:end]
        summary.append(dict(period=period, start=start, end=end, calendar_days=len(values),
                            observed_days=int(values.notna().sum()),
                            missing_days=int(values.isna().sum())))
    weeks = []
    for period, start in [("validation", validation_start), ("test", test_start)]:
        for origin in pd.date_range(start, periods=8, freq="7D"):
            target = y.reindex(pd.date_range(origin, periods=7))
            weeks.append(dict(period=period, origin=origin, end=origin + pd.Timedelta(days=6),
                              training_calendar_days=int((y.index < origin).sum()),
                              training_observed_days=int(y.loc[y.index < origin].notna().sum()),
                              scored_days=int(target.notna().sum())))
    return pd.DataFrame(summary), pd.DataFrame(weeks)


def causal_history(y: pd.Series, origin: pd.Timestamp) -> pd.Series:
    """Crop first, then forward-fill; never fill using future observations."""
    past = y.loc[y.index < origin]
    filled = past.asfreq("D").ffill().dropna()
    if filled.empty:
        raise ValueError("No observed history at origin")
    return filled


def baseline_predictions(y: pd.Series, weeks: pd.DataFrame, period: str = "validation",
                         models=("persistence", "seasonal_naive_7")) -> pd.DataFrame:
    rows = []
    # Each call fits anew using the expanding history. There is no within-week update.
    for week in weeks.loc[weeks.period.eq(period)].itertuples():
        past = causal_history(y, week.origin)
        for h in range(1, 8):
            date = week.origin + pd.Timedelta(days=h - 1)
            lag = date - pd.Timedelta(days=7)
            for model in models:
                if model == "persistence":
                    prediction = past.iloc[-1]
                elif model == "seasonal_naive_7":
                    prediction = past.loc[lag]
                else:
                    raise ValueError(f"Unknown baseline: {model}")
                rows.append(dict(period=period, origin=week.origin, date=date, horizon=h,
                                 model=model, prediction=float(prediction),
                                 actual=y.loc[date], observed=bool(pd.notna(y.loc[date]))))
    return pd.DataFrame(rows)


def weekly_model_predictions(y, origins, fit_model, candidates):
    """Fit each candidate once per Monday. Fit in thousands, score in requests."""
    rows = []
    for origin in origins:
        history = causal_history(y, origin) / 1000
        dates = pd.date_range(origin, periods=7, freq="D")
        for name, settings in candidates.items():
            fitted = fit_model(history, **settings)
            forecast = fitted.forecast(7) * 1000
            if not forecast.index.equals(dates) or not np.isfinite(forecast).all():
                raise ValueError(f"{name} must return seven daily forecasts for {origin.date()}")
            for horizon, (date, prediction) in enumerate(forecast.items(), start=1):
                actual = y.at[date]
                rows.append(dict(model=name, origin=origin, date=date, horizon=horizon,
                                 prediction=prediction, actual=actual, observed=pd.notna(actual)))
    return pd.DataFrame(rows)


def score_predictions(predictions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model, group in predictions.groupby("model", sort=False):
        errors = group.loc[group.observed, "actual"] - group.loc[group.observed, "prediction"]
        rows.append(dict(model=model, N=len(errors), MAE=errors.abs().mean(),
                         RMSE=np.sqrt(np.mean(errors**2))))
    return pd.DataFrame(rows)


def weekly_mae(predictions: pd.DataFrame) -> pd.DataFrame:
    observed = predictions.loc[predictions.observed].copy()
    observed["absolute_error"] = (observed.actual - observed.prediction).abs()
    return observed.groupby(["origin", "model"]).absolute_error.mean().unstack()


def training_diagnostics(training: pd.Series):
    filled = training.ffill().dropna()
    logged = np.log1p(filled)
    series = {"raw": filled, "log1p": logged,
              "diff_log1p": logged.diff().dropna(),
              "seasonal_diff_log1p": logged.diff(7).dropna()}
    rows, lag_rows = [], []
    for name, values in series.items():
        statistic, pvalue, usedlag, nobs, critical, _ = adfuller(values, maxlag=28, autolag="AIC", regression="c")
        rows.append(dict(scale=name, N=len(values), ADF=statistic, p_value=pvalue,
                         ADF_lags=usedlag, ADF_nobs=nobs, critical_5pct=critical["5%"]))
        a = acf(values, nlags=35, fft=True)
        p = pacf(values, nlags=35, method="ywm")
        for lag in (1, 7, 14, 28):
            lag_rows.append(dict(scale=name, lag=lag, ACF=a[lag], PACF=p[lag]))
    return series, pd.DataFrame(rows), pd.DataFrame(lag_rows)


def observed_lag_correlations(training: pd.Series) -> pd.DataFrame:
    # Preserve the calendar: drop missing pairs, not missing dates.
    pair_rows = []
    for lag in (1, 7, 14, 28):
        pairs = pd.concat([training, training.shift(lag)], axis=1).dropna()
        pair_rows.append(dict(lag=lag, observed_pairs=len(pairs),
                              correlation=pairs.iloc[:, 0].corr(pairs.iloc[:, 1])))
    return pd.DataFrame(pair_rows)


def run(output_dir: Path = BASE_DIR / "outputs/step3"):
    output_dir.mkdir(parents=True, exist_ok=True)
    y = load_target()
    split, weeks = make_split(y)
    training = y.loc[y.index < weeks.origin.min()]
    predictions = baseline_predictions(y, weeks)
    scores = score_predictions(predictions)
    _, adf, lags = training_diagnostics(training)
    observed_pairs = observed_lag_correlations(training)
    for name, frame in [("split", split), ("weeks", weeks), ("validation_predictions", predictions),
                        ("validation_scores", scores), ("training_adf", adf),
                        ("training_correlations", lags), ("observed_pair_correlations", observed_pairs)]:
        frame.to_csv(output_dir / f"{name}.csv", index=False)
    weekly_mae(predictions).to_csv(output_dir / "validation_weekly_mae.csv")
    return split, scores


if __name__ == "__main__":
    split, scores = run()
    print(split.to_string(index=False))
    print(scores.to_string(index=False))
