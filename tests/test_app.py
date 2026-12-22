import unittest
from pathlib import Path

import numpy as np
from streamlit.testing.v1 import AppTest


class ScoringTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "app.py"
        self.app = AppTest.from_file(str(path), default_timeout=10).run()
        self.assertFalse(self.app.exception)
        # Use a known level with y = x, mean zero and variance 0.2.
        self.set_targets(np.array([-0.6, -0.2, 0.2, 0.6]))

    def set_targets(self, targets):
        self.app.session_state["data_X"] = targets[:, None]
        self.app.session_state["data_y"] = targets

    def fit(self, slope, intercept=0.0):
        self.app.number_input[0].set_value(slope)
        self.app.number_input[1].set_value(intercept)
        self.app.run()
        self.assertFalse(self.app.exception)
        return float(self.app.metric[1].value)

    def test_poor_fits_remain_distinguishable(self):
        self.assertAlmostEqual(self.fit(-1.0), -3.0)
        self.assertAlmostEqual(self.fit(-2.0), -8.0)

    def test_near_misses_display_below_threshold(self):
        for score in (0.949665, 0.94999999):
            with self.subTest(score=score):
                # With a constant error of 0.1, R² = 1 - 0.1² / variance.
                scale = 0.1 / np.sqrt(1 - score)
                self.set_targets(np.array([-scale, scale]))
                displayed = self.fit(1.0, 0.1)
                self.assertAlmostEqual(self.app.session_state["current_r2"], score)
                self.assertLess(displayed, 0.95)
                self.assertAlmostEqual(displayed, score, places=6)
                self.assertFalse(self.app.button)

    def test_pending_next_level_click_cannot_bypass_a_failing_edit(self):
        self.fit(1.0)
        self.app.button[0].click()
        self.fit(0.0)
        self.assertEqual(self.app.session_state["level"], 1)
        self.assertFalse(self.app.button)

    def test_only_a_current_passing_score_allows_progression(self):
        self.assertEqual(self.fit(1.0, 0.1), 0.95)
        self.assertEqual(self.app.session_state["current_r2"], 0.95)
        self.assertIn("Next Level", self.app.button[0].label)

        self.assertLess(self.fit(1.0, 0.2), 0.95)
        self.assertFalse(self.app.button)
        self.assertEqual(self.app.session_state["level"], 1)

        self.assertEqual(self.fit(1.0), 1.0)
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.app.session_state["level"], 2)
        self.assertEqual([field.value for field in self.app.number_input], [0.0] * 3)
