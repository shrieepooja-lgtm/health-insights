import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from health_engine import (
    GOALS, PROFILES, SETTINGS, make_records, profile_window, recommend, trend_per_day,
)


class HealthTests(unittest.TestCase):
    def test_synthetic_data_is_repeatable(self):
        first, second = make_records(), make_records()
        self.assertTrue(first.equals(second))
        self.assertEqual(len(first), 240)
        self.assertEqual(first["profile"].nunique(), 8)
        self.assertTrue((first["steps"] >= 0).all())

    def test_window_and_trend(self):
        frame = profile_window(make_records(), PROFILES[0], 7)
        self.assertEqual(len(frame), 7)
        self.assertTrue(frame["date"].is_monotonic_increasing)
        self.assertIsInstance(trend_per_day(frame, "steps"), float)
        with self.assertRaises(ValueError):
            profile_window(make_records(), "unknown", 7)

    def test_recommendations_respect_constraints(self):
        for goal in GOALS:
            for setting in SETTINGS:
                results = recommend(goal, setting, 5)
                self.assertTrue(results)
                self.assertTrue(all(activity.minutes <= 5 for activity, _ in results))
                self.assertTrue(all(setting == "Either" or activity.setting in (setting, "Either")
                                    for activity, _ in results))
                self.assertTrue(all(0 <= score <= 1.000001 for _, score in results))
                self.assertEqual(results, sorted(results, key=lambda item: (-item[1], item[0].name)))

    def test_invalid_preferences(self):
        with self.assertRaises(ValueError):
            recommend("Unknown", "Indoor", 5)

    def test_streamlit_dashboard(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertTrue(any("Average steps" == metric.label for metric in app.metric))
        app.selectbox[0].select("Sample 02").run(timeout=30)
        self.assertFalse(app.exception)


if __name__ == "__main__":
    unittest.main()
