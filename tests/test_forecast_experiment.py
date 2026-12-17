"""Checks for calendar boundaries, information leakage and scoring masks."""

import sys
import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import SimpleExpSmoothing

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from forecast_experiment import make_split, baseline_predictions, score_predictions, weekly_model_predictions


class ForecastExperimentTests(unittest.TestCase):
    def setUp(self):
        self.y = pd.Series(np.arange(1040, dtype=float),
                           index=pd.date_range("2023-04-02", periods=1040))

    def test_calendar_split_and_final_sunday(self):
        for last in ("2026-02-01", "2026-02-03"):
            split, weeks = make_split(self.y.loc[:last])
            self.assertEqual(str(weeks.origin.min().date()), "2025-10-13")
            self.assertEqual(str(split.loc[2, "end"].date()), "2026-02-01")
            self.assertEqual(len(weeks), 16)
            self.assertTrue(weeks.origin.dt.weekday.eq(0).all())
            self.assertTrue(weeks.scored_days.eq(7).all())

    def test_future_changes_do_not_change_forecasts(self):
        _, weeks = make_split(self.y)
        first = weeks.iloc[[0]]
        expected = baseline_predictions(self.y, first)
        altered = self.y.copy()
        altered.loc[altered.index >= first.origin.iloc[0]] = 1e12
        actual = baseline_predictions(altered, first)
        np.testing.assert_array_equal(expected.prediction, actual.prediction)

    def test_baselines_timed_separately_match_combined_run(self):
        _, weeks = make_split(self.y)
        together = baseline_predictions(self.y, weeks, period="test")
        for name in ("persistence", "seasonal_naive_7"):
            single = baseline_predictions(self.y, weeks, period="test", models=[name])
            expected = together.loc[together.model.eq(name)].reset_index(drop=True)
            pd.testing.assert_frame_equal(single, expected)

    def test_missing_lags_use_past_and_targets_stay_missing(self):
        _, weeks = make_split(self.y)
        first = weeks.iloc[[0]]
        origin = first.origin.iloc[0]
        self.y.loc[origin - pd.Timedelta(days=1)] = np.nan
        self.y.loc[origin - pd.Timedelta(days=7)] = np.nan
        self.y.loc[origin] = np.nan
        predictions = baseline_predictions(self.y, first)
        persistence = predictions.loc[predictions.model.eq("persistence")]
        self.assertTrue(persistence.prediction.eq(self.y.loc[origin - pd.Timedelta(days=2)]).all())
        seasonal_day1 = predictions.loc[predictions.model.eq("seasonal_naive_7")].iloc[0]
        self.assertEqual(seasonal_day1.prediction, self.y.loc[origin - pd.Timedelta(days=8)])
        self.assertFalse(seasonal_day1.observed)
        self.assertTrue(score_predictions(predictions).N.eq(6).all())

    def test_smoothing_refits_on_mondays_and_scores_observed_days(self):
        _, weeks = make_split(self.y)
        origins = weeks.origin.iloc[:2]
        self.y.at[origins.iloc[0]] = np.nan
        self.y.at[origins.iloc[1] - pd.Timedelta(days=1)] = 5000

        def fixed_smoothing(history):
            return SimpleExpSmoothing(history, initialization_method="known",
                                      initial_level=history.iloc[0]).fit(smoothing_level=0.5, optimized=False)

        results = weekly_model_predictions(self.y, origins, fixed_smoothing, {"SES": {}})
        for monday in origins:
            history = self.y.loc[self.y.index < monday].ffill()
            expected = history.ewm(alpha=0.5, adjust=False).mean().iloc[-1]
            week = results.loc[results.origin.eq(monday)]
            self.assertEqual(list(week.date), list(pd.date_range(monday, periods=7)))
            np.testing.assert_allclose(week.prediction, expected)
        self.assertEqual(score_predictions(results).iloc[0].N, 13)


if __name__ == "__main__":
    unittest.main()
