#!/usr/bin/env python3
"""
Unit tests for E7 scoring rules per docs/E7_SPEC_REVIEW.md (R3).
Verifies:
- Decimal rounding (matching expected rounded to answer's own decimals >= 1 decimal)
- 0.5% relative error tolerance
- e7_hrd_02 (60, 60%, 0.6)
- e7_hrd_07 (2.94, 373:127, 373/127)
- List answers scored as sets (unordered, whitespace/quote-tolerant)
- Lookup and string answers
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from scripts.scorers import score_e7_answer, score_e7_numeric, score_list_answer, strict_score

class TestE7Scorers(unittest.TestCase):

    def test_decimal_rounding_and_tolerance(self):
        # 2181.3333333333335 (e7_avg_01)
        exp = "2181.3333333333335"
        self.assertTrue(score_e7_answer("2181.33", exp))
        self.assertTrue(score_e7_answer("2181.3", exp))
        self.assertTrue(score_e7_answer("2181.333", exp))
        self.assertTrue(score_e7_answer("The average is 2181.33.", exp))
        self.assertTrue(score_e7_answer("$2,181.33", exp))
        self.assertFalse(score_e7_answer("2100", exp))
        self.assertFalse(score_e7_answer("2200", exp))

        # 120.72857142857143 (e7_avg_02)
        exp2 = "120.72857142857143"
        self.assertTrue(score_e7_answer("120.73", exp2))
        self.assertTrue(score_e7_answer("120.7", exp2))
        self.assertTrue(score_e7_answer("120.729", exp2))
        self.assertFalse(score_e7_answer("130", exp2))

        # 150.105 (e7_hrd_04 median)
        exp_med = "150.105"
        self.assertTrue(score_e7_answer("150.11", exp_med))
        self.assertTrue(score_e7_answer("150.105", exp_med))
        self.assertTrue(score_e7_answer("150.1", exp_med))
        self.assertFalse(score_e7_answer("151.0", exp_med))

    def test_relative_tolerance(self):
        # 0.5% of 1000 is 5. So 995 to 1005 should pass for derived items
        exp = 1000.0
        self.assertTrue(score_e7_numeric("996.0", exp, item_id="e7_avg_01"))
        self.assertTrue(score_e7_numeric("1004.5", exp, item_id="e7_avg_01"))
        self.assertFalse(score_e7_numeric("990.0", exp, item_id="e7_avg_01"))
        self.assertFalse(score_e7_numeric("1010.0", exp, item_id="e7_avg_01"))
        # Non-derived data value does not get 0.5% relative tolerance
        self.assertFalse(score_e7_numeric("996.0", exp, item_id="e7_sum_01"))

    def test_strict_score_backward_compatibility_regression(self):
        # P2 regression: scale_2000_i_max_cost on GPT-4o-mini / TOON
        # Expected: 300.8, Actual: 300.27.
        # Without item_id, strict_score MUST score this as False (rel 1e-4 / abs 0.01)
        self.assertFalse(strict_score("300.27", "300.8", "number"))
        self.assertFalse(strict_score("300.27", "300.8", "number", item_id=None))

    def test_e7_hrd_02_percentage(self):
        item_id = "e7_hrd_02"
        exp = "60%"
        self.assertTrue(score_e7_answer("60%", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("60", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("0.6", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("60.0%", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("The active percentage is 60%.", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("About 0.6 of users", exp, item_id=item_id))
        self.assertFalse(score_e7_answer("50%", exp, item_id=item_id))
        self.assertFalse(score_e7_answer("0.5", exp, item_id=item_id))

    def test_e7_hrd_07_ratio(self):
        item_id = "e7_hrd_07"
        exp = "2.94"
        self.assertTrue(score_e7_answer("2.94", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("2.93", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("2.95", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("373:127", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("373/127", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("Ratio is 373:127", exp, item_id=item_id))
        self.assertTrue(score_e7_answer("The ratio is approximately 2.94.", exp, item_id=item_id))
        self.assertFalse(score_e7_answer("3.5", exp, item_id=item_id))
        self.assertFalse(score_e7_answer("1.5", exp, item_id=item_id))

    def test_list_answers_as_sets(self):
        exp = "femi_35, dina_43, milo_74, jon_62"
        # Exact match
        self.assertTrue(score_e7_answer("femi_35, dina_43, milo_74, jon_62", exp, is_list=True))
        # Reordered
        self.assertTrue(score_e7_answer("jon_62, femi_35, dina_43, milo_74", exp, is_list=True))
        # Markdown bullets
        self.assertTrue(score_e7_answer("- femi_35\n- dina_43\n- milo_74\n- jon_62", exp, is_list=True))
        # Numbered list
        self.assertTrue(score_e7_answer("1. femi_35\n2. dina_43\n3. milo_74\n4. jon_62", exp, is_list=True))
        # Missing element
        self.assertFalse(score_e7_answer("femi_35, dina_43, milo_74", exp, is_list=True))
        # Extra element
        self.assertFalse(score_e7_answer("femi_35, dina_43, milo_74, jon_62, bob_99", exp, is_list=True))

    def test_string_lookups(self):
        self.assertTrue(score_e7_answer("London", "London"))
        self.assertTrue(score_e7_answer("The city is London.", "London"))
        self.assertTrue(score_e7_answer("jon.51@corp.example", "jon.51@corp.example"))
        self.assertTrue(score_e7_answer("FLAGGED", "FLAGGED"))
        self.assertTrue(score_e7_answer("flagged", "FLAGGED"))
        self.assertFalse(score_e7_answer("Paris", "London"))

if __name__ == "__main__":
    unittest.main()
